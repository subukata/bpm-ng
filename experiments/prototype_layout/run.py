"""Run the paired uniform-square prototype-layout experiment."""

from __future__ import annotations

import numpy as np
import numba
from numba import njit

from experiments.artifacts import experiment_dir, metadata, save_frame, save_json
from experiments.estimators import candidate_probability, retention_probability
from experiments.learning import geometric_schedule


N_GRID = 100
N_PROTOTYPES = 64
N_UPDATES = 100_000
NEIGHBORHOOD_SCALE = 8.0
BUDGETS = (0.0, 0.10, 0.25, 0.50, 0.75, 1.0)
SEEDS = tuple(range(8))
LEARNING_RATE_START = 0.08
LEARNING_RATE_END = 0.001

METHODS = (
    ("IPW-ODKM", 0.0),
    ("BPM-NG", 0.10),
    ("BPM-NG", 0.25),
    ("BPM-NG", 0.50),
    ("BPM-NG", 0.75),
    ("Exact NG", 1.0),
)


def _uniform_grid() -> np.ndarray:
    coordinates = np.arange(N_GRID, dtype=float) / (N_GRID - 1)
    x, y = np.meshgrid(coordinates, coordinates, indexing="ij")
    return np.column_stack((x.ravel(), y.ravel()))


@njit(cache=True)
def _ipw_update(
    prototypes: np.ndarray,
    sample: np.ndarray,
    learning_rate: float,
    candidate_uniforms: np.ndarray,
    keep: float,
) -> int:
    candidate_count = 0
    winner = -1
    winner_distance = np.inf
    for prototype in range(prototypes.shape[0]):
        if candidate_uniforms[prototype] <= keep:
            candidate_count += 1
            squared = 0.0
            for coordinate in range(prototypes.shape[1]):
                difference = sample[coordinate] - prototypes[
                    prototype, coordinate
                ]
                squared += difference * difference
            if squared < winner_distance:
                winner = prototype
                winner_distance = squared

    if winner >= 0:
        weight = learning_rate / keep
        for coordinate in range(prototypes.shape[1]):
            prototypes[winner, coordinate] += weight * (
                sample[coordinate] - prototypes[winner, coordinate]
            )
    return candidate_count


@njit(cache=True)
def _ranked_update(
    prototypes: np.ndarray,
    sample: np.ndarray,
    learning_rate: float,
    candidate_uniforms: np.ndarray,
    keep: float,
    cand: float,
) -> int:
    selected = np.empty(prototypes.shape[0], dtype=np.int64)
    squared = np.empty(prototypes.shape[0], dtype=np.float64)
    candidate_count = 0
    for prototype in range(prototypes.shape[0]):
        if cand >= 1.0 or candidate_uniforms[prototype] <= cand:
            selected[candidate_count] = prototype
            value = 0.0
            for coordinate in range(prototypes.shape[1]):
                difference = sample[coordinate] - prototypes[
                    prototype, coordinate
                ]
                value += difference * difference
            squared[candidate_count] = value
            candidate_count += 1

    if candidate_count == 0:
        return 0

    order = np.argsort(
        squared[:candidate_count],
        kind="mergesort",
    )
    conditional_drop = 1.0 - keep / cand
    coefficient = 1.0 / cand
    for rank in range(candidate_count):
        prototype = selected[order[rank]]
        weight = learning_rate * coefficient
        for coordinate in range(prototypes.shape[1]):
            prototypes[prototype, coordinate] += weight * (
                sample[coordinate] - prototypes[prototype, coordinate]
            )
        coefficient *= conditional_drop
    return candidate_count


