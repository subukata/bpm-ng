"""Remeasure the representative large-scale timing with one thread."""

from __future__ import annotations

import os


THREAD_VARIABLES = (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
for variable in THREAD_VARIABLES:
    os.environ[variable] = "1"

import gc

import numpy as np
from threadpoolctl import threadpool_limits

from experiments.artifacts import (
    experiment_dir,
    metadata,
    save_frame,
    save_json,
)
from experiments.config import MASTER_SEED
from experiments.large_scale_learning.run import (
    CHECKPOINTS,
    NEIGHBORHOOD_SCALE,
    N_PROTOTYPES,
    N_SEEDS,
    N_UPDATES,
    make_dataset,
)
from experiments.learning import geometric_schedule, online_step, train


REPRESENTATIVE_TAU = 0.10
WARMUP_UPDATES = 256
METHODS = (
    ("Exact NG", "ng", None),
    (f"BPM-NG tau={REPRESENTATIVE_TAU:g}", "bpm", REPRESENTATIVE_TAU),
)


def _warm_up(
    method: str,
    tau: float | None,
    initial: np.ndarray,
    stream: np.ndarray,
    learning_rates: np.ndarray,
    seed: int,
) -> None:
    scratch = initial.copy()
    rng = np.random.default_rng(seed)
    for iteration in range(WARMUP_UPDATES):
        online_step(
            scratch,
            stream[iteration],
            float(learning_rates[iteration]),
            NEIGHBORHOOD_SCALE,
            method,
            rng,
            tau=tau,
        )


def main() -> None:
    output = experiment_dir("large_scale_learning")
    learning_rates = geometric_schedule(0.08, 0.01, N_UPDATES)
    rows: list[dict[str, float | int | str | None]] = []

    with threadpool_limits(limits=1):
        for seed in range(N_SEEDS):
            data_seed = MASTER_SEED + 30000 + seed
            dataset = make_dataset(data_seed)
            initialization_rng = np.random.default_rng(data_seed + 1000)
            indices = initialization_rng.choice(
                dataset.initial_pool.shape[0],
                size=N_PROTOTYPES,
                replace=False,
            )
            initial = dataset.initial_pool[indices].copy()
            configurations = METHODS if seed % 2 == 0 else METHODS[::-1]

            for execution_position, (label, method, tau) in enumerate(
                configurations
            ):
                stream_id = 0 if method == "ng" else 1
                _warm_up(
                    method,
                    tau,
                    initial,
                    dataset.stream,
                    learning_rates,
                    data_seed + 9000 + stream_id,
                )
                gc.collect()
                gc_was_enabled = gc.isenabled()
                gc.disable()
                try:
                    rng = np.random.default_rng(
                        data_seed + 2000 + stream_id
                    )
                    trajectory, summary = train(
                        method,
                        dataset,
                        initial,
                        learning_rates,
                        NEIGHBORHOOD_SCALE,
                        CHECKPOINTS,
                        rng,
                        tau=tau,
                        evaluation_neighborhood_scale=(
                            NEIGHBORHOOD_SCALE
                        ),
                    )
                finally:
                    if gc_was_enabled:
                        gc.enable()

                initial_objective = trajectory[0]["ng_objective"]
                final_objective = trajectory[-1]["ng_objective"]
                rows.append(
                    {
                        "dataset": dataset.name,
                        "seed": seed,
                        "method": label,
                        "tau": tau,
                        "execution_position": execution_position,
                        "warmup_updates": WARMUP_UPDATES,
                        "threads": 1,
                        "gc_enabled_during_timing": False,
                        **summary,
                        "initial_ng_objective": initial_objective,
                        "final_ng_objective": final_objective,
                        "ng_objective_reduction": (
                            initial_objective - final_objective
                        ),
                    }
                )
                print(
                    "large_scale_single_thread:",
                    f"seed={seed}",
                    label,
                    flush=True,
                )

        save_frame(rows, output / "single_thread_runtime_raw.csv")
        save_json(
            metadata(
                {
                    "claim": (
                        "The representative BPM-NG speed advantage remains "
                        "under controlled single-thread timing."
                    ),
                    "statistical_unit": "paired random seed",
                    "dataset": (
                        "The same 32-component, 32-dimensional Gaussian "
                        "mixture used in the main large-scale experiment."
                    ),
                    "seeds": list(range(N_SEEDS)),
                    "updates": N_UPDATES,
                    "n_prototypes": N_PROTOTYPES,
                    "dimension": 32,
                    "neighborhood_scale": NEIGHBORHOOD_SCALE,
                    "representative_tau": REPRESENTATIVE_TAU,
                    "methods": [label for label, _, _ in METHODS],
                    "thread_control": {
                        variable: os.environ[variable]
                        for variable in THREAD_VARIABLES
                    },
                    "threadpool_limit": 1,
                    "warmup_updates_per_method_and_seed": WARMUP_UPDATES,
                    "garbage_collection_during_timing": False,
                    "runtime_measurement": (
                        "Sum of wall-clock durations of learning updates; "
                        "checkpoint evaluation and method-specific warm-up "
                        "are excluded."
                    ),
                    "runtime_order": (
                        "Exact NG and BPM-NG alternate first position across "
                        "successive paired seeds."
                    ),
                    "implementation_scope": (
                        "The check controls numerical-library threads and "
                        "Python garbage collection but compares the same "
                        "Python/NumPy implementations as the main result."
                    ),
                    "master_seed": MASTER_SEED,
                }
            ),
            output / "single_thread_runtime_metadata.json",
        )


if __name__ == "__main__":
    main()
