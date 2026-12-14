"""Compare online learners with paired data order and initialization."""

from __future__ import annotations

import numpy as np

from experiments.artifacts import experiment_dir, metadata, save_frame, save_json
from experiments.config import (
    FIXED_LAMBDA,
    MASTER_SEED,
    ONLINE_CHECKPOINTS,
    ONLINE_SEEDS,
    ONLINE_TAUS,
    ONLINE_UPDATES,
)
from experiments.learning import (
    geometric_schedule,
    initialize_prototypes,
    load_experiment_dataset,
    train,
)


METHODS = [
    ("OKM", "okm", None),
    ("ODKM", "odkm", None),
    ("IPW-ODKM", "ipw_odkm", None),
    *[(f"BPM-NG tau={tau:g}", "bpm", tau) for tau in ONLINE_TAUS],
    *[
        (f"Subsampled NG tau={tau:g}", "subsampled_ng", tau)
        for tau in ONLINE_TAUS
    ],
    *[
        (
            f"Scale-corrected Subsampled NG tau={tau:g}",
            "scale_corrected_subsampled_ng",
            tau,
        )
        for tau in ONLINE_TAUS
    ],
    ("Exact NG", "ng", None),
]

CANDIDATE_STREAM_BY_TAU = {
    0.0: 6,
    0.25: 3,
    0.5: 4,
    0.75: 5,
    1.0: 7,
}


def main() -> None:
    trajectory_rows: list[dict[str, float | int | str]] = []
    run_rows: list[dict[str, float | int | str]] = []
    learning_rates = geometric_schedule(0.08, 0.01, ONLINE_UPDATES)
    for dataset_index, dataset_name in enumerate(("synthetic", "digits")):
        for seed in ONLINE_SEEDS:
            data_seed = MASTER_SEED + 10000 * dataset_index + seed
            dataset = load_experiment_dataset(
                dataset_name, data_seed, ONLINE_UPDATES
            )
            initialization_rng = np.random.default_rng(data_seed + 1000)
            initial = initialize_prototypes(dataset, initialization_rng)
            for method_index, (label, method, tau) in enumerate(METHODS):
                if method in {
                    "bpm",
                    "subsampled_ng",
                    "scale_corrected_subsampled_ng",
                }:
                    stream = CANDIDATE_STREAM_BY_TAU[float(tau)]
                else:
                    stream = method_index
                rng = np.random.default_rng(data_seed + 2000 + stream)
                trajectory, summary = train(
                    method,
                    dataset,
                    initial,
                    learning_rates,
                    FIXED_LAMBDA,
                    ONLINE_CHECKPOINTS,
                    rng,
                    tau=tau,
                )
                for row in trajectory:
                    trajectory_rows.append(
                        {
                            "dataset": dataset_name,
                            "seed": seed,
                            "method": label,
                            "tau": tau,
                            **row,
                        }
                    )
                final = trajectory[-1]
                initial_metrics = trajectory[0]
                run_rows.append(
                    {
                        "dataset": dataset_name,
                        "seed": seed,
                        "method": label,
                        "tau": tau,
                        **summary,
                        **{
                            f"final_{key}": final[key]
                            for key in (
                                "quantization_error",
                                "prototype_utilization",
                                "ng_objective",
                                "ari",
                                "nmi",
                            )
                        },
                        "ng_objective_reduction": (
                            initial_metrics["ng_objective"]
                            - final["ng_objective"]
                        ),
                    }
                )
                print(f"online_learning: {dataset_name} seed={seed} {label}")
    output = experiment_dir("online_learning")
    save_frame(trajectory_rows, output / "trajectory_raw.csv")
    save_frame(run_rows, output / "runs_raw.csv")
    save_json(
        metadata(
            {
                "claim": "BPM-NG and scale-corrected subsampled NG separate overall update shrinkage from the effective-neighborhood distortion in end-to-end learning.",
                "statistical_unit": "paired random seed and train/test split",
                "datasets": {
                    "synthetic": "Eight equally weighted 8D Gaussians with fixed centers and standard deviation 0.6.",
                    "digits": "scikit-learn handwritten digits, stratified 75/25 split, features divided by 16.",
                },
                "seeds": list(ONLINE_SEEDS),
                "updates": ONLINE_UPDATES,
                "n_prototypes": 32,
                "learning_rate": {
                    "schedule": "geometric",
                    "start": 0.08,
                    "end": 0.01,
                },
                "neighborhood_scale": FIXED_LAMBDA,
                "methods": [label for label, _, _ in METHODS],
                "paired_candidate_streams_for_bpm_and_subsampled_ng": True,
                "scale_correction": "Scale-corrected subsampled NG divides every candidate-rank NG weight by q=p_cand(tau).",
                "shared_initialization_input_order_and_schedule": True,
                "runtime_measurement": "Sum of wall-clock durations of learning updates; checkpoint evaluation is excluded.",
                "peak_memory_measurement": "Peak Python-traced allocation during one representative update; dataset and evaluation storage are excluded.",
                "master_seed": MASTER_SEED,
            }
        ),
        output / "metadata.json",
    )


if __name__ == "__main__":
    main()