@njit(cache=True)
def _train_paired(
    initial: np.ndarray,
    input_points: np.ndarray,
    learning_rates: np.ndarray,
    candidate_uniforms: np.ndarray,
    keep: float,
    candidate_probabilities: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    trained = np.empty(
        (
            candidate_probabilities.size,
            initial.shape[0],
            initial.shape[1],
        ),
        dtype=np.float64,
    )
    for budget_index in range(candidate_probabilities.size):
        trained[budget_index] = initial
    candidate_totals = np.zeros(
        candidate_probabilities.size,
        dtype=np.int64,
    )

    for iteration in range(learning_rates.size):
        sample = input_points[iteration]
        uniforms = candidate_uniforms[iteration]
        learning_rate = learning_rates[iteration]
        candidate_totals[0] += _ipw_update(
            trained[0],
            sample,
            learning_rate,
            uniforms,
            keep,
        )
        for budget_index in range(1, candidate_probabilities.size):
            candidate_totals[budget_index] += _ranked_update(
                trained[budget_index],
                sample,
                learning_rate,
                uniforms,
                keep,
                candidate_probabilities[budget_index],
            )

    return trained, candidate_totals


def _quantization_summary(
    data: np.ndarray,
    prototypes: np.ndarray,
) -> tuple[float, int]:
    differences = data[:, None, :] - prototypes[None, :, :]
    squared = np.einsum("ncd,ncd->nc", differences, differences)
    assignments = np.argmin(squared, axis=1)
    return (
        float(np.min(squared, axis=1).mean()),
        int(np.unique(assignments).size),
    )


def main() -> None:
    data = _uniform_grid()
    learning_rates = geometric_schedule(
        LEARNING_RATE_START,
        LEARNING_RATE_END,
        N_UPDATES,
    )
    prototype_rows: list[dict[str, float | int | str]] = []
    summary_rows: list[dict[str, float | int | str]] = []

    for seed in SEEDS:
        seed_sequence = np.random.SeedSequence(seed)
        initialization_seed, input_seed, candidate_seed = seed_sequence.spawn(3)
        initialization_rng = np.random.default_rng(initialization_seed)
        input_rng = np.random.default_rng(input_seed)
        candidate_rng = np.random.default_rng(candidate_seed)

        initial_indices = initialization_rng.choice(
            data.shape[0],
            size=N_PROTOTYPES,
            replace=False,
        )
        initial = data[initial_indices].copy()
        input_indices = input_rng.integers(
            0,
            data.shape[0],
            size=N_UPDATES,
        )
        candidate_uniforms = candidate_rng.random(
            (N_UPDATES, N_PROTOTYPES)
        )
        keep = retention_probability(NEIGHBORHOOD_SCALE)
        candidate_probabilities = np.asarray(
            [
                candidate_probability(NEIGHBORHOOD_SCALE, tau)
                for tau in BUDGETS
            ],
            dtype=float,
        )
        trained, candidate_total_values = _train_paired(
            initial,
            data[input_indices],
            learning_rates,
            candidate_uniforms,
            keep,
            candidate_probabilities,
        )
        candidate_totals = dict(
            zip(
                METHODS,
                map(int, candidate_total_values),
            )
        )

        layouts = (("Initial", None, initial),) + tuple(
            (method, tau, trained[index])
            for index, (method, tau) in enumerate(METHODS)
        )
        for method, tau, prototypes in layouts:
            candidate_rate = (
                np.nan
                if tau is None
                else candidate_probability(NEIGHBORHOOD_SCALE, tau)
            )
            for prototype, (x, y) in enumerate(prototypes):
                prototype_rows.append(
                    {
                        "seed": seed,
                        "method": method,
                        "tau": tau,
                        "candidate_probability": candidate_rate,
                        "prototype": prototype,
                        "x": float(x),
                        "y": float(y),
                    }
                )

            quantization_error, occupied_prototypes = _quantization_summary(
                data,
                prototypes,
            )
            summary_rows.append(
                {
                    "seed": seed,
                    "method": method,
                    "tau": tau,
                    "candidate_probability": candidate_rate,
                    "quantization_error": quantization_error,
                    "occupied_prototypes": occupied_prototypes,
                    "mean_candidate_count": (
                        np.nan
                        if method == "Initial"
                        else candidate_totals[(method, tau)] / N_UPDATES
                    ),
                }
            )

        print(f"prototype_layout: seed={seed}", flush=True)

    output = experiment_dir("prototype_layout")
    save_frame(prototype_rows, output / "prototypes_raw.csv")
    save_frame(summary_rows, output / "summary_raw.csv")
    save_json(
        metadata(
            {
                "claim": (
                    "A pre-specified seed visualizes the finite-horizon "
                    "prototype layouts, while optimal matching over paired "
                    "seeds quantifies how distance to the exact-NG set "
                    "changes across candidate budgets."
                ),
                "statistical_unit": "paired random seed",
                "dataset": (
                    "Cartesian 100 by 100 grid on the unit square; inputs are "
                    "sampled uniformly with replacement."
                ),
                "seeds": list(SEEDS),
                "displayed_seed": 0,
                "n_prototypes": N_PROTOTYPES,
                "updates": N_UPDATES,
                "neighborhood_scale": NEIGHBORHOOD_SCALE,
                "methods": [
                    {"name": method, "tau": tau}
                    for method, tau in METHODS
                ],
                "learning_rate": {
                    "schedule": "geometric",
                    "start": LEARNING_RATE_START,
                    "end": LEARNING_RATE_END,
                },
                "initialization": (
                    "64 distinct data points sampled uniformly without "
                    "replacement."
                ),
                "paired_conditions": (
                    "Initial prototypes, input sequence, learning-rate "
                    "schedule, lambda, and per-prototype candidate uniforms "
                    "are shared within each seed."
                ),
                "prototype_update": (
                    "Numba-compiled in-place update; no C by d "
                    "prototype-array copy is performed per input."
                ),
                "numba": numba.__version__,
                "figure_design": {
                    "figure_type": (
                        "four equal-aspect spatial panels and one paired "
                        "expected-candidate-fraction curve for matched "
                        "distance"
                    ),
                    "aggregation": (
                        "raw paired seed distances with median and IQR"
                    ),
                    "uncertainty": (
                        "none in the pre-specified spatial example; IQR "
                        "over eight paired seeds for matched distance"
                    ),
                    "final_width": "0.75 text width",
                    "grid": (
                        "none for spatial panels; y major for the "
                        "matched-distance panel"
                    ),
                    "font": "STIXGeneral and STIX Mathtext",
                    "failure_cases": (
                        "The displayed seed was fixed before inspection; no "
                        "seed was selected for visual regularity, and "
                        "nonmonotone budget responses remain visible."
                    ),
                },
            }
        ),
        output / "metadata.json",
    )


if __name__ == "__main__":
    main()
