"""Measure objective preservation and wall-clock speed in one large setting."""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from experiments.artifacts import (
    experiment_dir,
    metadata,
    save_frame,
    save_json,
)
from experiments.config import MASTER_SEED
from experiments.estimators import candidate_probability
from experiments.learning import Dataset, geometric_schedule, train


N_PROTOTYPES = 2048
DIMENSION = 32
N_COMPONENTS = 32
N_UPDATES = 12000
N_EVALUATION = 256
N_INITIAL_POOL = 4096
N_SEEDS = 8
NEIGHBORHOOD_SCALE = 8.0
DIAGNOSTIC_TAU = 0.25
TAUS = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.50, 0.75, 1.0)
CHECKPOINTS = np.array([0, 500, 1000, 2000, 4000, 8000, 12000])
CANDIDATE_PROBABILITY = candidate_probability(
    NEIGHBORHOOD_SCALE,
    DIAGNOSTIC_TAU,
)
EFFECTIVE_NEIGHBORHOOD_SCALE = float(
    -1.0
    / np.log(
        1.0
        - CANDIDATE_PROBABILITY
        + CANDIDATE_PROBABILITY
        * np.exp(-1.0 / NEIGHBORHOOD_SCALE)
    )
)
EFFECTIVE_EXACT_LABEL = "Exact NG lambda_eff"

METHODS = (
    ("Exact NG", "ng", None, NEIGHBORHOOD_SCALE),
    *(
        (f"BPM-NG tau={tau:g}", "bpm", tau, NEIGHBORHOOD_SCALE)
        for tau in TAUS
    ),
    (
        f"Subsampled NG tau={DIAGNOSTIC_TAU:g}",
        "subsampled_ng",
        DIAGNOSTIC_TAU,
        NEIGHBORHOOD_SCALE,
    ),
    (
        f"Scale-corrected Subsampled NG tau={DIAGNOSTIC_TAU:g}",
        "scale_corrected_subsampled_ng",
        DIAGNOSTIC_TAU,
        NEIGHBORHOOD_SCALE,
    ),
    (EFFECTIVE_EXACT_LABEL, "ng", None, EFFECTIVE_NEIGHBORHOOD_SCALE),
)

