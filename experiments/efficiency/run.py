"""Measure error-cost trade-offs and complete per-update runtimes."""

from __future__ import annotations

from dataclasses import replace
from time import perf_counter_ns

import numpy as np
import pandas as pd

from experiments.artifacts import experiment_dir, metadata, save_json
from experiments.config import (
    EFFICIENCY_DRAWS,
    EFFICIENCY_STATES,
    FIXED_C,
    FIXED_D,
    FIXED_LAMBDA,
    MASTER_SEED,
    TAU_GRID,
    TIMING_REPETITIONS,
)
from experiments.estimators import (
    bpm_trials,
    candidate_indices,
    candidate_probability,
    ipw_average_trials,
    make_fixed_state,
    subsampled_ng_trials,
    subsampled_ng_squared_bias,
    timed_method_update,
)


def main() -> None:
    output = experiment_dir("efficiency")
    _tradeoff().to_csv(output / "tradeoff_raw.csv", index=False)
    _subsampled_target_distortion().to_csv(
        output / "subsampled_target_distortion.csv", index=False
    )
    _timings().to_csv(output / "timing_raw.csv", index=False)
    _tau_scaling_timings().to_csv(
        output / "tau_scaling_timing_raw.csv", index=False
    )
    _candidate_generation().to_csv(
        output / "candidate_generation_raw.csv", index=False
    )
    save_json(
        metadata(
            {
                "claims": [
                    "BPM-NG traces an error-distance-evaluation frontier.",
                    "Simple subsampled NG trades structured bias for lower variance.",
                    "Subsampled NG changes both the magnitude and direction of the conditional mean update.",
                    "IPW-ODKM, BPM-NG, and exact NG update times are compared under identical implementation conditions.",
                    "Five BPM-NG tau settings and the direct IPW-ODKM and exact NG implementations are timed together.",
                    "Geometric skips avoid an O(C) Bernoulli scan for sparse candidates.",
                ],
                "tradeoff_states": EFFICIENCY_STATES,
                "tradeoff_draws": EFFICIENCY_DRAWS,
                "timing_repetitions": TIMING_REPETITIONS,
                "tau_scaling_factors": ["C", "d"],
                "tau_scaling_taus": [0.0, 0.25, 0.5, 0.75, 1.0],
                "tau_scaling_baselines": ["IPW-ODKM", "Exact NG"],
                "master_seed": MASTER_SEED,
            }
        ),
        output / "metadata.json",
    )
    print("efficiency: tradeoff and timing artifacts saved")


