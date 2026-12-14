"""Separate inverse-probability correction from marginalization and sweep factors."""

from __future__ import annotations

import numpy as np
import pandas as pd

from experiments.artifacts import experiment_dir, metadata, save_json
from experiments.config import (
    FIXED_C,
    FIXED_D,
    FIXED_LAMBDA,
    MASTER_SEED,
    MSE_STATES,
    SENSITIVITY_DRAWS,
    SENSITIVITY_STATES,
    TAU_GRID,
)
from experiments.estimators import (
    bpm_trials,
    candidate_probability,
    make_fixed_state,
    retention_probability,
    theoretical_bpm_mse,
)


def main() -> None:
    output = experiment_dir("ablation_sensitivity")
    _ablation().to_csv(output / "ablation_raw.csv", index=False)
    _sensitivity().to_csv(output / "sensitivity_raw.csv", index=False)
    _lambda_tradeoff().to_csv(
        output / "lambda_tradeoff_raw.csv", index=False
    )
    save_json(
        metadata(
            {
                "claims": [
                    "Inverse-probability correction removes ODKM bias.",
                    "Candidate-rank marginalization reduces IPW variance.",
                    "C, d, lambda, and tau sensitivities are assessed one factor at a time.",
                    "Candidate-count--MSE curves are compared at lambda in {2, 8, 32} on paired fixed states.",
                ],
                "states": SENSITIVITY_STATES,
                "draws_per_state": SENSITIVITY_DRAWS,
                "master_seed": MASTER_SEED,
            }
        ),
        output / "metadata.json",
    )
    print("ablation_sensitivity: artifacts saved")


def _ablation() -> pd.DataFrame:
    rows: list[dict[str, float | int | str]] = []
    for state_id in range(SENSITIVITY_STATES):
        rng = np.random.default_rng(MASTER_SEED + 6000 + state_id)
        state = make_fixed_state(rng, FIXED_C, FIXED_D, FIXED_LAMBDA)
        keep = retention_probability(FIXED_LAMBDA)
        masks = rng.random((SENSITIVITY_DRAWS, FIXED_C)) < keep
        has_winner = masks.any(axis=1)
        winners = masks.argmax(axis=1)
        for label, weight in (("ODKM", 1.0), ("IPW-ODKM", 1.0 / keep)):
            coefficients = np.zeros_like(masks, dtype=float)
            active_rows = np.flatnonzero(has_winner)
            coefficients[active_rows, winners[active_rows]] = weight
            rows.append(
                _ablation_row(
                    state_id,
                    label,
                    coefficients,
                    state,
                    masks.sum(axis=1),
                )
            )
        trials = bpm_trials(
            state, 0.5, SENSITIVITY_DRAWS, rng
        )
        rows.append(
            {
                "state": state_id,
                "method": "BPM-NG tau=0.5",
                "empirical_mse": float(trials["mse"].mean()),
                "relative_bias": _bpm_relative_bias(state, 0.5, rng),
                "mean_candidates": float(trials["candidate_count"].mean()),
                "mean_effective_updates": float(
                    trials["effective_updates"].mean()
                ),
            }
        )
        rows.append(
            {
                "state": state_id,
                "method": "Exact NG",
                "empirical_mse": 0.0,
                "relative_bias": 0.0,
                "mean_candidates": FIXED_C,
                "mean_effective_updates": _effective(
                    state.exact_coefficients
                ),
            }
        )
    return pd.DataFrame(rows)


def _lambda_tradeoff() -> pd.DataFrame:
    rows: list[dict[str, float | int]] = []
    for state_id in range(MSE_STATES):
        state_seed = MASTER_SEED + 8000 + state_id
        for neighborhood_scale in (2.0, 8.0, 32.0):
            state = make_fixed_state(
                np.random.default_rng(state_seed),
                FIXED_C,
                FIXED_D,
                neighborhood_scale,
            )
            exact_norm = float(
                state.squared_displacements
                @ state.exact_coefficients**2
            )
            for tau in TAU_GRID:
                theoretical_mse = max(
                    0.0, theoretical_bpm_mse(state, float(tau))
                )
                rows.append(
                    {
                        "state": state_id,
                        "C": FIXED_C,
                        "d": FIXED_D,
                        "lambda": neighborhood_scale,
                        "tau": float(tau),
                        "expected_candidates": (
                            FIXED_C
                            * candidate_probability(
                                neighborhood_scale, float(tau)
                            )
                        ),
                        "theoretical_mse": theoretical_mse,
                        "normalized_mse": theoretical_mse / exact_norm,
                    }
                )
    return pd.DataFrame(rows)