LEARNING_RATE_MULTIPLIERS = (0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
SENSITIVITY_METHODS = (
    ("Exact NG", "ng", None, NEIGHBORHOOD_SCALE),
    (
        f"BPM-NG tau={DIAGNOSTIC_TAU:g}",
        "bpm",
        DIAGNOSTIC_TAU,
        NEIGHBORHOOD_SCALE,
    ),
    (
        f"Scale-corrected Subsampled NG tau={DIAGNOSTIC_TAU:g}",
        "scale_corrected_subsampled_ng",
        DIAGNOSTIC_TAU,
        NEIGHBORHOOD_SCALE,
    ),
)


def make_dataset(seed: int) -> Dataset:
    rng = np.random.default_rng(seed)
    centers_rng = np.random.default_rng(1911)
    centers = centers_rng.normal(size=(N_COMPONENTS, DIMENSION))
    centers *= 8.0 / np.linalg.norm(centers, axis=1, keepdims=True)

    def sample(size: int) -> tuple[np.ndarray, np.ndarray]:
        labels = rng.integers(0, N_COMPONENTS, size=size)
        values = centers[labels] + rng.normal(
            scale=0.6, size=(size, DIMENSION)
        )
        return values, labels

    stream, _ = sample(N_UPDATES)
    evaluation, evaluation_labels = sample(N_EVALUATION)
    initial_pool, _ = sample(N_INITIAL_POOL)
    return Dataset(
        name="synthetic-large",
        stream=stream,
        evaluation=evaluation,
        labels=evaluation_labels,
        initial_pool=initial_pool,
        n_prototypes=N_PROTOTYPES,
    )


def main(
    *,
    resume: bool = False,
    rerun_baseline: bool = False,
) -> None:
    output = experiment_dir("large_scale_learning")
    trajectory_rows: list[dict[str, float | int | str]] = []
    run_rows: list[dict[str, float | int | str]] = []
    sensitivity_trajectory_rows: list[
        dict[str, float | int | str]
    ] = []
    sensitivity_run_rows: list[dict[str, float | int | str]] = []
    if resume and (output / "runs_raw.csv").exists():
        def read_records(path: str) -> list[dict[str, object]]:
            frame = pd.read_csv(output / path)
            if "update_neighborhood_scale" not in frame:
                frame["update_neighborhood_scale"] = NEIGHBORHOOD_SCALE
            if "objective_neighborhood_scale" not in frame:
                frame["objective_neighborhood_scale"] = (
                    NEIGHBORHOOD_SCALE
                )
            return frame.to_dict("records")

        trajectory_rows = read_records("trajectory_raw.csv")
        run_rows = read_records("runs_raw.csv")
        sensitivity_trajectory_rows = read_records(
            "learning_rate_trajectory_raw.csv"
        )
        sensitivity_run_rows = read_records(
            "learning_rate_runs_raw.csv"
        )
    if rerun_baseline:
        trajectory_rows = []
        run_rows = []
    completed_baselines = {
        (int(row["seed"]), str(row["method"])) for row in run_rows
    }
    completed_sensitivity = {
        (
            int(row["seed"]),
            str(row["method"]),
            float(row["learning_rate_multiplier"]),
        )
        for row in sensitivity_run_rows
    }
    base_learning_rates = geometric_schedule(0.08, 0.01, N_UPDATES)
    sensitivity_labels = {
        label for label, _, _, _ in SENSITIVITY_METHODS
    }
    baseline_configurations = [
        (label, method, tau, update_scale, 1.0, True)
        for label, method, tau, update_scale in METHODS
    ]
    sensitivity_configurations = [
        (label, method, tau, update_scale, multiplier, False)
        for multiplier in LEARNING_RATE_MULTIPLIERS
        if multiplier != 1.0
        for label, method, tau, update_scale in SENSITIVITY_METHODS
    ]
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
        rotation = seed % len(baseline_configurations)
        configurations = (
            baseline_configurations[rotation:]
            + baseline_configurations[:rotation]
            + sensitivity_configurations
        )
        for (
            label,
            method,
            tau,
            update_scale,
            learning_rate_multiplier,
            is_baseline,
        ) in configurations:
            needs_baseline = (
                is_baseline
                and (seed, label) not in completed_baselines
            )
            needs_sensitivity = (
                label in sensitivity_labels
                and (
                    seed,
                    label,
                    learning_rate_multiplier,
                )
                not in completed_sensitivity
            )
            if not needs_baseline and not needs_sensitivity:
                continue
            stream = 0 if method == "ng" else 1
            rng = np.random.default_rng(data_seed + 2000 + stream)
            trajectory, summary = train(
                method,
                dataset,
                initial,
                base_learning_rates * learning_rate_multiplier,
                update_scale,
                CHECKPOINTS,
                rng,
                tau=tau,
                evaluation_neighborhood_scale=NEIGHBORHOOD_SCALE,
            )
            initial_objective = trajectory[0]["ng_objective"]
            final = trajectory[-1]
            common_run = {
                "dataset": dataset.name,
                "seed": seed,
                "method": label,
                "tau": tau,
                "update_neighborhood_scale": update_scale,
                "objective_neighborhood_scale": NEIGHBORHOOD_SCALE,
                **summary,
                "initial_ng_objective": initial_objective,
                "final_ng_objective": final["ng_objective"],
                "ng_objective_reduction": (
                    initial_objective - final["ng_objective"]
                ),
            }
            if needs_baseline:
                for row in trajectory:
                    trajectory_rows.append(
                        {
                            "dataset": dataset.name,
                            "seed": seed,
                            "method": label,
                            "tau": tau,
                            "update_neighborhood_scale": update_scale,
                            "objective_neighborhood_scale": (
                                NEIGHBORHOOD_SCALE
                            ),
                            **row,
                        }
                    )
                run_rows.append(common_run)
            if needs_sensitivity:
                for row in trajectory:
                    sensitivity_trajectory_rows.append(
                        {
                            "dataset": dataset.name,
                            "seed": seed,
                            "method": label,
                            "tau": tau,
                            "update_neighborhood_scale": update_scale,
                            "objective_neighborhood_scale": (
                                NEIGHBORHOOD_SCALE
                            ),
                            "learning_rate_multiplier": (
                                learning_rate_multiplier
                            ),
                            **row,
                        }
                    )
                sensitivity_run_rows.append(
                    {
                        **common_run,
                        "learning_rate_multiplier": (
                            learning_rate_multiplier
                        ),
                    }
                )
            print(
                "large_scale_learning:",
                f"seed={seed}",
                label,
                f"lr={learning_rate_multiplier:g}x",
                flush=True,
            )

    save_frame(trajectory_rows, output / "trajectory_raw.csv")
    save_frame(run_rows, output / "runs_raw.csv")
    save_frame(
        sensitivity_trajectory_rows,
        output / "learning_rate_trajectory_raw.csv",
    )
    save_frame(
        sensitivity_run_rows,
        output / "learning_rate_runs_raw.csv",
    )
    save_json(
        metadata(
            {
                "claim": "At C=2048 and d=32, BPM-NG reduces wall-clock learning time while preserving the fixed-lambda NG objective.",
                "statistical_unit": "paired random seed",
                "dataset": (
                    "Thirty-two equally weighted 32D Gaussians with fixed "
                    "centers of norm 8 and coordinate standard deviation 0.6."
                ),
                "seeds": list(range(N_SEEDS)),
                "updates": N_UPDATES,
                "evaluation_samples": N_EVALUATION,
                "initial_pool_samples": N_INITIAL_POOL,
                "n_prototypes": N_PROTOTYPES,
                "dimension": DIMENSION,
                "components": N_COMPONENTS,
                "learning_rate": {
                    "schedule": "geometric",
                    "start": 0.08,
                    "end": 0.01,
                },
                "learning_rate_sensitivity": {
                    "multipliers": list(LEARNING_RATE_MULTIPLIERS),
                    "methods": [
                        label for label, _, _, _ in SENSITIVITY_METHODS
                    ],
                    "note": (
                        "The 2x, 4x, 8x, and 16x schedules intentionally "
                        "exceed the "
                        "common sufficient one-step stability bound at early "
                        "updates."
                    ),
                },
                "neighborhood_scale": NEIGHBORHOOD_SCALE,
                "effective_neighborhood_scale_diagnostic": {
                    "candidate_probability": CANDIDATE_PROBABILITY,
                    "effective_scale": EFFECTIVE_NEIGHBORHOOD_SCALE,
                    "method": EFFECTIVE_EXACT_LABEL,
                    "update_scale": EFFECTIVE_NEIGHBORHOOD_SCALE,
                    "objective_scale": NEIGHBORHOOD_SCALE,
                    "runtime_used_for_comparison": False,
                },
                "taus": list(TAUS),
                "diagnostic_tau": DIAGNOSTIC_TAU,
                "pareto_representative_rule": (
                    "Among interior tau values, choose the median point with "
                    "the largest perpendicular distance from the line joining "
                    "the tau=0 and tau=1 endpoint medians after separately "
                    "normalizing speedup and retained objective reduction to "
                    "their endpoint ranges."
                ),
                "methods": [label for label, _, _, _ in METHODS],
                "paired_candidate_streams": (
                    "Candidate methods at the same tau use the same random "
                    "seed; all tau levels use matched data and initialization."
                ),
                "shared_initialization_input_order_and_schedule": True,
                "runtime_measurement": (
                    "Sum of wall-clock durations of learning updates; "
                    "checkpoint evaluation is excluded."
                ),
                "runtime_order": (
                    "The baseline method order is shifted cyclically by one "
                    "configuration across successive paired seeds."
                ),
                "master_seed": MASTER_SEED,
            }
        ),
        output / "metadata.json",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse complete saved configurations and run only missing ones.",
    )
    parser.add_argument(
        "--rerun-baseline",
        action="store_true",
        help=(
            "Rerun all baseline configurations with cyclically balanced "
            "method order while preserving learning-rate sensitivity results."
        ),
    )
    arguments = parser.parse_args()
    main(
        resume=arguments.resume or arguments.rerun_baseline,
        rerun_baseline=arguments.rerun_baseline,
    )
