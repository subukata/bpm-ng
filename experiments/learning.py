"""Datasets, online updates, and evaluation metrics."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns
import tracemalloc

import numpy as np
from sklearn.datasets import load_digits
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
from sklearn.model_selection import train_test_split

from experiments.estimators import (
    candidate_indices,
    candidate_probability,
    retention_probability,
)


@dataclass(frozen=True)
class Dataset:
    name: str
    stream: np.ndarray
    evaluation: np.ndarray
    labels: np.ndarray
    initial_pool: np.ndarray
    n_prototypes: int


def geometric_schedule(start: float, end: float, length: int) -> np.ndarray:
    return np.exp(np.linspace(np.log(start), np.log(end), length))


def load_experiment_dataset(
    name: str,
    seed: int,
    n_updates: int,
) -> Dataset:
    rng = np.random.default_rng(seed)
    if name == "synthetic":
        centers_rng = np.random.default_rng(1907)
        centers = centers_rng.normal(size=(8, 8))
        centers *= 4.0 / np.linalg.norm(centers, axis=1, keepdims=True)
        train_labels = rng.integers(0, centers.shape[0], size=n_updates)
        evaluation_labels = rng.integers(0, centers.shape[0], size=3000)
        pool_labels = rng.integers(0, centers.shape[0], size=2000)
        stream = centers[train_labels] + rng.normal(
            scale=0.6, size=(n_updates, centers.shape[1])
        )
        evaluation = centers[evaluation_labels] + rng.normal(
            scale=0.6, size=(evaluation_labels.size, centers.shape[1])
        )
        initial_pool = centers[pool_labels] + rng.normal(
            scale=0.6, size=(pool_labels.size, centers.shape[1])
        )
        return Dataset(
            name=name,
            stream=stream,
            evaluation=evaluation,
            labels=evaluation_labels,
            initial_pool=initial_pool,
            n_prototypes=32,
        )
    if name == "digits":
        data = load_digits()
        features = data.data.astype(float) / 16.0
        train, evaluation, _, labels = train_test_split(
            features,
            data.target,
            test_size=0.25,
            stratify=data.target,
            random_state=seed,
        )
        indices = np.arange(train.shape[0])
        stream_parts: list[np.ndarray] = []
        while sum(part.size for part in stream_parts) < n_updates:
            stream_parts.append(rng.permutation(indices))
        stream_indices = np.concatenate(stream_parts)[:n_updates]
        return Dataset(
            name=name,
            stream=train[stream_indices],
            evaluation=evaluation,
            labels=labels,
            initial_pool=train,
            n_prototypes=32,
        )
    raise ValueError(f"unknown dataset: {name}")


def initialize_prototypes(
    dataset: Dataset,
    rng: np.random.Generator,
) -> np.ndarray:
    indices = rng.choice(
        dataset.initial_pool.shape[0],
        size=dataset.n_prototypes,
        replace=False,
    )
    return dataset.initial_pool[indices].copy()


def evaluate(
    data: np.ndarray,
    labels: np.ndarray,
    prototypes: np.ndarray,
    neighborhood_scale: float,
) -> dict[str, float]:
    assignments: list[np.ndarray] = []
    minimum_distances: list[np.ndarray] = []
    objective_total = 0.0
    target_difference_values = 4_000_000
    batch_size = max(
        1,
        min(
            512,
            target_difference_values
            // (prototypes.shape[0] * prototypes.shape[1]),
        ),
    )
    for start in range(0, data.shape[0], batch_size):
        batch = data[start : start + batch_size]
        differences = batch[:, None, :] - prototypes[None, :, :]
        squared = np.einsum("ncd,ncd->nc", differences, differences)
        assignments.append(np.argmin(squared, axis=1))
        minimum_distances.append(np.min(squared, axis=1))
        order = np.argsort(squared, axis=1, kind="stable")
        ranks = np.empty_like(order)
        np.put_along_axis(
            ranks,
            order,
            np.arange(prototypes.shape[0])[None, :],
            axis=1,
        )
        objective_total += float(
            np.sum(np.exp(-ranks / neighborhood_scale) * squared)
        )
    predicted = np.concatenate(assignments)
    quantization = float(np.concatenate(minimum_distances).mean())
    return {
        "quantization_error": quantization,
        "prototype_utilization": float(
            np.unique(predicted).size / prototypes.shape[0]
        ),
        "ng_objective": 0.5 * objective_total / data.shape[0],
        "ari": float(adjusted_rand_score(labels, predicted)),
        "nmi": float(normalized_mutual_info_score(labels, predicted)),
    }


def train(
    method: str,
    dataset: Dataset,
    initial_prototypes: np.ndarray,
    learning_rates: np.ndarray,
    neighborhood_scale: float,
    checkpoints: np.ndarray,
    rng: np.random.Generator,
    *,
    tau: float | None = None,
    evaluation_neighborhood_scale: float | None = None,
    top_k: int | None = None,
    step_function=None,
) -> tuple[list[dict[str, float]], dict[str, float]]:
    """step_function (revision 1): the update, online_step (the default, as submitted) or online_step_lean."""
    step_function = online_step if step_function is None else step_function
    prototypes = initial_prototypes.copy()
    objective_scale = (
        neighborhood_scale
        if evaluation_neighborhood_scale is None
        else evaluation_neighborhood_scale
    )
    trajectory: list[dict[str, float]] = []
    phase_ns = {name: 0 for name in ("candidate", "distance", "ranking", "update")}
    total_distance_evaluations = 0
    total_updated_prototypes = 0
    kernel_ns = 0
    checkpoints_set = set(map(int, checkpoints))
    peak_memory = _measure_step_memory(
        method,
        prototypes,
        dataset.stream[0],
        float(learning_rates[0]),
        neighborhood_scale,
        tau,
        top_k,
        step_function,
    )

    for iteration in range(learning_rates.size + 1):
        if iteration in checkpoints_set:
            metrics = evaluate(
                dataset.evaluation,
                dataset.labels,
                prototypes,
                objective_scale,
            )
            trajectory.append(
                {
                    "iteration": iteration,
                    "kernel_seconds": kernel_ns / 1e9,
                    "distance_evaluations": total_distance_evaluations,
                    **metrics,
                }
            )
        if iteration == learning_rates.size:
            break
        started = perf_counter_ns()
        step = step_function(
            prototypes,
            dataset.stream[iteration],
            float(learning_rates[iteration]),
            neighborhood_scale,
            method,
            rng,
            tau=tau,
            top_k=top_k,
        )
        kernel_ns += perf_counter_ns() - started
        total_distance_evaluations += int(step["distance_evaluations"])
        total_updated_prototypes += int(step["updated_prototypes"])
        for phase in phase_ns:
            phase_ns[phase] += int(step[f"{phase}_ns"])

    summary = {
        "runtime_seconds": kernel_ns / 1e9,
        "peak_traced_memory_mb": peak_memory / 2**20,
        "mean_distance_evaluations": (
            total_distance_evaluations / learning_rates.size
        ),
        "mean_updated_prototypes": (
            total_updated_prototypes / learning_rates.size
        ),
        **{f"{name}_seconds": value / 1e9 for name, value in phase_ns.items()},
    }
    return trajectory, summary


def _measure_step_memory(
    method: str,
    prototypes: np.ndarray,
    sample: np.ndarray,
    learning_rate: float,
    neighborhood_scale: float,
    tau: float | None,
    top_k: int | None = None,
    step_function=None,
) -> int:
    step_function = online_step if step_function is None else step_function
    scratch = prototypes.copy()
    tracemalloc.start()
    step_function(
        scratch,
        sample,
        learning_rate,
        neighborhood_scale,
        method,
        np.random.default_rng(0),
        tau=tau,
        top_k=top_k,
    )
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def online_step(
    prototypes: np.ndarray,
    sample: np.ndarray,
    learning_rate: float,
    neighborhood_scale: float,
    method: str,
    rng: np.random.Generator,
    *,
    tau: float | None,
    top_k: int | None = None,
) -> dict[str, int]:
    """One online update.  Added in revision 1: "truncated_ng", the rank truncation of NG (Rovetta and Zunino
    1999; Choy and Siu 1998, Eq. (4)): all distances, the top_k nearest by partial selection, ranks 0..top_k-1
    with the NG weights exp(-k/lambda), not renormalized.  top_k >= C takes the path of "ng" (the same update)."""
    keep = retention_probability(neighborhood_scale)
    started = perf_counter_ns()
    if method == "truncated_ng" and (top_k is None or top_k < 1):
        raise ValueError("truncated_ng requires top_k >= 1")
    if method in {"okm", "ng", "truncated_ng"}:
        selected = np.arange(prototypes.shape[0])
    elif method in {"odkm", "ipw_odkm"}:
        selected = candidate_indices(
            rng, prototypes.shape[0], keep, "geometric"
        )
    elif method in {
        "bpm",
        "subsampled_ng",
        "scale_corrected_subsampled_ng",
    }:
        if tau is None:
            raise ValueError(f"{method} requires tau")
        selected = candidate_indices(
            rng,
            prototypes.shape[0],
            candidate_probability(neighborhood_scale, tau),
            "geometric",
        )
    else:
        raise ValueError(f"unknown method: {method}")
    after_candidates = perf_counter_ns()

    differences = sample - prototypes[selected]
    squared = np.einsum("ij,ij->i", differences, differences)
    after_distances = perf_counter_ns()
    if selected.size == 0:
        return _step_result(
            selected.size,
            0,
            started,
            after_candidates,
            after_distances,
            after_distances,
            after_distances,
        )

    if method == "truncated_ng" and top_k < selected.size:
        nearest = np.argpartition(squared, top_k - 1)[:top_k]
        order = nearest[np.lexsort((selected[nearest], squared[nearest]))]
    else:
        order = np.lexsort((selected, squared))
    if method in {"okm", "odkm", "ipw_odkm"}:
        active = order[:1]
        weight = 1.0 / keep if method == "ipw_odkm" else 1.0
        weights = np.array([weight])
    elif method in {
        "ng",
        "truncated_ng",
        "subsampled_ng",
        "scale_corrected_subsampled_ng",
    }:
        active = order
        weights = np.exp(-np.arange(order.size) / neighborhood_scale)
        if method == "scale_corrected_subsampled_ng":
            weights /= candidate_probability(
                neighborhood_scale, float(tau)
            )
    else:
        cand = candidate_probability(neighborhood_scale, float(tau))
        if tau == 0.0:
            active = order[:1]
            weights = np.array([1.0 / cand])
        else:
            active = order
            weights = (
                (1.0 / cand)
                * (1.0 - keep / cand) ** np.arange(order.size)
            )
    after_ranking = perf_counter_ns()

    indices = selected[active]
    prototypes[indices] += (
        learning_rate * weights[:, None] * differences[active]
    )
    after_update = perf_counter_ns()
    return _step_result(
        selected.size,
        int(np.count_nonzero(weights)),
        started,
        after_candidates,
        after_distances,
        after_ranking,
        after_update,
    )


SINGLE_WINNER_METHODS = {"okm", "odkm", "ipw_odkm"}
FULL_CANDIDATE_METHODS = {"okm", "ng", "truncated_ng"}
NG_WEIGHT_METHODS = {"ng", "truncated_ng", "subsampled_ng", "scale_corrected_subsampled_ng", "subsampled_ng_topk",
                     "scale_corrected_subsampled_ng_topk"}
TOP_K_METHODS = ("truncated_ng", "bpm_topk", "subsampled_ng_topk", "scale_corrected_subsampled_ng_topk")
SCALED_METHODS = ("scale_corrected_subsampled_ng", "scale_corrected_subsampled_ng_topk")


def online_step_lean(
    prototypes: np.ndarray,
    sample: np.ndarray,
    learning_rate: float,
    neighborhood_scale: float,
    method: str,
    rng: np.random.Generator,
    *,
    tau: float | None,
    top_k: int | None = None,
) -> dict[str, int]:
    """The update of online_step without the copies it does not need (revision 1, experiments/PLAN.md).

    Every method keeps its candidates, ranks (the same stable order: distance, then index), weights and
    per-row arithmetic (learning_rate * weight) * difference, so the prototypes are bitwise those of online_step
    (checked by rev1/checks/lean_equivalence.py).  What changes is only the data movement:
      - when every prototype is a candidate (okm, ng, truncated_ng), the differences are taken from the prototype
        matrix itself instead of a gathered copy;
      - a single winner (okm, odkm, ipw_odkm, bpm at tau=0) is found by argmin (the first minimum: the first
        element of the stable order) instead of a full sort;
      - the rank weights are placed in candidate order through the inverse permutation, so the update adds them to
        the differences in candidate order: exact NG updates all rows by broadcasting (no index arrays), the
        candidate methods scatter into prototypes[selected] (no second gathered copy of the differences);
      - truncated_ng gathers and scatters its top_k rows only.
    Three methods exist here only: bpm_topk, subsampled_ng_topk and scale_corrected_subsampled_ng_topk (the last two
    added 2026-12-12), BPM-NG, Sub-NG and Scaled Sub-NG whose ranking of the candidates stops at the top_k nearest
    (partial selection, then the stable order); the ranks top_k, top_k+1, ... are not updated.  With top_k at the
    precision cut (the first weight left out is below 2**-53 of the first weight) they are BPM-NG, Sub-NG and Scaled
    Sub-NG up to rounding; top_k >= the number of candidates is the method itself.
    """
    keep = retention_probability(neighborhood_scale)
    started = perf_counter_ns()
    if method in TOP_K_METHODS and (top_k is None or top_k < 1):
        raise ValueError(f"{method} requires top_k >= 1")
    full = method in FULL_CANDIDATE_METHODS
    if full:
        selected = None
    elif method in {"odkm", "ipw_odkm"}:
        selected = candidate_indices(rng, prototypes.shape[0], keep, "geometric")
    elif method in {"bpm", "bpm_topk", "subsampled_ng", "scale_corrected_subsampled_ng", "subsampled_ng_topk",
                    "scale_corrected_subsampled_ng_topk"}:
        if tau is None:
            raise ValueError(f"{method} requires tau")
        selected = candidate_indices(
            rng, prototypes.shape[0], candidate_probability(neighborhood_scale, tau), "geometric"
        )
    else:
        raise ValueError(f"unknown method: {method}")
    after_candidates = perf_counter_ns()

    differences = sample - prototypes if full else sample - prototypes[selected]
    squared = np.einsum("ij,ij->i", differences, differences)
    after_distances = perf_counter_ns()
    count = squared.size
    if count == 0:
        return _step_result(0, 0, started, after_candidates, after_distances, after_distances, after_distances)

    single = method in SINGLE_WINNER_METHODS or (method in ("bpm", "bpm_topk") and tau == 0.0)
    if single:
        winner = int(np.argmin(squared))
        if method == "ipw_odkm":
            weight = 1.0 / keep
        elif method in ("bpm", "bpm_topk"):
            weight = 1.0 / candidate_probability(neighborhood_scale, float(tau))
        else:
            weight = 1.0
        after_ranking = perf_counter_ns()
        row = winner if full else int(selected[winner])
        prototypes[row] += (learning_rate * weight) * differences[winner]
        after_update = perf_counter_ns()
        return _step_result(count, 1, started, after_candidates, after_distances, after_ranking, after_update)

    cut = method in TOP_K_METHODS and top_k < count
    if cut:
        nearest = np.argpartition(squared, top_k - 1)[:top_k]
        order = nearest[np.lexsort((nearest, squared[nearest]))]
    else:
        order = np.lexsort((np.arange(count), squared))
    if method in NG_WEIGHT_METHODS:
        weights = np.exp(-np.arange(order.size) / neighborhood_scale)
        if method in SCALED_METHODS:
            weights /= candidate_probability(neighborhood_scale, float(tau))
    else:
        cand = candidate_probability(neighborhood_scale, float(tau))
        weights = (1.0 / cand) * (1.0 - keep / cand) ** np.arange(order.size)
    after_ranking = perf_counter_ns()

    if cut:
        prototypes[order if full else selected[order]] += learning_rate * weights[:, None] * differences[order]
    else:
        rank_weights = np.empty(count)
        rank_weights[order] = weights
        if full:
            prototypes += (learning_rate * rank_weights)[:, None] * differences
        else:
            prototypes[selected] += (learning_rate * rank_weights)[:, None] * differences
    after_update = perf_counter_ns()
    return _step_result(
        count, int(np.count_nonzero(weights)), started, after_candidates, after_distances, after_ranking,
        after_update,
    )


def _step_result(
    evaluated: int,
    updated: int,
    started: int,
    after_candidates: int,
    after_distances: int,
    after_ranking: int,
    after_update: int,
) -> dict[str, int]:
    return {
        "distance_evaluations": evaluated,
        "updated_prototypes": updated,
        "candidate_ns": after_candidates - started,
        "distance_ns": after_distances - after_candidates,
        "ranking_ns": after_ranking - after_distances,
        "update_ns": after_update - after_ranking,
    }
