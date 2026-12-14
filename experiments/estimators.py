"""Exact NG, IPW-ODKM, and BPM-NG estimators."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns

import numpy as np


@dataclass(frozen=True)
class FixedState:
    """One input and prototype configuration in distance-rank order."""

    x: np.ndarray
    prototypes: np.ndarray
    squared_displacements: np.ndarray
    exact_coefficients: np.ndarray
    neighborhood_scale: float

    @property
    def n_prototypes(self) -> int:
        return self.prototypes.shape[0]


def retention_probability(neighborhood_scale: float) -> float:
    if neighborhood_scale <= 0:
        raise ValueError("neighborhood_scale must be positive")
    return float(-np.expm1(-1.0 / neighborhood_scale))


def candidate_probability(neighborhood_scale: float, tau: float) -> float:
    if not 0.0 <= tau <= 1.0:
        raise ValueError("tau must be in [0, 1]")
    keep = retention_probability(neighborhood_scale)
    return keep + tau * (1.0 - keep)


def make_fixed_state(
    rng: np.random.Generator,
    n_prototypes: int,
    dimension: int,
    neighborhood_scale: float,
) -> FixedState:
    x = rng.normal(size=dimension)
    prototypes = rng.normal(size=(n_prototypes, dimension))
    differences = x - prototypes
    squared = np.einsum("ij,ij->i", differences, differences)
    order = np.lexsort((np.arange(n_prototypes), squared))
    drop = 1.0 - retention_probability(neighborhood_scale)
    return FixedState(
        x=x,
        prototypes=prototypes[order],
        squared_displacements=squared[order],
        exact_coefficients=drop ** np.arange(n_prototypes),
        neighborhood_scale=neighborhood_scale,
    )


def theoretical_bpm_mse(state: FixedState, tau: float) -> float:
    keep = retention_probability(state.neighborhood_scale)
    drop = 1.0 - keep
    cand = candidate_probability(state.neighborhood_scale, tau)
    ranks = np.arange(state.n_prototypes)
    second_moment = (
        (1.0 / cand)
        * (1.0 - 2.0 * keep + keep * keep / cand) ** ranks
    )
    variance = second_moment - drop ** (2 * ranks)
    return float(state.squared_displacements @ variance)


def bpm_trials(
    state: FixedState,
    tau: float,
    draws: int,
    rng: np.random.Generator,
    *,
    sample_second_stage: bool = False,
) -> dict[str, np.ndarray]:
    """Draw BPM-NG estimates; optionally pair each with raw two-stage IPW."""
    keep = retention_probability(state.neighborhood_scale)
    cand = candidate_probability(state.neighborhood_scale, tau)
    conditional = keep / cand
    masks = rng.random((draws, state.n_prototypes)) < cand
    candidate_ranks = np.cumsum(masks, axis=1) - 1
    residual_drop = 1.0 - conditional
    coefficients = (
        masks
        * residual_drop ** np.maximum(candidate_ranks, 0)
        / cand
    )
    squared = state.squared_displacements
    exact = state.exact_coefficients
    result = {
        "mse": ((coefficients - exact) ** 2 * squared).sum(axis=1),
        "candidate_count": masks.sum(axis=1),
        "effective_updates": _effective_count(coefficients),
        "coefficient_sum": coefficients.sum(axis=1),
    }
    if sample_second_stage:
        final_masks = masks & (rng.random(masks.shape) < conditional)
        has_winner = final_masks.any(axis=1)
        winner = final_masks.argmax(axis=1)
        raw = np.zeros_like(coefficients)
        rows = np.flatnonzero(has_winner)
        raw[rows, winner[rows]] = 1.0 / keep
        result["raw_mse"] = ((raw - exact) ** 2 * squared).sum(axis=1)
        result["removed_mse"] = (
            (raw - coefficients) ** 2 * squared
        ).sum(axis=1)
    return result


def ipw_mean_path(
    state: FixedState,
    checkpoints: np.ndarray,
    rng: np.random.Generator,
) -> list[dict[str, float]]:
    """Track Monte Carlo mean convergence without materializing directions."""
    keep = retention_probability(state.neighborhood_scale)
    winners = rng.geometric(keep, size=int(checkpoints[-1])) - 1
    base_error = float(
        state.squared_displacements @ state.exact_coefficients**2
    )
    counts = np.zeros(state.n_prototypes, dtype=np.int64)
    cumulative_mse = 0.0
    rows: list[dict[str, float]] = []
    previous = 0
    for checkpoint in checkpoints:
        segment = winners[previous:checkpoint]
        valid = segment[segment < state.n_prototypes]
        counts += np.bincount(valid, minlength=state.n_prototypes)
        for winner in segment:
            error = base_error
            if winner < state.n_prototypes:
                exact = state.exact_coefficients[winner]
                error += state.squared_displacements[winner] * (
                    (1.0 / keep - exact) ** 2 - exact**2
                )
            cumulative_mse += error
        mean_coefficients = counts / (checkpoint * keep)
        mean_error = float(
            state.squared_displacements
            @ (mean_coefficients - state.exact_coefficients) ** 2
        )
        exact_norm = float(
            state.squared_displacements @ state.exact_coefficients**2
        )
        rows.append(
            {
                "draws": int(checkpoint),
                "relative_direction_bias": np.sqrt(mean_error / exact_norm),
                "coefficient_rmse": float(
                    np.sqrt(
                        np.mean(
                            (mean_coefficients - state.exact_coefficients) ** 2
                        )
                    )
                ),
                "estimated_conditional_mse": cumulative_mse / checkpoint,
            }
        )
        previous = int(checkpoint)
    return rows


def ipw_average_trials(
    state: FixedState,
    averages: int,
    draws: int,
    rng: np.random.Generator,
) -> dict[str, np.ndarray]:
    keep = retention_probability(state.neighborhood_scale)
    masks = rng.random((draws, averages, state.n_prototypes)) < keep
    has_winner = masks.any(axis=2)
    winners = masks.argmax(axis=2)
    coefficients = np.zeros((draws, state.n_prototypes))
    for column in range(averages):
        rows = np.flatnonzero(has_winner[:, column])
        np.add.at(
            coefficients,
            (rows, winners[rows, column]),
            1.0 / (averages * keep),
        )
    return {
        "mse": (
            (coefficients - state.exact_coefficients) ** 2
            * state.squared_displacements
        ).sum(axis=1),
        "candidate_count": masks.sum(axis=(1, 2)),
        "effective_updates": _effective_count(coefficients),
    }


def subsampled_ng_trials(
    state: FixedState,
    inclusion_probability: float,
    draws: int,
    rng: np.random.Generator,
) -> dict[str, np.ndarray]:
    masks = rng.random((draws, state.n_prototypes)) < inclusion_probability
    ranks = np.cumsum(masks, axis=1) - 1
    coefficients = masks * np.exp(
        -np.maximum(ranks, 0) / state.neighborhood_scale
    )
    return {
        "mse": (
            (coefficients - state.exact_coefficients) ** 2
            * state.squared_displacements
        ).sum(axis=1),
        "candidate_count": masks.sum(axis=1),
        "effective_updates": _effective_count(coefficients),
    }


def subsampled_ng_squared_bias(
    state: FixedState,
    inclusion_probability: float,
) -> float:
    squared_bias, _ = subsampled_ng_bias_variance(
        state, inclusion_probability
    )
    return squared_bias


def subsampled_ng_bias_variance(
    state: FixedState,
    inclusion_probability: float,
) -> tuple[float, float]:
    drop = np.exp(-1.0 / state.neighborhood_scale)
    ranks = np.arange(state.n_prototypes)
    mean = inclusion_probability * (
        1.0 - inclusion_probability + inclusion_probability * drop
    ) ** ranks
    second_moment = inclusion_probability * (
        1.0 - inclusion_probability
        + inclusion_probability * drop**2
    ) ** ranks
    squared_bias = float(
        state.squared_displacements
        @ (mean - state.exact_coefficients) ** 2
    )
    variance = float(
        state.squared_displacements @ (second_moment - mean**2)
    )
    return squared_bias, variance


def candidate_indices(
    rng: np.random.Generator,
    size: int,
    probability: float,
    mode: str,
) -> np.ndarray:
    if probability >= 1.0:
        return np.arange(size)
    if mode == "bernoulli":
        return np.flatnonzero(rng.random(size) < probability)
    if mode != "geometric":
        raise ValueError(f"unknown candidate mode: {mode}")
    selected: list[np.ndarray] = []
    position = -1
    expected = size * probability
    batch = max(32, int(expected + 10 * np.sqrt(expected + 1)))
    while position < size:
        positions = position + np.cumsum(rng.geometric(probability, batch))
        valid = positions[positions < size]
        if valid.size:
            selected.append(valid)
        if valid.size < positions.size:
            break
        position = int(positions[-1])
    return np.concatenate(selected).astype(int) if selected else np.empty(0, int)


def timed_method_update(
    state: FixedState,
    method: str,
    rng: np.random.Generator,
    *,
    tau: float,
    learning_rate: float = 0.01,
    top_k: int | None = None,
) -> dict[str, int]:
    """Time one complete update.  Added in revision 1: "Sub-NG" and "Scaled Sub-NG" (the candidates of BPM-NG
    with the NG weights of the candidate ranks, the latter divided by q = p_cand(tau)) and "Truncated NG" (all
    distances, the top_k nearest by partial selection, NG weights of ranks 0..top_k-1, not renormalized)."""
    keep = retention_probability(state.neighborhood_scale)
    if method == "Truncated NG" and (top_k is None or top_k < 1):
        raise ValueError("Truncated NG requires top_k >= 1")
    start = perf_counter_ns()
    if method == "IPW-ODKM":
        cand = keep
        selected = candidate_indices(
            rng, state.n_prototypes, cand, "geometric"
        )
    elif method in {"BPM-NG", "Sub-NG", "Scaled Sub-NG"}:
        cand = candidate_probability(state.neighborhood_scale, tau)
        selected = candidate_indices(
            rng, state.n_prototypes, cand, "geometric"
        )
    elif method in {"Exact NG", "Truncated NG"}:
        cand = 1.0
        selected = np.arange(state.n_prototypes)
    else:
        raise ValueError(f"unknown method: {method}")

    if selected.size == 0:
        return {
            "candidate_count": 0,
            "total_ns": perf_counter_ns() - start,
        }

    differences = state.x - state.prototypes[selected]
    squared = np.einsum("ij,ij->i", differences, differences)
    if method == "IPW-ODKM" or (method == "BPM-NG" and tau == 0.0):
        active = np.array([int(np.argmin(squared))])
        weights = np.array([1.0 / cand])
    elif method == "Truncated NG" and top_k < selected.size:
        nearest = np.argpartition(squared, top_k - 1)[:top_k]
        active = nearest[np.lexsort((selected[nearest], squared[nearest]))]
        weights = (1.0 - keep) ** np.arange(active.size)
    else:
        active = np.lexsort((selected, squared))
        if method in {"Exact NG", "Truncated NG", "Sub-NG"}:
            weights = (1.0 - keep) ** np.arange(active.size)
        elif method == "Scaled Sub-NG":
            weights = (1.0 - keep) ** np.arange(active.size) / cand
        else:
            weights = (
                (1.0 / cand)
                * (1.0 - keep / cand) ** np.arange(active.size)
            )
    indices = selected[active]
    state.prototypes[indices] += (
        learning_rate * weights[:, None] * differences[active]
    )
    return {
        "candidate_count": int(selected.size),
        "total_ns": perf_counter_ns() - start,
    }


def _effective_count(coefficients: np.ndarray) -> np.ndarray:
    numerator = coefficients.sum(axis=1) ** 2
    denominator = (coefficients**2).sum(axis=1)
    return np.divide(
        numerator,
        denominator,
        out=np.zeros_like(numerator),
        where=denominator > 0,
    )