def _tradeoff() -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for state_id in range(EFFICIENCY_STATES):
        rng = np.random.default_rng(MASTER_SEED + 3000 + state_id)
        state = make_fixed_state(rng, FIXED_C, FIXED_D, FIXED_LAMBDA)
        for tau in TAU_GRID:
            cand = candidate_probability(FIXED_LAMBDA, float(tau))
            for method, trials in (
                (
                    "BPM-NG",
                    bpm_trials(
                        state, float(tau), EFFICIENCY_DRAWS, rng
                    ),
                ),
                (
                    "Subsampled NG",
                    subsampled_ng_trials(
                        state, cand, EFFICIENCY_DRAWS, rng
                    ),
                ),
            ):
                frames.append(
                    _trial_frame(
                        trials,
                        state_id,
                        method,
                        f"tau={tau:g}",
                        tau,
                        theoretical_squared_bias=(
                            subsampled_ng_squared_bias(state, cand)
                            if method == "Subsampled NG"
                            else 0.0
                        ),
                    )
                )
        for averages in (1, 2, 4, 8):
            frames.append(
                _trial_frame(
                    ipw_average_trials(
                        state, averages, EFFICIENCY_DRAWS, rng
                    ),
                    state_id,
                    "Averaged IPW-ODKM",
                    f"K={averages}",
                    np.nan,
                    theoretical_squared_bias=0.0,
                )
            )
        frames.append(
            pd.DataFrame(
                {
                    "state": [state_id],
                    "draw": [0],
                    "method": ["Exact NG"],
                    "configuration": ["all"],
                    "tau": [1.0],
                    "mse": [0.0],
                    "candidate_count": [FIXED_C],
                    "effective_updates": [
                        _exact_effective_updates(FIXED_C, FIXED_LAMBDA)
                    ],
                    "theoretical_squared_bias": [0.0],
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def _trial_frame(
    trials: dict[str, np.ndarray],
    state: int,
    method: str,
    configuration: str,
    tau: float,
    *,
    theoretical_squared_bias: float,
) -> pd.DataFrame:
    draws = trials["mse"].size
    return pd.DataFrame(
        {
            "state": state,
            "draw": np.arange(draws),
            "method": method,
            "configuration": configuration,
            "tau": tau,
            "theoretical_squared_bias": theoretical_squared_bias,
            **trials,
        }
    )


def _subsampled_target_distortion() -> pd.DataFrame:
    rows: list[dict[str, float | int]] = []
    ranks = np.arange(FIXED_C)
    drop = np.exp(-1.0 / FIXED_LAMBDA)
    for state_id in range(EFFICIENCY_STATES):
        rng = np.random.default_rng(MASTER_SEED + 3000 + state_id)
        state = make_fixed_state(rng, FIXED_C, FIXED_D, FIXED_LAMBDA)
        exact = state.exact_coefficients
        squared = state.squared_displacements
        exact_norm = float(squared @ exact**2)
        for tau in TAU_GRID:
            inclusion = candidate_probability(FIXED_LAMBDA, float(tau))
            rank_decay = 1.0 - inclusion + inclusion * drop
            mean = inclusion * rank_decay**ranks
            mean_norm = float(squared @ mean**2)
            inner = float(squared @ (mean * exact))
            cosine = inner / np.sqrt(mean_norm * exact_norm)
            cosine = float(np.clip(cosine, -1.0, 1.0))
            squared_bias = float(squared @ (mean - exact) ** 2)
            effective_scale = -1.0 / np.log(rank_decay)
            rows.append(
                {
                    "state": state_id,
                    "tau": tau,
                    "inclusion_probability": inclusion,
                    "expected_candidates": FIXED_C * inclusion,
                    "relative_mean_bias": np.sqrt(
                        squared_bias / exact_norm
                    ),
                    "mean_direction_angle_degrees": np.degrees(
                        np.arccos(cosine)
                    ),
                    "scale_adjusted_direction_error": np.sqrt(
                        max(0.0, 1.0 - cosine**2)
                    ),
                    "mean_magnitude_ratio": np.sqrt(
                        mean_norm / exact_norm
                    ),
                    "effective_scale_ratio": (
                        effective_scale / FIXED_LAMBDA
                    ),
                }
            )
    return pd.DataFrame(rows)


def _exact_effective_updates(
    n_prototypes: int, neighborhood_scale: float
) -> float:
    weights = np.exp(-np.arange(n_prototypes) / neighborhood_scale)
    return float(weights.sum() ** 2 / (weights @ weights))


def _timings() -> pd.DataFrame:
    base = {"C": 2048, "d": 32, "lambda": 8.0, "tau": 0.5}
    sweeps = {
        "C": (128, 512, 2048, 8192),
        "d": (4, 32, 128, 512),
        "lambda": (2.0, 8.0, 32.0, 128.0),
        "tau": (0.0, 0.25, 0.5, 0.75, 1.0),
    }
    methods = ("IPW-ODKM", "BPM-NG", "Exact NG")
    rows: list[dict[str, float | int | str]] = []
    condition = 0
    for factor, levels in sweeps.items():
        for level in levels:
            setting = dict(base)
            setting[factor] = level
            state_rng = np.random.default_rng(MASTER_SEED + 4000)
            state = make_fixed_state(
                state_rng,
                int(setting["C"]),
                int(setting["d"]),
                float(setting["lambda"]),
            )
            permutation = state_rng.permutation(state.n_prototypes)
            state = replace(
                state,
                prototypes=state.prototypes[permutation],
                squared_displacements=state.squared_displacements[permutation],
                exact_coefficients=state.exact_coefficients[permutation],
            )
            method_states = {
                method: replace(
                    state, prototypes=state.prototypes.copy()
                )
                for method in methods
            }
            method_rngs = {
                method: np.random.default_rng(
                    MASTER_SEED + 5000 + 10 * condition + method_index
                )
                for method_index, method in enumerate(methods)
            }
            for method in methods:
                for _ in range(5):
                    timed_method_update(
                        method_states[method],
                        method,
                        method_rngs[method],
                        tau=float(setting["tau"]),
                    )
            order_rng = np.random.default_rng(
                MASTER_SEED + 6000 + condition
            )
            for repetition in range(TIMING_REPETITIONS):
                for method in order_rng.permutation(methods):
                    timing = timed_method_update(
                        method_states[method],
                        method,
                        method_rngs[method],
                        tau=float(setting["tau"]),
                    )
                    rows.append(
                        {
                            "factor": factor,
                            "level": level,
                            "method": method,
                            "repetition": repetition,
                            **setting,
                            **timing,
                        }
                    )
            condition += 1
    return pd.DataFrame(rows)


def _tau_scaling_timings() -> pd.DataFrame:
    base = {"C": 2048, "d": 32, "lambda": 8.0}
    sweeps = {
        "C": (128, 512, 2048, 8192),
        "d": (4, 32, 128, 512),
    }
    taus = (0.0, 0.25, 0.5, 0.75, 1.0)
    configurations = [
        (f"BPM-NG tau={tau:g}", "BPM-NG", tau) for tau in taus
    ] + [
        ("IPW-ODKM", "IPW-ODKM", None),
        ("Exact NG", "Exact NG", None),
    ]
    rows: list[dict[str, float | int | str]] = []
    condition = 0
    for factor, levels in sweeps.items():
        for level in levels:
            setting = dict(base)
            setting[factor] = level
            state_rng = np.random.default_rng(MASTER_SEED + 9000)
            state = make_fixed_state(
                state_rng,
                int(setting["C"]),
                int(setting["d"]),
                float(setting["lambda"]),
            )
            permutation = state_rng.permutation(state.n_prototypes)
            state = replace(
                state,
                prototypes=state.prototypes[permutation],
                squared_displacements=state.squared_displacements[permutation],
                exact_coefficients=state.exact_coefficients[permutation],
            )
            configuration_states = {
                label: replace(state, prototypes=state.prototypes.copy())
                for label, _, _ in configurations
            }
            configuration_rngs = {
                label: np.random.default_rng(
                    MASTER_SEED + 10000 + 10 * condition + index
                )
                for index, (label, _, _) in enumerate(configurations)
            }
            for label, method, tau in configurations:
                for _ in range(5):
                    timed_method_update(
                        configuration_states[label],
                        method,
                        configuration_rngs[label],
                        tau=0.5 if tau is None else tau,
                    )
            order_rng = np.random.default_rng(
                MASTER_SEED + 11000 + condition
            )
            for repetition in range(TIMING_REPETITIONS):
                for configuration_index in order_rng.permutation(
                    len(configurations)
                ):
                    label, method, tau = configurations[
                        int(configuration_index)
                    ]
                    timing = timed_method_update(
                        configuration_states[label],
                        method,
                        configuration_rngs[label],
                        tau=0.5 if tau is None else tau,
                    )
                    rows.append(
                        {
                            "factor": factor,
                            "level": level,
                            "configuration": label,
                            "method": method,
                            "tau": np.nan if tau is None else tau,
                            "repetition": repetition,
                            **setting,
                            **timing,
                        }
                    )
            condition += 1
    return pd.DataFrame(rows)


def _candidate_generation() -> pd.DataFrame:
    rows: list[dict[str, float | int | str]] = []
    condition = 0
    for size in (10_000, 100_000, 1_000_000):
        for probability in (0.0001, 0.001, 0.01, 0.1):
            for mode in ("bernoulli", "geometric"):
                rng = np.random.default_rng(MASTER_SEED + 8000 + condition)
                for _ in range(3):
                    candidate_indices(rng, size, probability, mode)
                for repetition in range(40):
                    started = perf_counter_ns()
                    selected = candidate_indices(
                        rng, size, probability, mode
                    )
                    elapsed = perf_counter_ns() - started
                    rows.append(
                        {
                            "size": size,
                            "probability": probability,
                            "expected_candidates": size * probability,
                            "candidate_mode": mode,
                            "repetition": repetition,
                            "candidate_count": selected.size,
                            "candidate_ns": elapsed,
                        }
                    )
            condition += 1
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