def _ablation_row(
    state_id: int,
    label: str,
    coefficients: np.ndarray,
    state,
    candidate_counts: np.ndarray,
) -> dict[str, float | int | str]:
    errors = (
        (coefficients - state.exact_coefficients) ** 2
        * state.squared_displacements
    ).sum(axis=1)
    mean_coefficients = coefficients.mean(axis=0)
    exact_norm = float(
        state.squared_displacements @ state.exact_coefficients**2
    )
    bias = float(
        state.squared_displacements
        @ (mean_coefficients - state.exact_coefficients) ** 2
    )
    effective = np.array([_effective(row) for row in coefficients])
    return {
        "state": state_id,
        "method": label,
        "empirical_mse": float(errors.mean()),
        "relative_bias": np.sqrt(bias / exact_norm),
        "mean_candidates": float(candidate_counts.mean()),
        "mean_effective_updates": float(effective.mean()),
    }


def _bpm_relative_bias(state, tau: float, rng: np.random.Generator) -> float:
    keep = retention_probability(state.neighborhood_scale)
    cand = candidate_probability(state.neighborhood_scale, tau)
    masks = rng.random((SENSITIVITY_DRAWS, state.n_prototypes)) < cand
    ranks = np.cumsum(masks, axis=1) - 1
    coefficients = (
        masks
        * (1.0 - keep / cand) ** np.maximum(ranks, 0)
        / cand
    )
    mean_coefficients = coefficients.mean(axis=0)
    squared = state.squared_displacements
    exact = state.exact_coefficients
    return float(
        np.sqrt(
            (squared @ (mean_coefficients - exact) ** 2)
            / (squared @ exact**2)
        )
    )


def _effective(weights: np.ndarray) -> float:
    denominator = float(weights @ weights)
    return float(weights.sum() ** 2 / denominator) if denominator else 0.0


def _sensitivity() -> pd.DataFrame:
    base = {"C": FIXED_C, "d": FIXED_D, "lambda": FIXED_LAMBDA, "tau": 0.5}
    sweeps = {
        "C": (32, 64, 128),
        "d": (4, 16, 64),
        "lambda": (2.0, 8.0, 32.0),
        "tau": (0.0, 0.25, 0.5, 0.75, 1.0),
    }
    rows: list[dict[str, float | int | str]] = []
    condition = 0
    for factor, levels in sweeps.items():
        for level in levels:
            setting = dict(base)
            setting[factor] = level
            for state_id in range(SENSITIVITY_STATES):
                rng = np.random.default_rng(
                    MASTER_SEED + 7000 + 100 * condition + state_id
                )
                state = make_fixed_state(
                    rng,
                    int(setting["C"]),
                    int(setting["d"]),
                    float(setting["lambda"]),
                )
                trials = bpm_trials(
                    state,
                    float(setting["tau"]),
                    SENSITIVITY_DRAWS,
                    rng,
                )
                exact_norm = float(
                    state.squared_displacements
                    @ state.exact_coefficients**2
                )
                rows.append(
                    {
                        "factor": factor,
                        "level": level,
                        "state": state_id,
                        **setting,
                        "empirical_mse": float(trials["mse"].mean()),
                        "theoretical_mse": theoretical_bpm_mse(
                            state, float(setting["tau"])
                        ),
                        "normalized_mse": float(
                            trials["mse"].mean() / exact_norm
                        ),
                        "mean_candidates": float(
                            trials["candidate_count"].mean()
                        ),
                        "expected_candidates": (
                            int(setting["C"])
                            * candidate_probability(
                                float(setting["lambda"]),
                                float(setting["tau"]),
                            )
                        ),
                        "mean_effective_updates": float(
                            trials["effective_updates"].mean()
                        ),
                    }
                )
            condition += 1
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
