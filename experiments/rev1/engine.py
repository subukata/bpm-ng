"""Learning runs of the revision experiments without timing (experiments/PLAN.md, section 5).

A trial is one learning run of one method on one problem (data, seed, initial prototypes and input order), evaluated
at checkpoints on a fixed evaluation set.  A unit is a list of trials on the same problem; units are what the runner
(rev1/runner.py) distributes over the worker processes.

Two engines:
  numpy  the update of the submitted code without its waste (learning.online_step_lean: bitwise the submitted update,
         rev1/checks/lean_equivalence.py) and the arithmetic of the submitted evaluation (learning.evaluate).  With
         the submitted problems and candidate streams (families "online" and "large") the submitted runs are
         reproduced bitwise, so seeds 0-7 of the extended experiments are the submitted results (E6).
  numba  the compiled updates (rev1/methods_numba.py) with candidates from Numba's generator.  Exact NG and BPM-NG
         run with the precision cut (the ranks whose weight is below 2**-53 of the first weight are not updated:
         the same learning up to rounding, experiments/PLAN.md, section 3.1); Sub-NG and Scaled Sub-NG without it
         (their cut versions, subsampled_ng_topk and scale_corrected_subsampled_ng_topk, are given explicitly:
         checks/subcut_e3.py).  Evaluation by matrix products (the
         submitted evaluation up to rounding).  Used where the NumPy update is slow: C=2048 with real data, long runs,
         the lambda x tau grid.

Seeds: every problem has a data seed (MASTER_SEED + family offset + seed); the candidate stream of a trial derives
from it and from the method (methods with the same candidate probability share the stream, so BPM-NG, Sub-NG and
Scaled Sub-NG at the same tau are paired).  Evaluation seeds are 0, 1, ...; tuning uses the validation seeds 5000,
5001 (other data, splits and streams).
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numba import njit

from experiments import learning
from experiments.config import MASTER_SEED, ONLINE_UPDATES
from experiments.estimators import candidate_probability, retention_probability
from experiments.rev1 import methods_numba as nb

LAMBDA = 8.0
SUBMITTED_SCHEDULE = {"kind": "geometric", "eta0": 0.08, "eta_end": 0.01}
EVALUATION_LIMIT = 2048  # evaluation points of the real data (experiments/PLAN.md, section 2.3)
# data seed = MASTER_SEED + offset + STRIDE * (index of the data set or condition) + seed, seeds below 5000 for
# evaluation and 5000, 5001, ... for validation (no two problems share a data seed; online and large as submitted)
OFFSETS = {"grid": 1_000_000, "e8": 2_000_000, "uci": 3_000_000, "long": 4_000_000, "real": 5_000_000}
STRIDE = 10_000

# ----------------------------------------------------------------------------------------------- methods and labels


def method_label(method: str, tau: float | None = None, top_k: int | None = None, lam: float = LAMBDA) -> str:
    base = {
        "ng": "Exact NG",
        "okm": "OKM",
        "odkm": "ODKM",
        "ipw_odkm": "IPW-ODKM",
        "bpm": f"BPM-NG tau={tau:g}" if tau is not None else "",
        "subsampled_ng": f"Sub-NG tau={tau:g}" if tau is not None else "",
        "scale_corrected_subsampled_ng": f"Scaled Sub-NG tau={tau:g}" if tau is not None else "",
        "subsampled_ng_topk": f"Sub-NG tau={tau:g} [cut]" if tau is not None else "",
        "scale_corrected_subsampled_ng_topk": f"Scaled Sub-NG tau={tau:g} [cut]" if tau is not None else "",
        "truncated_ng": f"Truncated NG K={top_k}",
    }[method]
    return base if lam == LAMBDA else f"{base} lambda={lam:.6g}"


def trial(method: str, *, tau: float | None = None, top_k: int | None = None, lam: float = LAMBDA,
          schedule: dict | None = None, label: str | None = None, init: str = "pool", **extra: Any) -> dict:
    """The specification of one trial (JSON-serializable)."""
    return {"label": label or method_label(method, tau, top_k, lam), "method": method, "tau": tau, "top_k": top_k,
            "lam": lam, "schedule": dict(schedule or SUBMITTED_SCHEDULE), "init": init, **extra}


def stream_id(method: str, tau: float | None) -> int:
    """Candidate stream of a method: methods with the same candidate probability share one (paired comparisons; Sub-NG
    and Scaled Sub-NG with the precision cut share the stream of the uncut ones)."""
    if method in ("bpm", "subsampled_ng", "scale_corrected_subsampled_ng", *nb.SUB_CUT_METHODS):
        return 100 + int(round(1000 * float(tau)))
    return {"ng": 0, "okm": 0, "truncated_ng": 0, "ipw_odkm": 1, "odkm": 2}[method]


def schedule_rates(schedule: dict, length: int) -> np.ndarray:
    kind = schedule["kind"]
    if kind == "geometric":
        return learning.geometric_schedule(float(schedule["eta0"]), float(schedule["eta_end"]), length)
    if kind == "inverse":
        return float(schedule["eta0"]) / (1.0 + np.arange(length) / float(schedule["t0"]))
    if kind == "constant":
        return np.full(length, float(schedule["eta"]))
    raise ValueError(f"unknown schedule {kind}")


# ---------------------------------------------------------------------------------------------------------- problems


@dataclass
class Problem:
    key: str
    family: str
    name: str
    seed: int
    data_seed: int
    data: np.ndarray  # input t is data[order[t]]
    order: np.ndarray
    evaluation: np.ndarray
    initials: dict[str, np.ndarray]
    exact_evaluation: bool
    n_prototypes: int
    info: dict = field(default_factory=dict)

    @property
    def n_updates(self) -> int:
        return int(self.order.size)


def problem_key(spec: dict) -> str:
    return "/".join(f"{k}={spec[k]}" for k in sorted(spec))


def _mixture(centers: np.ndarray, sizes: tuple[int, ...], sigma: float, rng: np.random.Generator,
             weights: np.ndarray | None = None, noise: float = 0.0, box: tuple | None = None) -> list[np.ndarray]:
    """Samples of an equal- or given-weight Gaussian mixture (labels drawn first, as the submitted generators);
    a fraction `noise` of each sample is replaced by points uniform in the box."""
    out = []
    components, dimension = centers.shape
    for size in sizes:
        labels = (rng.integers(0, components, size=size) if weights is None
                  else rng.choice(components, size=size, p=weights))
        values = centers[labels] + rng.normal(scale=sigma, size=(size, dimension))
        if noise > 0:
            mask = rng.random(size) < noise
            values[mask] = rng.uniform(box[0], box[1], size=(int(mask.sum()), dimension))
        out.append(values)
    return out


def _pool_initial(pool: np.ndarray, n_prototypes: int, seed: int) -> np.ndarray:
    index = np.random.default_rng(seed).choice(pool.shape[0], size=n_prototypes, replace=False)
    return pool[index].copy()


def make_problem(spec: dict) -> Problem:
    """Problems (experiments/PLAN.md, section 2):
      online  the submitted C=32 problems (name synthetic or digits), seed mapping and initialization as submitted;
      large   the submitted C=2048, d=32 synthetic problem (as submitted);
      grid    the E4 grid: the large generator with dimension d and C prototypes (data shared by both C);
      long    the large generator with spec["updates"] inputs (E10), initial prototypes pool / kmeans++ / box;
      e8      the C=32 synthetic generator with one factor changed (norm, alpha, noise, d);
      uci     a uci data set at C=32 (12,000 updates by concatenated permutations, as the submitted digits);
      real    a large data set at C=2048 (one pass over the training part).
    """
    family, seed = spec["family"], int(spec["seed"])
    if family == "online":
        name = spec["name"]
        data_seed = MASTER_SEED + 10000 * ("synthetic", "digits").index(name) + seed
        dataset = learning.load_experiment_dataset(name, data_seed, ONLINE_UPDATES)
        initial = learning.initialize_prototypes(dataset, np.random.default_rng(data_seed + 1000))
        return Problem(problem_key(spec), family, name, seed, data_seed, dataset.stream,
                       np.arange(dataset.stream.shape[0]), dataset.evaluation, {"pool": initial}, True, 32)
    if family == "large":
        from experiments.large_scale_learning.run import make_dataset

        data_seed = MASTER_SEED + 30000 + seed
        dataset = make_dataset(data_seed)
        initial = _pool_initial(dataset.initial_pool, 2048, data_seed + 1000)
        return Problem(problem_key(spec), family, "synthetic-large", seed, data_seed, dataset.stream,
                       np.arange(dataset.stream.shape[0]), dataset.evaluation, {"pool": initial}, True, 2048)
    if family in ("grid", "long"):
        dimension = int(spec.get("d", 32))
        n_prototypes = int(spec.get("C", 2048))
        updates = int(spec.get("updates", 12000))
        offset = OFFSETS[family] + (STRIDE * (8, 32, 128).index(dimension) if family == "grid" else 0)
        data_seed = MASTER_SEED + offset + seed
        centers = np.random.default_rng(1911).normal(size=(32, dimension))
        centers *= 8.0 / np.linalg.norm(centers, axis=1, keepdims=True)
        stream, evaluation, pool = _mixture(centers, (updates, 256, 4096), 0.6, np.random.default_rng(data_seed))
        initials = {"pool": _pool_initial(pool, n_prototypes, data_seed + 1000)}
        if family == "long":
            from sklearn.cluster import kmeans_plusplus

            initials["kmeans++"] = kmeans_plusplus(pool, n_prototypes, random_state=data_seed + 1001)[0].copy()
            initials["box"] = np.random.default_rng(data_seed + 1002).uniform(
                pool.min(axis=0), pool.max(axis=0), size=(n_prototypes, dimension))
        return Problem(problem_key(spec), family, f"{family}-C{n_prototypes}-d{dimension}", seed, data_seed, stream,
                       np.arange(updates), evaluation, initials, False, n_prototypes)
    if family == "e8":
        norm, alpha, noise, dimension = (float(spec["norm"]), float(spec["alpha"]), float(spec["noise"]),
                                         int(spec["d"]))
        condition = int(spec["condition"])
        data_seed = MASTER_SEED + OFFSETS["e8"] + STRIDE * condition + seed
        centers = np.random.default_rng(1907).normal(size=(8, dimension))
        centers *= norm / np.linalg.norm(centers, axis=1, keepdims=True)
        weights = None
        if alpha > 0:
            weights = np.arange(1, 9, dtype=float) ** -alpha
            weights /= weights.sum()
        box = (centers.min(axis=0) - 3 * 0.6, centers.max(axis=0) + 3 * 0.6)
        stream, evaluation, pool = _mixture(centers, (ONLINE_UPDATES, 3000, 2000), 0.6,
                                            np.random.default_rng(data_seed), weights, noise, box)
        return Problem(problem_key(spec), family, f"e8-{condition}", seed, data_seed, stream, np.arange(ONLINE_UPDATES),
                       evaluation, {"pool": _pool_initial(pool, 32, data_seed + 1000)}, True, 32)
    if family == "uci":
        from experiments.rev1 import real_data

        name = spec["name"]
        data_seed = MASTER_SEED + OFFSETS["uci"] + STRIDE * real_data.UCI.index(name) + seed
        split = real_data.split(name, seed)
        rng = np.random.default_rng(data_seed)
        parts, count = [], 0
        while count < ONLINE_UPDATES:
            parts.append(rng.permutation(split.train.shape[0]))
            count += parts[-1].size
        order = np.concatenate(parts)[:ONLINE_UPDATES]
        return Problem(problem_key(spec), family, name, seed, data_seed, split.train, order, split.evaluation,
                       {"pool": _pool_initial(split.train, 32, data_seed + 1000)}, True, 32,
                       {"preprocessing": split.preprocessing})
    if family == "real":
        from experiments.rev1 import real_data

        name = spec["name"]
        data_seed = MASTER_SEED + OFFSETS["real"] + STRIDE * real_data.LARGE.index(name) + seed
        if real_data.BATTERY[name] == "mnist":
            # The images need no statistics of the split (/255), so every worker maps one float64 copy of the whole
            # matrix (shared_matrix) and indexes it: the same inputs as real_split's training matrix, without a copy.
            data = shared_matrix(name)
            train_index, evaluation_index = _split_indices(name, seed)
            order = train_index[np.random.default_rng(data_seed).permutation(train_index.size)]
            initial_rows = train_index[np.random.default_rng(data_seed + 1000).choice(
                train_index.size, size=2048, replace=False)]
            initial = np.array(data[initial_rows])
            keep = np.sort(np.random.default_rng(data_seed + 2000).choice(
                evaluation_index.size, size=min(EVALUATION_LIMIT, evaluation_index.size), replace=False))
            evaluation = np.array(data[evaluation_index[keep]])
            preprocessing = "divided by 255"
        else:
            train, evaluation_all, preprocessing = real_split(name, seed)
            data = train
            order = np.random.default_rng(data_seed).permutation(train.shape[0])
            initial = _pool_initial(train, 2048, data_seed + 1000)
            keep = np.sort(np.random.default_rng(data_seed + 2000).choice(
                evaluation_all.shape[0], size=min(EVALUATION_LIMIT, evaluation_all.shape[0]), replace=False))
            evaluation = np.ascontiguousarray(evaluation_all[keep])
        return Problem(problem_key(spec), family, name, seed, data_seed, data, order, evaluation, {"pool": initial},
                       False, 2048, {"preprocessing": preprocessing})
    raise ValueError(f"unknown family {family}")


def _split_indices(name: str, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """The training and evaluation indices of real_data.split (75/25, stratified, random_state = seed)."""
    from sklearn.model_selection import train_test_split

    from experiments.rev1 import real_data

    labels = np.load(real_data.CACHE / f"{name}.labels.npy")
    return tuple(train_test_split(np.arange(labels.size), test_size=0.25, stratify=labels, random_state=seed))


def shared_matrix(name: str) -> np.ndarray:
    """The whole image matrix divided by 255 (float64), memory-mapped read-only from data_cache/<name>.f64.npy
    (written once by prepare_shared; the operating system shares its pages between the workers)."""
    from experiments.rev1 import real_data

    return np.load(real_data.CACHE / f"{name}.f64.npy", mmap_mode="r")


def prepare_shared() -> None:
    """Write data_cache/<name>.f64.npy for the image data sets (in the parent, before the workers start)."""
    import os

    from experiments.rev1 import real_data

    for name in real_data.BATTERY:  # build missing caches here: workers building the same cache at once would race
        if not (real_data.CACHE / f"{name}.json").exists():
            real_data.load(name)
    for name, battery in real_data.BATTERY.items():
        target = real_data.CACHE / f"{name}.f64.npy"
        if battery != "mnist" or target.exists():
            continue
        real_data.load(name)  # validates (or builds) the uint8 cache against the source file
        matrix = np.load(real_data.CACHE / f"{name}.data.npy").astype(np.float64) / 255.0
        temporary = target.with_suffix(".tmp.npy")
        np.save(temporary, matrix)
        os.replace(temporary, target)


def real_split(name: str, seed: int) -> tuple[np.ndarray, np.ndarray, str]:
    """real_data.split with a smaller peak memory: the cached matrix is indexed before the conversion to float64.
    The training and evaluation matrices equal those of real_data.split (the same elementwise operations)."""
    from sklearn.model_selection import train_test_split

    from experiments.rev1 import real_data

    real_data.load(name) if not (real_data.CACHE / f"{name}.json").exists() else None
    data = np.load(real_data.CACHE / f"{name}.data.npy")
    labels = np.load(real_data.CACHE / f"{name}.labels.npy")
    train_index, evaluation_index = train_test_split(
        np.arange(data.shape[0]), test_size=0.25, stratify=labels, random_state=seed)
    if real_data.BATTERY[name] == "mnist":
        train = data[train_index].astype(np.float64) / 255.0
        evaluation = data[evaluation_index].astype(np.float64) / 255.0
        return np.ascontiguousarray(train), np.ascontiguousarray(evaluation), "divided by 255"
    data = np.asarray(data, dtype=np.float64)
    train, evaluation = data[train_index], data[evaluation_index]
    mean, std = train.mean(axis=0), train.std(axis=0)
    keep = std > 0
    train = (train[:, keep] - mean[keep]) / std[keep]
    evaluation = (evaluation[:, keep] - mean[keep]) / std[keep]
    rule = f"standardized with the training part ({int(keep.sum())} of {keep.size} features kept)"
    return np.ascontiguousarray(train), np.ascontiguousarray(evaluation), rule


_CACHE: dict[str, Problem] = {}


def cached_problem(spec: dict) -> Problem:
    """Problems of the last two specifications (units are ordered so that consecutive ones share problems)."""
    key = problem_key(spec)
    if key not in _CACHE:
        while len(_CACHE) >= 2:
            _CACHE.pop(next(iter(_CACHE)))
        _CACHE[key] = make_problem(spec)
    return _CACHE[key]


def candidate_seed(problem: Problem, spec: dict, engine: str) -> int:
    """Seed of the candidate stream: the submitted mapping for the submitted problems with the NumPy engine (the
    submitted runs reproduced), else data seed + 2000 + stream_id. A tau outside the submitted online taus gets
    stream_id (100 + 1000 tau), which cannot meet the submitted streams 0-18 and 99."""
    method, tau = spec["method"], spec["tau"]
    if engine != "numpy":
        return problem.data_seed + 2000 + stream_id(method, tau)
    if problem.family == "online":
        from experiments.online_learning.run import CANDIDATE_STREAM_BY_TAU, METHODS

        if method in ("bpm", "subsampled_ng", "scale_corrected_subsampled_ng"):
            stream = CANDIDATE_STREAM_BY_TAU.get(float(tau), stream_id(method, tau))
        elif method == "truncated_ng":
            stream = 99  # no random numbers are used
        else:
            stream = [m for _, m, _ in METHODS].index(method)
        return problem.data_seed + 2000 + stream
    if problem.family == "large":
        return problem.data_seed + 2000 + (0 if method == "ng" else 1)
    return problem.data_seed + 2000 + stream_id(method, tau)


# -------------------------------------------------------------------------------------------------------- evaluation


def evaluate_exact(data: np.ndarray, prototypes: np.ndarray, lams: tuple[float, ...]) -> dict[str, float]:
    """learning.evaluate's arithmetic (batches, einsum, stable ranks) for several lambda; no ARI or NMI."""
    n_prototypes = prototypes.shape[0]
    minimum: list[np.ndarray] = []
    totals = [0.0] * len(lams)
    batch_size = max(1, min(512, 4_000_000 // (prototypes.shape[0] * prototypes.shape[1])))
    for start in range(0, data.shape[0], batch_size):
        batch = data[start: start + batch_size]
        differences = batch[:, None, :] - prototypes[None, :, :]
        squared = np.einsum("ncd,ncd->nc", differences, differences)
        minimum.append(np.min(squared, axis=1))
        order = np.argsort(squared, axis=1, kind="stable")
        ranks = np.empty_like(order)
        np.put_along_axis(ranks, order, np.arange(n_prototypes)[None, :], axis=1)
        for i, lam in enumerate(lams):
            totals[i] += float(np.sum(np.exp(-ranks / lam) * squared))
    out = {"qe": float(np.concatenate(minimum).mean())}
    for i, lam in enumerate(lams):
        out[f"J{lam:g}"] = 0.5 * totals[i] / data.shape[0]
    return out


def evaluate_fast(data: np.ndarray, prototypes: np.ndarray, lams: tuple[float, ...],
                  data_sq: np.ndarray | None = None) -> dict[str, float]:
    """Squared distances by ||x||^2 - 2 x.p + ||p||^2 (clipped at 0); the NG objective from the nearest
    ceil(53 log(2) lambda) sorted distances (the omitted weights are below 2**-53 of the first)."""
    n_prototypes = prototypes.shape[0]
    if data_sq is None:
        data_sq = np.einsum("ij,ij->i", data, data)
    squared = data_sq[:, None] - 2.0 * (data @ prototypes.T)
    squared += np.einsum("ij,ij->i", prototypes, prototypes)[None, :]
    np.maximum(squared, 0.0, out=squared)
    out = {"qe": float(squared.min(axis=1).mean())}
    keep = min(n_prototypes, max(nb.ng_cut(lam) for lam in lams))
    if keep < n_prototypes:
        nearest = np.partition(squared, keep - 1, axis=1)[:, :keep]
    else:
        nearest = squared
    nearest = np.sort(nearest, axis=1)
    for lam in lams:
        k = min(n_prototypes, nb.ng_cut(lam))
        weights = np.exp(-np.arange(k) / lam)
        out[f"J{lam:g}"] = 0.5 * float((nearest[:, :k] @ weights).sum()) / data.shape[0]
    return out


def matched_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Eq. (48) of the submitted paper: root mean squared distance under the optimal (Hungarian) matching."""
    from scipy.optimize import linear_sum_assignment

    cost = np.einsum("ij,ij->i", a, a)[:, None] - 2.0 * (a @ b.T) + np.einsum("ij,ij->i", b, b)[None, :]
    np.maximum(cost, 0.0, out=cost)
    rows, cols = linear_sum_assignment(cost)
    return float(np.sqrt(cost[rows, cols].mean()))


# ----------------------------------------------------------------------------------------------------------- engines


@njit(cache=True)
def learn_indexed(P, data, order, rates, start, stop, code, p, first, ratio, k, cand, dist, top_d, top_i):
    """Updates start..stop-1 with input t = data[order[t]] (methods_numba.update_draw).  Returns the distance
    evaluations summed."""
    evaluations = 0
    for t in range(start, stop):
        e, _, c = nb.update_draw(P, data[order[t]], rates[t], code, p, first, ratio, k, cand, dist, top_d, top_i)
        evaluations += e
    return evaluations


def numba_parameters(spec: dict, n_prototypes: int, cut: bool = True) -> tuple[dict, str]:
    """methods_numba parameters of a trial; exact NG and BPM-NG (0 < tau) with the precision cut when cut."""
    method, tau, top_k, lam = spec["method"], spec["tau"], spec["top_k"], float(spec["lam"])
    if cut and method == "ng":
        k = nb.ng_cut(lam)
        if k < n_prototypes:
            return nb.parameters("truncated_ng", lam, None, k), f"precision cut K={k}"
        return nb.parameters("ng", lam, None, None), "full"
    if cut and method == "bpm" and float(tau) > 0.0:
        k = nb.bpm_cut(lam, float(tau))
        return nb.parameters("bpm_topk", lam, float(tau), k), f"precision cut K'={k}"
    if method in nb.SUB_CUT_METHODS:  # given explicitly (checks/subcut_e3.py)
        return nb.parameters(method, lam, tau, top_k), f"cut at K={top_k}"
    return nb.parameters(method, lam, tau, top_k), "full"


def run_trial(problem: Problem, spec: dict, engine: str, checkpoints: list[int], lams: tuple[float, ...],
              snapshots_at: tuple[int, ...] = ()) -> tuple[dict, dict[int, np.ndarray]]:
    """One learning run.  Returns the record and the prototypes at snapshots_at (for matched distances)."""
    started = time.perf_counter()
    length = problem.n_updates if spec.get("updates") is None else int(spec["updates"])
    rates = schedule_rates(spec["schedule"], length)
    prototypes = problem.initials[spec.get("init", "pool")].copy()
    points = sorted({0, length, *[c for c in checkpoints if 0 < c < length]})
    data_sq = None if problem.exact_evaluation else np.einsum("ij,ij->i", problem.evaluation, problem.evaluation)
    trajectory: list[dict] = []
    snapshots: dict[int, np.ndarray] = {}
    evaluations = 0
    diverged_at = None
    implementation = "numpy lean"
    method, lam = spec["method"], float(spec["lam"])
    seed = candidate_seed(problem, spec, engine)
    if engine == "numpy":
        rng = np.random.default_rng(seed)
    else:
        q, implementation = numba_parameters(spec, problem.n_prototypes)
        implementation = f"numba ({implementation})"
        nb.seed_numba(seed % 2**32)
        cand, dist, top_d, top_i = nb.buffers(problem.n_prototypes, max(int(q["k"]), 1))
    previous = 0
    with np.errstate(all="ignore"):
        for point in points:
            if point > previous:
                if engine == "numpy":
                    for t in range(previous, point):
                        step = learning.online_step_lean(prototypes, problem.data[problem.order[t]], float(rates[t]),
                                                         lam, method, rng, tau=spec["tau"], top_k=spec["top_k"])
                        evaluations += int(step["distance_evaluations"])
                else:
                    evaluations += int(learn_indexed(prototypes, problem.data, problem.order, rates, previous, point,
                                                     q["code"], q["p"], q["first"], q["ratio"], q["k"], cand, dist,
                                                     top_d, top_i))
                previous = point
            if not np.isfinite(prototypes).all():
                diverged_at = point
                trajectory.append({"t": point, "finite": False})
                break
            metrics = (evaluate_exact(problem.evaluation, prototypes, lams) if problem.exact_evaluation
                       else evaluate_fast(problem.evaluation, prototypes, lams, data_sq))
            metrics["max_norm"] = float(np.sqrt(np.einsum("ij,ij->i", prototypes, prototypes).max()))
            trajectory.append({"t": point, **metrics})
            if point in snapshots_at:
                snapshots[point] = prototypes.copy()
    first, last = trajectory[0], trajectory[-1]
    record = {
        "label": spec["label"], "method": method, "tau": spec["tau"], "top_k": spec["top_k"], "lam": lam,
        "schedule": spec["schedule"], "init": spec.get("init", "pool"), "engine": engine,
        "implementation": implementation, "updates": length, "candidate_seed": seed,
        "diverged": diverged_at is not None, "diverged_at": diverged_at,
        "initial": {k: v for k, v in first.items() if k != "t"},
        "final": {k: v for k, v in last.items() if k != "t"} if diverged_at is None else None,
        "trajectory": trajectory,
        "mean_distance_evaluations": evaluations / max(previous, 1),
        "seconds": time.perf_counter() - started,
    }
    return record, snapshots


def trials_unit(unit: dict) -> list[dict]:
    """Runs unit["trials"] on unit["problem"].  With unit["reference"] (a label), the matched distance (Eq. (48)) to
    that trial's prototypes is recorded at unit["match_at"] (the reference trial must come first)."""
    problem = cached_problem(unit["problem"])
    lams = tuple(float(x) for x in unit.get("lams", (LAMBDA,)))
    checkpoints = list(unit.get("checkpoints", ()))
    every = unit.get("every")
    match_at = tuple(int(x) for x in unit.get("match_at", ()))
    reference = unit.get("reference")
    reference_snapshots: dict[int, np.ndarray] = {}
    records = []
    for spec in unit["trials"]:
        length = problem.n_updates if spec.get("updates") is None else int(spec["updates"])
        points = (list(checkpoints) + (list(range(0, length + 1, int(every))) if every else [])
                  + list(match_at))  # the matched distances need the prototypes at match_at
        record, snapshots = run_trial(problem, spec, unit["engine"], points, lams, match_at)
        if reference is not None:
            if spec["label"] == reference:
                reference_snapshots = snapshots
            record["matched_distance"] = {
                str(t): (matched_distance(snapshots[t], reference_snapshots[t])
                         if t in snapshots and t in reference_snapshots else None) for t in match_at}
        record.update({"problem": unit["problem"], "problem_name": problem.name, "seed": problem.seed,
                       "data_seed": problem.data_seed, "n_prototypes": problem.n_prototypes,
                       "dimension": int(problem.data.shape[1]), **problem.info})
        records.append(record)
    return records


def warm_up() -> None:
    """Write the shared image matrices and compile the kernels once (in the parent, before the workers start:
    Numba's cache then serves them), for writable and read-only (memory-mapped) data."""
    prepare_shared()
    nb.compile_all()
    rng = np.random.default_rng(0)
    P = rng.normal(size=(16, 8))
    writable = rng.normal(size=(6, 8))
    readonly = writable.copy()
    readonly.setflags(write=False)
    order = np.arange(6)
    rates = np.full(6, 0.01)
    for data in (writable, readonly):
        for method, tau, k in (("ng", None, None), ("bpm", 0.25, None), ("ipw_odkm", None, None)):
            spec = trial(method, tau=tau, top_k=k)
            q, _ = numba_parameters(spec, 16)
            cand, dist, top_d, top_i = nb.buffers(16, max(int(q["k"]), 1))
            learn_indexed(P, data, order, rates, 0, 6, q["code"], q["p"], q["first"], q["ratio"], q["k"], cand,
                          dist, top_d, top_i)


def check_probabilities() -> dict[str, float]:
    """The candidate probabilities at lambda = 8 (recorded in the configuration)."""
    return {"p_keep": retention_probability(LAMBDA),
            **{f"p_cand(tau={t:g})": candidate_probability(LAMBDA, t) for t in (0.05, 0.1, 0.25, 0.5)}}


def effective_scale(tau: float, lam: float = LAMBDA) -> float:
    """lambda_eff of Sub-NG and Scaled Sub-NG (the submitted Eq. (41)): -1/log(1 - q + q exp(-1/lambda))."""
    q = candidate_probability(lam, tau)
    return float(-1.0 / math.log(1.0 - q + q * math.exp(-1.0 / lam)))
