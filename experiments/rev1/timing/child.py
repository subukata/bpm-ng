"""One timing process of the revision (experiments/PLAN.md, section 6; revision01/PLAN.md, section 2), run by run.py.

The process opts out of power throttling, is pinned to one logical processor (a performance core), uses one thread
in BLAS, OpenMP, MKL, NumExpr and Numba, and flushes subnormal numbers to zero in every part (--mode flush; the mode
is probed at the start and at the end).  Its speed is measured at its start and at its end with a fixed piece of
work (lean exact-NG updates at C=2048, d=32, lambda=8 on a fixed state).

Stages (one process measures one stage once):
  n1a  one update from fixed synthetic states (the states of the submitted Figure 5: x and prototypes N(0, I),
       prototypes in a random index order), conditions C, d, lambda and the grid of E4; every configuration has its
       own copy of the state and its own candidate draws (the same in every process); 5 warm-up updates, then
       repetitions in which all configurations run once each in a random order (the order differs per process)
  n1b  one update on real data (C=2048, lambda=8, seed-0 split): prototypes sampled from the training part, a new
       training input at every repetition (the same sequence for every configuration)
  n1c  learning on the large synthetic data of the submitted Table 2 (C=2048, d=32, 12,000 updates, seeds and
       candidate streams as submitted): per seed the configurations in a random order; each run is preceded by 256
       warm-up updates on a scratch copy, garbage collection is off while it runs; time = sum of the update times
       (checkpoint evaluation excluded), as submitted
  n2a  the conditions of n1a with the compiled updates (rev1/methods_numba.py) of every method, plus PDE +
       truncation (Choy and Siu 1998, Algorithm 1).  A sample restores the configuration's state and runs `batch`
       updates in one compiled call, with fresh inputs N(0, I) (the distribution of the fixed x of n1a; the same
       inputs for every configuration and process); time per update = sample time / batch, batch = 2**20 / (C d)
       clipped to 32..256.  Why: one call from Python costs about 2 us, which a single timed compiled update would
       include (20 % of IPW-ODKM at C=2048, d=32), and a fixed x repeated over a batch pulls the nearest prototypes
       onto x, which makes the partial distances of PDE unrealistically cheap.  Candidates come from Numba's
       generator, seeded per configuration and sample (the same draws in every process)
  n2b  the data and states of n1b in the same way (training inputs, distinct per sample, the same for every
       configuration)
  n2c  the learning of n1c compiled: the updates between two checkpoints run in one compiled call (learn_segment);
       data, initial prototypes and warm-up as n1c; candidate streams from Numba's generator (not the submitted ones)
  n1a_batch  the conditions of n1a with the NumPy updates in the design of n2a (added after the night-1 run of
       2026-12-11): a sample restores the configuration's state and runs `batch` updates, one call each, with fresh
       inputs N(0, I) (the inputs of n2a, continued), timed together; time per update = sample time / batch.
       batch = 4 x the batch of n2a (128 to 1024), 2 warm-up and np_reps (8) timed samples per configuration.  Why:
       in n1a, a single update timed between updates of the other configurations starts with caches emptied by them.
       At C=2048, d=32, lambda=8 this added 5-14 us per update (IPW-ODKM +54 %, BPM-NG tau=0.1 +17 %) against the
       per-update time of the n1c learning runs, whereas consecutive updates match those within 1-3 %
       (diagnose_n1a.py, results 20261211_144726_diagnose_n1a).  Switching the configuration still costs some tens of
       us per sample in NumPy: per-update time / learning time, median over the configurations, was 1.028 with
       batch 32, 1.015 with 128 and 1.004 with 512 (IPW-ODKM 1.060, 1.026, 1.021; diagnose_batch.py, results
       20261211_145334_diagnose_batch)
  n1b_batch  the data and states of n1b in the same way (training inputs, distinct per sample)
  n2a_warm, n2b_warm, n2a_cut_warm, n2b_cut_warm  n2a, n2b, n2a_cut and n2b_cut with NUMBA_WARM_UPDATES (64)
       untimed updates on the restored state before the timed `batch` updates of each sample (added 2026-12-12 after
       the night-2 run).  Why: after the restore the prototype matrix is not in the cache.  On digits70k (C=2048,
       d=784, batch 32) n2b_cut exceeded the per-update time of the n2d learning runs by 6-44 %; with batch 2048 the
       gap closed (IPW-ODKM 1.002, BPM-NG tau=0.1 [cut] 0.999, exact NG [cut] 1.033; diagnose_numba_batch.py)
  n2a_subcut_warm, n2b_subcut_warm, n1a_batch_subcut, n1b_batch_subcut  the designs of n2a_warm, n2b_warm, n1a_batch
       and n1b_batch with the configurations of subcut_configurations(): Sub-NG and Scaled Sub-NG with the precision
       cut of their weights, next to the configurations they are compared with (added 2026-12-12 after the E3 time to
       target).  Why: exact NG and BPM-NG had the precision cut, Sub-NG and Scaled Sub-NG sorted every candidate

Time of one update (n1a, n1b): perf_counter_ns around the call of the update function (candidate draws, distances,
ranks, weights and the in-place update); n1a_batch, n1b_batch: around `batch` consecutive calls, garbage collection
off while they run (as in n1c).  Implementations: "lean" (learning.online_step_lean, every method),
"submitted" (estimators.timed_method_update for n1a and n1b, learning.online_step for n1c; exact NG and BPM-NG at
tau = 0.1 and 0.25 only), which give bitwise the same prototypes (rev1/checks/lean_equivalence.py), and "numba"
(n2a, n2b, n2c; the same updates up to rounding, rev1/checks/numba_equivalence.py).

Usage: python -X utf8 -m experiments.rev1.timing.child <stage> --run-dir DIR --process P [--scale full|rehearsal|pilot]
       [--processor 8] [--mode flush|default]
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment, skill_scripts_on_path

single_thread_environment()
skill_scripts_on_path()

import argparse  # noqa: E402
import gc  # noqa: E402
import time  # noqa: E402
import uuid  # noqa: E402
from dataclasses import replace  # noqa: E402
from functools import partial  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402
from time import perf_counter_ns  # noqa: E402

import numpy as np  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

import fpmode  # noqa: E402
import winperf  # noqa: E402

from experiments.config import MASTER_SEED  # noqa: E402
from experiments.estimators import FixedState, make_fixed_state, timed_method_update  # noqa: E402
from experiments.large_scale_learning.run import (  # noqa: E402
    CHECKPOINTS,
    N_PROTOTYPES,
    NEIGHBORHOOD_SCALE,
    make_dataset,
)
from experiments.learning import evaluate, geometric_schedule, online_step, online_step_lean, train  # noqa: E402
from experiments.rev1 import methods_numba as nb  # noqa: E402
from experiments.rev1 import real_data  # noqa: E402
from experiments.rev1.common import JsonlWriter  # noqa: E402

TAUS = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.50, 0.75, 1.0)
SUB_TAUS = (0.10, 0.25)
SUBMITTED_TAUS = (0.10, 0.25)
CUT_TAUS = (0.10, 0.25)
TIMED_NAME = {"ng": "Exact NG", "bpm": "BPM-NG"}
SCALES = {
    # n1a/n1b repetitions (single updates), n2a/n2b samples (batches of updates), n1a_batch/n1b_batch samples,
    # conditions and data, n1c/n2c seeds and updates
    # night 2: digits_numba, digits_numpy (updates of n2d, n1d; None: the whole pass), e7_digits (E7's digits70k)
    "full": dict(reps=80, real_reps=80, nb_reps=30, np_reps=8, conditions="all", real="all", seeds=8, updates=12000,
                 digits_numba=None, digits_numpy=10500, e7_digits=None),
    "rehearsal": dict(reps=10, real_reps=10, nb_reps=5, np_reps=2, conditions="all", real="all", seeds=1,
                      updates=12000, digits_numba=10500, digits_numpy=2100, e7_digits=10500),
    "pilot": dict(reps=3, real_reps=3, nb_reps=2, np_reps=1, conditions="pilot", real="pilot", seeds=1, updates=600,
                  digits_numba=1050, digits_numpy=525, e7_digits=1050),
}
WARMUP_FIXED = 5
NUMBA_WARM_UPDATES = 64  # untimed updates after each restore in the *_warm stages
WARMUP_NUMPY_SAMPLES = 2
WARMUP_LEARNING = 256
NUMBA_SAMPLE_WORK = 2 ** 20
NUMPY_BATCH_FACTOR = 4


def numba_batch(n_prototypes: int, dimension: int) -> int:
    """Updates per timed sample of n2a and n2b: about 2**20 coordinates of the prototype matrix, 32 to 256."""
    return int(min(256, max(32, NUMBA_SAMPLE_WORK // (n_prototypes * dimension))))


def numpy_batch(n_prototypes: int, dimension: int) -> int:
    """Updates per timed sample of n1a_batch and n1b_batch: 4 x the batch of n2a and n2b (128 to 1024)."""
    return NUMPY_BATCH_FACTOR * numba_batch(n_prototypes, dimension)


def truncation_rules(lam: float, n_prototypes: int) -> list[tuple[int, str]]:
    """(K, rule) of the truncations: Rovetta and Zunino's K=15, Choy and Siu's K = floor(r lambda) + 1 with r in
    {3, 6, 9}, and the precision cut of the NG weights (rule "2^-53", K = ceil(53 log(2) lambda): exact NG up to
    rounding); K < C only (K >= C is exact NG); rules that give the same K are joined with "+"."""
    rules: dict[int, list[str]] = {15: ["K=15"]}
    for r in (3, 6, 9):
        rules.setdefault(int(np.floor(r * lam)) + 1, []).append(f"r={r}")
    rules.setdefault(nb.ng_cut(lam), []).append("2^-53")
    return [(k, "+".join(names)) for k, names in sorted(rules.items()) if k < n_prototypes]


def configurations(lam: float, n_prototypes: int) -> list[dict]:
    """Every configuration of one condition: label, method, tau, top_k, implementation (rule: which truncation or
    precision cut).  "[cut]": BPM-NG whose ranking stops at the precision cut K' (bpm_topk; BPM-NG up to rounding)."""
    rows = [dict(label="Exact NG", method="ng", tau=None, top_k=None, impl="lean"),
            dict(label="IPW-ODKM", method="ipw_odkm", tau=None, top_k=None, impl="lean")]
    rows += [dict(label=f"BPM-NG tau={t:g}", method="bpm", tau=t, top_k=None, impl="lean") for t in TAUS]
    rows += [dict(label=f"Sub-NG tau={t:g}", method="subsampled_ng", tau=t, top_k=None, impl="lean")
             for t in SUB_TAUS]
    rows += [dict(label=f"Scaled Sub-NG tau={t:g}", method="scale_corrected_subsampled_ng", tau=t, top_k=None,
                  impl="lean") for t in SUB_TAUS]
    rows += [dict(label=f"Truncated NG K={k}", method="truncated_ng", tau=None, top_k=k, impl="lean", rule=rule)
             for k, rule in truncation_rules(lam, n_prototypes)]
    rows += [dict(label=f"BPM-NG tau={t:g} [cut]", method="bpm_topk", tau=t, top_k=nb.bpm_cut(lam, t), impl="lean",
                  rule="2^-53") for t in CUT_TAUS]
    rows += [dict(label="Exact NG [submitted]", method="ng", tau=None, top_k=None, impl="submitted")]
    rows += [dict(label=f"BPM-NG tau={t:g} [submitted]", method="bpm", tau=t, top_k=None, impl="submitted")
             for t in SUBMITTED_TAUS]
    return rows


def n1a_conditions(which: str) -> list[dict]:
    """C, d, lambda of the submitted Figure 5 sweeps (lambda adds 4 and 16) and the grid of E4."""
    if which == "pilot":
        return [dict(C=128, d=32, lam=8.0), dict(C=2048, d=32, lam=8.0)]
    seen, rows = set(), []

    def add(c: int, d: int, lam: float, group: str) -> None:
        key = (c, d, lam)
        if key not in seen:
            seen.add(key)
            rows.append(dict(C=c, d=d, lam=lam, group=group))

    for c in (128, 512, 2048, 8192):
        add(c, 32, 8.0, "C")
    for d in (4, 32, 128, 512):
        add(2048, d, 8.0, "d")
    for lam in (2.0, 4.0, 8.0, 16.0, 32.0, 128.0):
        add(2048, 32, lam, "lambda")
    for c in (256, 2048):
        for d in (8, 32, 128):
            for lam in (2.0, 4.0, 8.0, 16.0, 32.0):
                add(c, d, lam, "E4")
    return rows


def one_update(cfg: dict, prototypes: np.ndarray, x: np.ndarray, lam: float, rng: np.random.Generator,
               state=None) -> tuple[int, int]:
    """Time one update (ns) and return it with the number of distance evaluations."""
    if cfg["impl"] == "lean":
        start = perf_counter_ns()
        step = online_step_lean(prototypes, x, 0.01, lam, cfg["method"], rng, tau=cfg["tau"], top_k=cfg["top_k"])
        return perf_counter_ns() - start, int(step["distance_evaluations"])
    start = perf_counter_ns()
    result = timed_method_update(state, TIMED_NAME[cfg["method"]], rng, tau=0.5 if cfg["tau"] is None else cfg["tau"])
    return perf_counter_ns() - start, int(result["candidate_count"])


def fixed_state_block(cfgs: list[dict], base_prototypes: np.ndarray, inputs: np.ndarray, lam: float, reps: int,
                      rng_base: int, order_rng: np.random.Generator) -> list[dict]:
    """Warm-up and timed repetitions of every configuration on its own copy of the state.  inputs: one row per
    update (warm-up first); a single row means a fixed input."""
    n = len(cfgs)
    protos = [base_prototypes.copy() for _ in range(n)]
    rngs = [np.random.default_rng(rng_base + i) for i in range(n)]
    times = [[] for _ in range(n)]
    counts = [[] for _ in range(n)]

    def x_at(t: int) -> np.ndarray:
        return inputs[0] if inputs.shape[0] == 1 else inputs[t]

    def states_for(i: int, t: int):
        if cfgs[i]["impl"] == "lean":
            return None
        # the submitted timed update reads x, the prototypes and lambda only
        return FixedState(x=x_at(t), prototypes=protos[i], squared_displacements=np.empty(0),
                          exact_coefficients=np.empty(0), neighborhood_scale=lam)

    for i in range(n):
        for t in range(WARMUP_FIXED):
            one_update(cfgs[i], protos[i], x_at(t), lam, rngs[i], states_for(i, t))
    for r in range(reps):
        t = WARMUP_FIXED + r
        for i in order_rng.permutation(n):
            state = states_for(int(i), t)
            ns, count = one_update(cfgs[i], protos[i], x_at(t), lam, rngs[i], state)
            times[i].append(ns)
            counts[i].append(count)
    return [dict(cfg, times_ns=times[i], distance_evaluations=counts[i],
                 median_us=float(np.median(times[i]) / 1e3)) for i, cfg in enumerate(cfgs)]


def numpy_batch_block(cfgs: list[dict], base: np.ndarray, inputs: np.ndarray, lam: float, reps: int, batch: int,
                      rng_base: int, order_rng: np.random.Generator) -> list[dict]:
    """The NumPy updates in the design of numba_fixed_block (n1a_batch, n1b_batch): each sample restores the
    configuration's state from base (outside the time) and runs `batch` updates with inputs[s * batch:(s + 1) *
    batch], one call each, timed together with garbage collection off.  Samples 0..WARMUP_NUMPY_SAMPLES-1 warm up;
    then every repetition runs every configuration once in a random order.  Candidates come from one NumPy generator
    per configuration (the same draws in every process).  Per sample: time and distance evaluations per update."""
    n = len(cfgs)
    if inputs.shape[0] < (WARMUP_NUMPY_SAMPLES + reps) * batch:
        raise ValueError("not enough inputs for the samples")
    protos = [base.copy() for _ in range(n)]
    rngs = [np.random.default_rng(rng_base + i) for i in range(n)]
    results: list = [None] * batch
    times = [[] for _ in range(n)]
    counts = [[] for _ in range(n)]

    def sample(i: int, s: int) -> tuple[float, float]:
        cfg, rng, prototypes = cfgs[i], rngs[i], protos[i]
        prototypes[:] = base
        stream = inputs[s * batch:(s + 1) * batch]
        if cfg["impl"] == "lean":
            method, tau, top_k = cfg["method"], cfg["tau"], cfg["top_k"]
            gc.disable()
            try:
                start = perf_counter_ns()
                for j in range(batch):
                    results[j] = online_step_lean(prototypes, stream[j], 0.01, lam, method, rng, tau=tau, top_k=top_k)
                elapsed = perf_counter_ns() - start
            finally:
                gc.enable()
            evaluations = sum(int(step["distance_evaluations"]) for step in results)
        else:
            # the submitted timed update reads x, the prototypes and lambda only; the states are built before the time
            states = [FixedState(x=x, prototypes=prototypes, squared_displacements=np.empty(0),
                                 exact_coefficients=np.empty(0), neighborhood_scale=lam) for x in stream]
            name, tau = TIMED_NAME[cfg["method"]], 0.5 if cfg["tau"] is None else cfg["tau"]
            gc.disable()
            try:
                start = perf_counter_ns()
                for j in range(batch):
                    results[j] = timed_method_update(states[j], name, rng, tau=tau)
                elapsed = perf_counter_ns() - start
            finally:
                gc.enable()
            evaluations = sum(int(result["candidate_count"]) for result in results)
        return elapsed / batch, evaluations / batch

    for i in range(n):
        for s in range(WARMUP_NUMPY_SAMPLES):
            sample(i, s)
    for r in range(reps):
        s = WARMUP_NUMPY_SAMPLES + r
        for i in order_rng.permutation(n):
            ns, evaluations = sample(int(i), s)
            times[int(i)].append(ns)
            counts[int(i)].append(evaluations)
    return [dict(cfg, batch=batch, times_ns=times[i], distance_evaluations=counts[i],
                 median_us=float(np.median(times[i]) / 1e3)) for i, cfg in enumerate(cfgs)]


class SpeedCheck:
    """1,000 lean exact-NG updates at C=2048, d=32, lambda=8 on a fixed state (always the same work)."""

    def __init__(self) -> None:
        state = make_fixed_state(np.random.default_rng(MASTER_SEED + 4000), 2048, 32, 8.0)
        self.x = state.x
        self.base = state.prototypes[np.random.default_rng(1).permutation(2048)]

    def measure(self) -> dict:
        prototypes = self.base.copy()
        rng = np.random.default_rng(0)
        times = []
        started = time.perf_counter()
        for _ in range(1000):
            start = perf_counter_ns()
            online_step_lean(prototypes, self.x, 0.01, 8.0, "ng", rng, tau=None)
            times.append(perf_counter_ns() - start)
        return {"seconds": time.perf_counter() - started, "median_us": float(np.median(times) / 1e3),
                "processor": winperf.current_processor()}


def stage_n1a(writer: JsonlWriter, process: int, scale: dict, attempt: str) -> None:
    for index, cond in enumerate(n1a_conditions(scale["conditions"])):
        c, d, lam = cond["C"], cond["d"], cond["lam"]
        state_rng = np.random.default_rng(MASTER_SEED + 4000)
        state = make_fixed_state(state_rng, c, d, lam)
        base = state.prototypes[state_rng.permutation(c)]
        cfgs = configurations(lam, c)
        rows = fixed_state_block(cfgs, base, state.x[None, :], lam, scale["reps"],
                                 MASTER_SEED + 5000 + 100 * index,
                                 np.random.default_rng(MASTER_SEED + 6000 + 1000 * process + index))
        for row in rows:
            writer.write({"stage": "n1a", "attempt": attempt, "process": process, "condition": index, **cond, **row,
                          "processor": winperf.current_processor()})
        print(f"n1a p{process} condition {index + 1} C={c} d={d} lambda={lam:g} done", flush=True)


def stage_n1b(writer: JsonlWriter, process: int, scale: dict, attempt: str) -> None:
    names = real_data.LARGE if scale["real"] == "all" else ("birch1",)
    for index, name in enumerate(names):
        part = real_data.split(name, 0)
        rng = np.random.default_rng(MASTER_SEED + 7000 + index)
        base = part.train[rng.choice(part.train.shape[0], size=N_PROTOTYPES, replace=False)]
        inputs = part.train[rng.choice(part.train.shape[0], size=WARMUP_FIXED + scale["real_reps"], replace=False)]
        cfgs = configurations(NEIGHBORHOOD_SCALE, N_PROTOTYPES)
        rows = fixed_state_block(cfgs, base, inputs, NEIGHBORHOOD_SCALE, scale["real_reps"],
                                 MASTER_SEED + 8000 + 100 * index,
                                 np.random.default_rng(MASTER_SEED + 9000 + 1000 * process + index))
        for row in rows:
            writer.write({"stage": "n1b", "attempt": attempt, "process": process, "dataset": name,
                          "d": int(part.train.shape[1]), "C": N_PROTOTYPES, "lam": NEIGHBORHOOD_SCALE,
                          "preprocessing": part.preprocessing, **row, "processor": winperf.current_processor()})
        print(f"n1b p{process} {name} d={part.train.shape[1]} done", flush=True)


def stage_n1a_batch(writer: JsonlWriter, process: int, scale: dict, attempt: str, configs=None,
                    name: str = "n1a_batch") -> None:
    """The states of n1a, the inputs of n2a (the same generator, continued), the NumPy configurations of n1a
    (configs(lam, C): another list of configurations, as in the night-2 stage n1a_batch_cut)."""
    configs = configs or configurations
    for index, cond in enumerate(n1a_conditions(scale["conditions"])):
        c, d, lam = cond["C"], cond["d"], cond["lam"]
        state_rng = np.random.default_rng(MASTER_SEED + 4000)
        state = make_fixed_state(state_rng, c, d, lam)
        base = np.ascontiguousarray(state.prototypes[state_rng.permutation(c)])
        batch = numpy_batch(c, d)
        inputs = np.random.default_rng(MASTER_SEED + 4500 + index).normal(
            size=((WARMUP_NUMPY_SAMPLES + scale["np_reps"]) * batch, d))
        rows = numpy_batch_block(configs(lam, c), base, inputs, lam, scale["np_reps"], batch,
                                 MASTER_SEED + 5000 + 100 * index,
                                 np.random.default_rng(MASTER_SEED + 6000 + 1000 * process + index))
        for row in rows:
            writer.write({"stage": name, "attempt": attempt, "process": process, "condition": index, **cond,
                          **row, "processor": winperf.current_processor()})
        print(f"{name} p{process} condition {index + 1} C={c} d={d} lambda={lam:g} done", flush=True)


def stage_n1b_batch(writer: JsonlWriter, process: int, scale: dict, attempt: str, configs=None,
                    name: str = "n1b_batch") -> None:
    """The data and states of n1b (the states of n2b), distinct training inputs per sample, the NumPy configurations
    (configs(lam, C): another list, as in the night-2 stage n1b_batch_cut)."""
    configs = configs or configurations
    names = real_data.LARGE if scale["real"] == "all" else ("birch1",)
    for index, dataset in enumerate(names):
        part = real_data.split(dataset, 0)
        rng = np.random.default_rng(MASTER_SEED + 7000 + index)
        base = np.ascontiguousarray(part.train[rng.choice(part.train.shape[0], size=N_PROTOTYPES, replace=False)])
        batch = numpy_batch(N_PROTOTYPES, part.train.shape[1])
        inputs = np.ascontiguousarray(part.train[rng.choice(part.train.shape[0],
                                                            size=(WARMUP_NUMPY_SAMPLES + scale["np_reps"]) * batch,
                                                            replace=False)])
        rows = numpy_batch_block(configs(NEIGHBORHOOD_SCALE, N_PROTOTYPES), base, inputs, NEIGHBORHOOD_SCALE,
                                 scale["np_reps"], batch, MASTER_SEED + 8000 + 100 * index,
                                 np.random.default_rng(MASTER_SEED + 9000 + 1000 * process + index))
        for row in rows:
            writer.write({"stage": name, "attempt": attempt, "process": process, "dataset": dataset,
                          "d": int(part.train.shape[1]), "C": N_PROTOTYPES, "lam": NEIGHBORHOOD_SCALE,
                          "preprocessing": part.preprocessing, **row, "processor": winperf.current_processor()})
        print(f"{name} p{process} {dataset} d={part.train.shape[1]} done", flush=True)


def stage_n1c(writer: JsonlWriter, process: int, scale: dict, attempt: str) -> None:
    rates = geometric_schedule(0.08, 0.01, 12000)[: scale["updates"]]
    checkpoints = np.array([c for c in CHECKPOINTS if c <= scale["updates"]])
    if checkpoints[-1] != scale["updates"]:
        checkpoints = np.append(checkpoints, scale["updates"])
    cfgs = configurations(NEIGHBORHOOD_SCALE, N_PROTOTYPES)
    for seed in range(scale["seeds"]):
        data_seed = MASTER_SEED + 30000 + seed
        dataset = make_dataset(data_seed)
        indices = np.random.default_rng(data_seed + 1000).choice(dataset.initial_pool.shape[0], size=N_PROTOTYPES,
                                                                 replace=False)
        initial = dataset.initial_pool[indices].copy()
        order = np.random.default_rng(MASTER_SEED + 12000 + 1000 * process + seed).permutation(len(cfgs))
        for position, i in enumerate(order):
            cfg = cfgs[int(i)]
            step = online_step_lean if cfg["impl"] == "lean" else online_step
            stream = 0 if cfg["method"] == "ng" else 1
            scratch = initial.copy()
            warm_rng = np.random.default_rng(data_seed + 9000 + stream)
            for t in range(WARMUP_LEARNING):
                step(scratch, dataset.stream[t], float(rates[t]), NEIGHBORHOOD_SCALE, cfg["method"], warm_rng,
                     tau=cfg["tau"], top_k=cfg["top_k"])
            gc.collect()
            gc.disable()
            try:
                trajectory, summary = train(cfg["method"], dataset, initial, rates, NEIGHBORHOOD_SCALE, checkpoints,
                                            np.random.default_rng(data_seed + 2000 + stream), tau=cfg["tau"],
                                            evaluation_neighborhood_scale=NEIGHBORHOOD_SCALE, top_k=cfg["top_k"],
                                            step_function=step)
            finally:
                gc.enable()
            writer.write({"stage": "n1c", "attempt": attempt, "process": process, "seed": seed,
                          "execution_position": position, **cfg, "updates": int(scale["updates"]), **summary,
                          "trajectory": [{key: row[key] for key in ("iteration", "kernel_seconds", "ng_objective",
                                                                     "quantization_error")} for row in trajectory],
                          "initial_ng_objective": trajectory[0]["ng_objective"],
                          "final_ng_objective": trajectory[-1]["ng_objective"],
                          "final_quantization_error": trajectory[-1]["quantization_error"],
                          "processor": winperf.current_processor()})
            print(f"n1c p{process} seed {seed} {cfg['label']} ({cfg['impl']}): {summary['runtime_seconds']:.3f} s",
                  flush=True)


def numba_configurations(lam: float, n_prototypes: int) -> list[dict]:
    """The compiled counterparts of configurations(), plus PDE + truncation (Choy and Siu, Algorithm 1)."""
    rows = [dict(label="Exact NG", method="ng", tau=None, top_k=None, impl="numba"),
            dict(label="IPW-ODKM", method="ipw_odkm", tau=None, top_k=None, impl="numba")]
    rows += [dict(label=f"BPM-NG tau={t:g}", method="bpm", tau=t, top_k=None, impl="numba") for t in TAUS]
    rows += [dict(label=f"Sub-NG tau={t:g}", method="subsampled_ng", tau=t, top_k=None, impl="numba")
             for t in SUB_TAUS]
    rows += [dict(label=f"Scaled Sub-NG tau={t:g}", method="scale_corrected_subsampled_ng", tau=t, top_k=None,
                  impl="numba") for t in SUB_TAUS]
    for k, rule in truncation_rules(lam, n_prototypes):
        rows.append(dict(label=f"Truncated NG K={k}", method="truncated_ng", tau=None, top_k=k, impl="numba",
                         rule=rule))
        rows.append(dict(label=f"PDE truncated NG K={k}", method="pde_truncated_ng", tau=None, top_k=k,
                         impl="numba", rule=rule))
    rows += [dict(label=f"BPM-NG tau={t:g} [cut]", method="bpm_topk", tau=t, top_k=nb.bpm_cut(lam, t),
                  impl="numba", rule="2^-53") for t in CUT_TAUS]
    return rows


def numba_fixed_block(cfgs: list[dict], base: np.ndarray, inputs: np.ndarray, lam: float, reps: int, batch: int,
                      seed: int, order_rng: np.random.Generator, warm: int = 0) -> list[dict]:
    """Samples of the compiled update: each restores the configuration's state from base (outside the time), runs
    `warm` untimed updates (0: none) and then `batch` timed updates in one compiled call, with
    inputs[s * (warm + batch):(s + 1) * (warm + batch)].  Samples 0..WARMUP_FIXED-1 warm up; then every repetition
    runs every configuration once in a random order.  Per sample: time, distance evaluations and coordinates per
    timed update."""
    n = len(cfgs)
    span = warm + batch
    if inputs.shape[0] < (WARMUP_FIXED + reps) * span:
        raise ValueError("not enough inputs for the samples")
    protos = [base.copy() for _ in range(n)]
    params = [nb.parameters(cfg["method"], lam, cfg["tau"], cfg["top_k"]) for cfg in cfgs]
    bufs = [nb.buffers(base.shape[0], cfg["top_k"]) for cfg in cfgs]
    rates = np.full(span, 0.01)
    times = [[] for _ in range(n)]
    counts = [[] for _ in range(n)]
    coordinates = [[] for _ in range(n)]

    def sample(i: int, s: int) -> tuple[float, float, float]:
        q = params[i]
        cand, dist, top_d, top_i = bufs[i]
        protos[i][:] = base
        nb.seed_numba(seed + 1000 * i + s)
        stream = inputs[s * span:(s + 1) * span]
        if warm:
            nb.learn_segment(protos[i], stream, rates, 0, warm, q["code"], q["p"], q["first"], q["ratio"], q["k"],
                             cand, dist, top_d, top_i)
        start = perf_counter_ns()
        evaluations, coords = nb.learn_segment(protos[i], stream, rates, warm, span, q["code"], q["p"], q["first"],
                                               q["ratio"], q["k"], cand, dist, top_d, top_i)
        return (perf_counter_ns() - start) / batch, evaluations / batch, coords / batch

    for i in range(n):
        for s in range(WARMUP_FIXED):
            sample(i, s)
    for r in range(reps):
        s = WARMUP_FIXED + r
        for i in order_rng.permutation(n):
            ns, evaluations, coords = sample(int(i), s)
            times[i].append(ns)
            counts[i].append(evaluations)
            coordinates[i].append(coords)
    return [dict(cfg, batch=batch, warm=warm, times_ns=times[i], distance_evaluations=counts[i],
                 coordinates=coordinates[i], median_us=float(np.median(times[i]) / 1e3)) for i, cfg in enumerate(cfgs)]


def stage_n2a(writer: JsonlWriter, process: int, scale: dict, attempt: str, configs=None, name: str = "n2a",
              warm: int = 0) -> None:
    configs = configs or numba_configurations
    nb.compile_all()
    for index, cond in enumerate(n1a_conditions(scale["conditions"])):
        c, d, lam = cond["C"], cond["d"], cond["lam"]
        state_rng = np.random.default_rng(MASTER_SEED + 4000)
        state = make_fixed_state(state_rng, c, d, lam)
        base = np.ascontiguousarray(state.prototypes[state_rng.permutation(c)])
        batch = numba_batch(c, d)
        inputs = np.random.default_rng(MASTER_SEED + 4500 + index).normal(
            size=((WARMUP_FIXED + scale["nb_reps"]) * (warm + batch), d))
        rows = numba_fixed_block(configs(lam, c), base, inputs, lam, scale["nb_reps"], batch,
                                 MASTER_SEED + 5000 + 100000 * index,
                                 np.random.default_rng(MASTER_SEED + 6000 + 1000 * process + index), warm)
        for row in rows:
            writer.write({"stage": name, "attempt": attempt, "process": process, "condition": index, **cond, **row,
                          "processor": winperf.current_processor()})
        print(f"{name} p{process} condition {index + 1} C={c} d={d} lambda={lam:g} done", flush=True)


def stage_n2b(writer: JsonlWriter, process: int, scale: dict, attempt: str, configs=None, name: str = "n2b",
              warm: int = 0) -> None:
    configs = configs or numba_configurations
    nb.compile_all()
    names = real_data.LARGE if scale["real"] == "all" else ("birch1",)
    for index, dataset in enumerate(names):
        part = real_data.split(dataset, 0)
        rng = np.random.default_rng(MASTER_SEED + 7000 + index)
        base = np.ascontiguousarray(part.train[rng.choice(part.train.shape[0], size=N_PROTOTYPES, replace=False)])
        batch = numba_batch(N_PROTOTYPES, part.train.shape[1])
        inputs = np.ascontiguousarray(part.train[rng.choice(part.train.shape[0],
                                                            size=(WARMUP_FIXED + scale["nb_reps"]) * (warm + batch),
                                                            replace=False)])
        rows = numba_fixed_block(configs(NEIGHBORHOOD_SCALE, N_PROTOTYPES), base, inputs,
                                 NEIGHBORHOOD_SCALE, scale["nb_reps"], batch, MASTER_SEED + 8000 + 100000 * index,
                                 np.random.default_rng(MASTER_SEED + 9000 + 1000 * process + index), warm)
        for row in rows:
            writer.write({"stage": name, "attempt": attempt, "process": process, "dataset": dataset,
                          "d": int(part.train.shape[1]), "C": N_PROTOTYPES, "lam": NEIGHBORHOOD_SCALE,
                          "preprocessing": part.preprocessing, **row, "processor": winperf.current_processor()})
        print(f"{name} p{process} {dataset} d={part.train.shape[1]} done", flush=True)


def stage_n2c(writer: JsonlWriter, process: int, scale: dict, attempt: str) -> None:
    """Compiled learning: the updates between checkpoints run in one compiled call (learn_segment), timed with
    perf_counter_ns; the evaluation at the checkpoints (NumPy, as submitted) is outside the time."""
    nb.compile_all()
    rates = np.ascontiguousarray(geometric_schedule(0.08, 0.01, 12000)[: scale["updates"]])
    checkpoints = [int(c) for c in CHECKPOINTS if c <= scale["updates"]]
    if checkpoints[-1] != scale["updates"]:
        checkpoints.append(int(scale["updates"]))
    cfgs = numba_configurations(NEIGHBORHOOD_SCALE, N_PROTOTYPES)
    for seed in range(scale["seeds"]):
        data_seed = MASTER_SEED + 30000 + seed
        dataset = make_dataset(data_seed)
        stream_data = np.ascontiguousarray(dataset.stream)
        indices = np.random.default_rng(data_seed + 1000).choice(dataset.initial_pool.shape[0], size=N_PROTOTYPES,
                                                                 replace=False)
        initial = np.ascontiguousarray(dataset.initial_pool[indices])
        order = np.random.default_rng(MASTER_SEED + 13000 + 1000 * process + seed).permutation(len(cfgs))
        for position, i in enumerate(order):
            cfg = cfgs[int(i)]
            q = nb.parameters(cfg["method"], NEIGHBORHOOD_SCALE, cfg["tau"], cfg["top_k"])
            cand, dist, top_d, top_i = nb.buffers(N_PROTOTYPES, cfg["top_k"])
            stream_id = 0 if q["code"] in (nb.EXACT, nb.TRUNC, nb.PDE) else 1
            scratch = initial.copy()
            nb.seed_numba(data_seed + 9000 + stream_id)
            nb.learn_segment(scratch, stream_data, rates, 0, WARMUP_LEARNING, q["code"], q["p"], q["first"],
                             q["ratio"], q["k"], cand, dist, top_d, top_i)
            current = initial.copy()
            nb.seed_numba(data_seed + 2000 + stream_id)
            kernel_ns = 0
            evaluations = 0
            coordinates = 0
            trajectory = []
            previous = 0
            for checkpoint in checkpoints:
                if checkpoint > previous:
                    gc.collect()
                    gc.disable()
                    try:
                        start = perf_counter_ns()
                        e, c = nb.learn_segment(current, stream_data, rates, previous, checkpoint, q["code"], q["p"],
                                                q["first"], q["ratio"], q["k"], cand, dist, top_d, top_i)
                        kernel_ns += perf_counter_ns() - start
                    finally:
                        gc.enable()
                    evaluations += int(e)
                    coordinates += int(c)
                    previous = checkpoint
                metrics = evaluate(dataset.evaluation, dataset.labels, current, NEIGHBORHOOD_SCALE)
                # cumulative counts: the differences between checkpoints give the cost per update along the run
                # (PDE abandons more as the prototypes settle)
                trajectory.append({"iteration": checkpoint, "kernel_seconds": kernel_ns / 1e9,
                                   "distance_evaluations": evaluations, "coordinates": coordinates,
                                   "ng_objective": metrics["ng_objective"],
                                   "quantization_error": metrics["quantization_error"]})
            writer.write({"stage": "n2c", "attempt": attempt, "process": process, "seed": seed,
                          "execution_position": position, **cfg, "updates": int(scale["updates"]),
                          "runtime_seconds": kernel_ns / 1e9,
                          "mean_distance_evaluations": evaluations / scale["updates"],
                          "mean_coordinates": coordinates / scale["updates"], "trajectory": trajectory,
                          "initial_ng_objective": trajectory[0]["ng_objective"],
                          "final_ng_objective": trajectory[-1]["ng_objective"],
                          "final_quantization_error": trajectory[-1]["quantization_error"],
                          "processor": winperf.current_processor()})
            print(f"n2c p{process} seed {seed} {cfg['label']}: {kernel_ns / 1e9:.3f} s", flush=True)


# ---------------------------------------------------------------------------- night 2 (D15; experiments/PLAN.md 6)

NIGHT2_CUT_TAUS = (0.05, 0.10, 0.15, 0.20, 0.25, 0.50, 0.75)
DIGITS = "digits70k"
DIGITS_EVERY = 5250  # checkpoints of the digits70k learning: every tenth of the pass (as E2b)


def cut_configurations(lam: float, n_prototypes: int, impl: str) -> list[dict]:
    """Night 2 (D15): the precision-cut curve over tau within one process: IPW-ODKM (tau = 0), BPM-NG [cut] at
    NIGHT2_CUT_TAUS (0.1 and 0.25 repeat night 1: the anchors between the nights) and exact NG [cut] (tau = 1:
    truncated NG at K = ceil(53 log(2) lambda), or exact NG when that K >= C).  impl: "numba" or "lean" (NumPy).
    Labels as in night 1."""
    k = nb.ng_cut(lam)
    rows = [dict(label="IPW-ODKM", method="ipw_odkm", tau=None, top_k=None, impl=impl)]
    rows += [dict(label=f"BPM-NG tau={t:g} [cut]", method="bpm_topk", tau=t, top_k=nb.bpm_cut(lam, t), impl=impl,
                  rule="2^-53") for t in NIGHT2_CUT_TAUS]
    if k < n_prototypes:
        rows.append(dict(label=f"Truncated NG K={k}", method="truncated_ng", tau=None, top_k=k, impl=impl,
                         rule="2^-53"))
    else:
        rows.append(dict(label="Exact NG", method="ng", tau=None, top_k=None, impl=impl, rule="K>=C"))
    return rows


def subcut_configurations(lam: float, n_prototypes: int, impl: str) -> list[dict]:
    """After the E3 time to target (2026-12-12): Sub-NG and Scaled Sub-NG with the precision cut of their weights
    exp(-r/lambda) (divided by q in Scaled Sub-NG), i.e. the nearest K = ceil(53 log(2) lambda) candidates: the rule
    of exact NG [cut] and BPM-NG [cut] (the first weight left out is below 2**-53 of the first weight), so the same
    learning up to rounding (checks/numba_equivalence.py, N7).  Next to them, measured again in the same processes:
    Sub-NG and Scaled Sub-NG without the cut, BPM-NG [cut] (tau = 0.1, 0.25) and exact NG [cut] (truncated NG at K,
    or exact NG when K >= C).  When K is at least the number of candidates, the cut leaves nothing out and the update
    is the one without the cut.  impl: "numba" or "lean" (NumPy).  Labels as in night 1 and 2."""
    k = nb.ng_cut(lam)
    rows = []
    for name, method in (("Sub-NG", "subsampled_ng"), ("Scaled Sub-NG", "scale_corrected_subsampled_ng")):
        for t in SUB_TAUS:
            rows += [dict(label=f"{name} tau={t:g}", method=method, tau=t, top_k=None, impl=impl),
                     dict(label=f"{name} tau={t:g} [cut]", method=f"{method}_topk", tau=t, top_k=k, impl=impl,
                          rule="2^-53")]
    rows += [dict(label=f"BPM-NG tau={t:g} [cut]", method="bpm_topk", tau=t, top_k=nb.bpm_cut(lam, t), impl=impl,
                  rule="2^-53") for t in CUT_TAUS]
    if k < n_prototypes:
        rows.append(dict(label=f"Truncated NG K={k}", method="truncated_ng", tau=None, top_k=k, impl=impl,
                         rule="2^-53"))
    else:
        rows.append(dict(label="Exact NG", method="ng", tau=None, top_k=None, impl=impl, rule="K>=C"))
    return rows


def learning_configurations() -> list[dict]:
    """The methods of E3 on real data in the implementations of the untimed runs (engine.numba_parameters: exact NG
    and BPM-NG with the precision cut), and exact NG and BPM-NG (tau = 0.1) with the full ranking (D15).  spec: the
    trial of the untimed runs (its candidate stream), cut: whether the precision cut is used."""
    from experiments.rev1 import engine

    rows = [("Exact NG [cut]", engine.trial("ng"), True), ("Exact NG", engine.trial("ng"), False),
            ("BPM-NG tau=0.1 [cut]", engine.trial("bpm", tau=0.1), True),
            ("BPM-NG tau=0.1", engine.trial("bpm", tau=0.1), False),
            ("Scaled Sub-NG tau=0.1", engine.trial("scale_corrected_subsampled_ng", tau=0.1), False),
            ("Scaled Sub-NG tau=0.25", engine.trial("scale_corrected_subsampled_ng", tau=0.25), False),
            ("Truncated NG K=15", engine.trial("truncated_ng", top_k=15), False),
            ("Truncated NG K=49", engine.trial("truncated_ng", top_k=49), False),
            ("IPW-ODKM", engine.trial("ipw_odkm"), False)]
    return [dict(label=label, spec=spec, cut=cut) for label, spec, cut in rows]


def lean_method(spec: dict, cut: bool) -> tuple[str, int | None]:
    """The NumPy (online_step_lean) method and top_k of a trial, with the precision cut of engine.numba_parameters."""
    method, tau, lam = spec["method"], spec["tau"], float(spec["lam"])
    if cut and method == "ng" and nb.ng_cut(lam) < N_PROTOTYPES:
        return "truncated_ng", nb.ng_cut(lam)
    if cut and method == "bpm" and float(tau) > 0.0:
        return "bpm_topk", nb.bpm_cut(lam, float(tau))
    return method, spec["top_k"]


def digits_problem():
    """The digits70k problem of E2b and E3, seed 0 (engine.make_problem), with its training stream in learning order
    copied into the process (no memory-mapped reads while timing)."""
    from experiments.rev1 import engine

    problem = engine.make_problem({"family": "real", "name": DIGITS, "seed": 0})
    stream = np.ascontiguousarray(problem.data[problem.order])
    rates = np.ascontiguousarray(engine.schedule_rates(engine.SUBMITTED_SCHEDULE, stream.shape[0]))
    data_sq = np.einsum("ij,ij->i", problem.evaluation, problem.evaluation)
    return problem, stream, rates, data_sq


def digits_learning(writer: JsonlWriter, process: int, scale: dict, attempt: str, engine_name: str) -> None:
    """n2d (Numba) and n1d (NumPy): learning on digits70k (C=2048, lambda=8, the submitted schedule over the pass) with
    the configurations of learning_configurations(), from the initial prototypes and candidate streams of the untimed
    runs (the same prototypes as E2b, seed 0).  Per configuration (in a random order per process): 256 warm-up
    updates on a scratch copy with another stream, then the run; the updates between two checkpoints are timed
    together (Numba: one compiled call; NumPy: consecutive calls), garbage collection off; the evaluation at the
    checkpoints (engine.evaluate_fast, 2,048 points) is outside the time.  Updates: scale["digits_numba"] or
    scale["digits_numpy"] (None: the whole pass)."""
    from experiments.rev1 import engine

    stage = "n2d" if engine_name == "numba" else "n1d"
    if engine_name == "numba":
        nb.compile_all()
    problem, stream, rates, data_sq = digits_problem()
    updates = stream.shape[0] if scale[f"digits_{engine_name}"] is None else int(scale[f"digits_{engine_name}"])
    checkpoints = sorted({*range(0, updates + 1, DIGITS_EVERY), updates})
    cfgs = learning_configurations()
    order = np.random.default_rng(MASTER_SEED + (14000 if engine_name == "numba" else 15000)
                                  + 1000 * process).permutation(len(cfgs))
    for position, i in enumerate(order):
        cfg = cfgs[int(i)]
        spec, cut = cfg["spec"], cfg["cut"]
        seed = engine.candidate_seed(problem, spec, engine_name)
        current = problem.initials["pool"].copy()
        scratch = current.copy()
        if engine_name == "numba":
            q, implementation = engine.numba_parameters(spec, N_PROTOTYPES, cut=cut)
            cand, dist, top_d, top_i = nb.buffers(N_PROTOTYPES, max(int(q["k"]), 1))
            nb.seed_numba((seed + 7000) % 2**32)
            nb.learn_segment(scratch, stream, rates, 0, WARMUP_LEARNING, q["code"], q["p"], q["first"], q["ratio"],
                             q["k"], cand, dist, top_d, top_i)
            nb.seed_numba(seed % 2**32)
        else:
            method, top_k = lean_method(spec, cut)
            implementation = f"numpy lean {method}" + (f" K={top_k}" if top_k is not None else "")
            warm_rng = np.random.default_rng(seed + 7000)
            for t in range(WARMUP_LEARNING):
                online_step_lean(scratch, stream[t], float(rates[t]), float(spec["lam"]), method, warm_rng,
                                 tau=spec["tau"], top_k=top_k)
            rng = np.random.default_rng(seed)
        kernel_ns = 0
        evaluations = 0
        trajectory = []
        previous = 0
        for checkpoint in checkpoints:
            if checkpoint > previous:
                gc.collect()
                gc.disable()
                try:
                    if engine_name == "numba":
                        start = perf_counter_ns()
                        e, _ = nb.learn_segment(current, stream, rates, previous, checkpoint, q["code"], q["p"],
                                                q["first"], q["ratio"], q["k"], cand, dist, top_d, top_i)
                        kernel_ns += perf_counter_ns() - start
                        evaluations += int(e)
                    else:
                        lam, tau = float(spec["lam"]), spec["tau"]
                        start = perf_counter_ns()
                        for t in range(previous, checkpoint):
                            step = online_step_lean(current, stream[t], float(rates[t]), lam, method, rng, tau=tau,
                                                    top_k=top_k)
                            evaluations += step["distance_evaluations"]
                        kernel_ns += perf_counter_ns() - start
                finally:
                    gc.enable()
                previous = checkpoint
            metrics = engine.evaluate_fast(problem.evaluation, current, (8.0,), data_sq)
            trajectory.append({"iteration": checkpoint, "kernel_seconds": kernel_ns / 1e9,
                               "distance_evaluations": int(evaluations), "ng_objective": metrics["J8"],
                               "quantization_error": metrics["qe"]})
        writer.write({"stage": stage, "attempt": attempt, "process": process, "dataset": DIGITS, "seed": 0,
                      "execution_position": position, "label": cfg["label"], "method": spec["method"],
                      "tau": spec["tau"], "top_k": spec["top_k"], "cut": cut, "implementation": implementation,
                      "candidate_seed": seed, "updates": updates, "pass_length": int(stream.shape[0]),
                      "runtime_seconds": kernel_ns / 1e9, "mean_distance_evaluations": evaluations / updates,
                      "trajectory": trajectory, "initial_ng_objective": trajectory[0]["ng_objective"],
                      "final_ng_objective": trajectory[-1]["ng_objective"],
                      "final_quantization_error": trajectory[-1]["quantization_error"],
                      "processor": winperf.current_processor()})
        print(f"{stage} p{process} {cfg['label']}: {kernel_ns / 1e9:.3f} s for {updates} updates", flush=True)


def stage_e7(writer: JsonlWriter, process: int, scale: dict, attempt: str) -> None:
    """E7, the whole time of a run as a user would make it: preparing the data (the large synthetic data: generated
    by make_dataset; digits70k: real_data.split, which reads the cached matrix, divides by 255 and splits, after one
    untimed read that warms the file cache), the initial prototypes, the learning (Numba: one compiled call; NumPy:
    the update loop) and the final evaluation (engine.evaluate_fast: NG objective and quantization error on at most
    2,048 evaluation points), each part timed with perf_counter.  Garbage collection stays on (gc.collect() before
    each run).  Configurations: exact NG and BPM-NG (tau = 0.1), cut and full, and IPW-ODKM, in Numba on both data
    and in NumPy on the large synthetic data only (a NumPy pass of digits70k takes several minutes per method; its
    learning time is n1d's).  Seed 0 of each; the order of the runs is random per process.  The cost of loading the
    compiled kernels (Numba's cache) is measured once per process (compile_seconds)."""
    from experiments.rev1 import engine

    started = time.perf_counter()
    nb.compile_all()
    compile_seconds = time.perf_counter() - started
    real_data.split(DIGITS, 0)  # warms the file cache (untimed)
    gc.collect()
    rows = [(label, spec, cut, impl, data) for data in ("synthetic-large", DIGITS)
            for impl in (("numba", "numpy") if data == "synthetic-large" else ("numba",))
            for label, spec, cut in (("Exact NG [cut]", engine.trial("ng"), True),
                                     ("Exact NG", engine.trial("ng"), False),
                                     ("BPM-NG tau=0.1 [cut]", engine.trial("bpm", tau=0.1), True),
                                     ("BPM-NG tau=0.1", engine.trial("bpm", tau=0.1), False),
                                     ("IPW-ODKM", engine.trial("ipw_odkm"), False))]
    order = np.random.default_rng(MASTER_SEED + 16000 + 1000 * process).permutation(len(rows))
    for position, i in enumerate(order):
        label, spec, cut, impl, data = rows[int(i)]
        lam = float(spec["lam"])
        gc.collect()
        t0 = time.perf_counter()
        if data == "synthetic-large":
            data_seed = MASTER_SEED + 30000
            dataset = make_dataset(data_seed)
            stream, evaluation = np.ascontiguousarray(dataset.stream), dataset.evaluation
            pool = dataset.initial_pool
            init_seed = data_seed + 1000
            limit = scale["updates"]
        else:
            data_seed = MASTER_SEED + engine.OFFSETS["real"] + engine.STRIDE * real_data.LARGE.index(DIGITS)
            part = real_data.split(DIGITS, 0)
            stream = np.ascontiguousarray(part.train[np.random.default_rng(data_seed).permutation(part.train.shape[0])])
            pool = part.train
            keep = np.sort(np.random.default_rng(data_seed + 2000).choice(part.evaluation.shape[0], size=2048,
                                                                          replace=False))
            evaluation = np.ascontiguousarray(part.evaluation[keep])
            init_seed = data_seed + 1000
            limit = scale["e7_digits"]
        t1 = time.perf_counter()
        prototypes = np.ascontiguousarray(pool[np.random.default_rng(init_seed).choice(pool.shape[0], size=N_PROTOTYPES,
                                                                                      replace=False)])
        updates = stream.shape[0] if limit is None else min(int(limit), stream.shape[0])
        rates = np.ascontiguousarray(geometric_schedule(0.08, 0.01, stream.shape[0]))
        t2 = time.perf_counter()
        if impl == "numpy" and data == "synthetic-large":  # the submitted streams (engine.candidate_seed)
            seed = data_seed + 2000 + (0 if spec["method"] == "ng" else 1)
        else:
            seed = data_seed + 2000 + engine.stream_id(spec["method"], spec["tau"])
        if impl == "numba":
            q, implementation = engine.numba_parameters(spec, N_PROTOTYPES, cut=cut)
            cand, dist, top_d, top_i = nb.buffers(N_PROTOTYPES, max(int(q["k"]), 1))
            nb.seed_numba(seed % 2**32)
            nb.learn_segment(prototypes, stream, rates, 0, updates, q["code"], q["p"], q["first"], q["ratio"], q["k"],
                             cand, dist, top_d, top_i)
        else:
            method, top_k = lean_method(spec, cut)
            implementation = f"numpy lean {method}" + (f" K={top_k}" if top_k is not None else "")
            rng = np.random.default_rng(seed)
            for t in range(updates):
                online_step_lean(prototypes, stream[t], float(rates[t]), lam, method, rng, tau=spec["tau"],
                                 top_k=top_k)
        t3 = time.perf_counter()
        metrics = engine.evaluate_fast(evaluation, prototypes, (lam,))
        t4 = time.perf_counter()
        writer.write({"stage": "e7", "attempt": attempt, "process": process, "dataset": data, "seed": 0,
                      "execution_position": position, "label": label, "engine": impl, "method": spec["method"],
                      "tau": spec["tau"], "cut": cut, "implementation": implementation, "updates": updates,
                      "dimension": int(stream.shape[1]), "prepare_seconds": t1 - t0, "initialize_seconds": t2 - t1,
                      "learn_seconds": t3 - t2, "evaluate_seconds": t4 - t3, "total_seconds": t4 - t0,
                      "compile_seconds": compile_seconds, "final_ng_objective": metrics[f"J{lam:g}"],
                      "final_quantization_error": metrics["qe"], "processor": winperf.current_processor()})
        print(f"e7 p{process} {data} {impl} {label}: total {t4 - t0:.2f} s (learning {t3 - t2:.2f} s)", flush=True)
        del stream, pool, evaluation


STAGES = {"n1a": stage_n1a, "n1b": stage_n1b, "n1c": stage_n1c, "n2a": stage_n2a, "n2b": stage_n2b,
          "n2c": stage_n2c, "n1a_batch": stage_n1a_batch, "n1b_batch": stage_n1b_batch,
          # night 2
          "n2a_cut": partial(stage_n2a, configs=partial(cut_configurations, impl="numba"), name="n2a_cut"),
          "n2b_cut": partial(stage_n2b, configs=partial(cut_configurations, impl="numba"), name="n2b_cut"),
          "n1a_batch_cut": partial(stage_n1a_batch, configs=partial(cut_configurations, impl="lean"),
                                   name="n1a_batch_cut"),
          "n1b_batch_cut": partial(stage_n1b_batch, configs=partial(cut_configurations, impl="lean"),
                                   name="n1b_batch_cut"),
          "n2d": partial(digits_learning, engine_name="numba"),
          "n1d": partial(digits_learning, engine_name="numpy"),
          "e7": stage_e7,
          # after night 2 (2026-12-12): the Numba fixed-state stages with untimed updates after each restore
          "n2a_warm": partial(stage_n2a, warm=NUMBA_WARM_UPDATES, name="n2a_warm"),
          "n2b_warm": partial(stage_n2b, warm=NUMBA_WARM_UPDATES, name="n2b_warm"),
          "n2a_cut_warm": partial(stage_n2a, configs=partial(cut_configurations, impl="numba"),
                                  warm=NUMBA_WARM_UPDATES, name="n2a_cut_warm"),
          "n2b_cut_warm": partial(stage_n2b, configs=partial(cut_configurations, impl="numba"),
                                  warm=NUMBA_WARM_UPDATES, name="n2b_cut_warm"),
          # after the E3 time to target (2026-12-12): Sub-NG and Scaled Sub-NG with the precision cut
          "n2a_subcut_warm": partial(stage_n2a, configs=partial(subcut_configurations, impl="numba"),
                                     warm=NUMBA_WARM_UPDATES, name="n2a_subcut_warm"),
          "n2b_subcut_warm": partial(stage_n2b, configs=partial(subcut_configurations, impl="numba"),
                                     warm=NUMBA_WARM_UPDATES, name="n2b_subcut_warm"),
          "n1a_batch_subcut": partial(stage_n1a_batch, configs=partial(subcut_configurations, impl="lean"),
                                      name="n1a_batch_subcut"),
          "n1b_batch_subcut": partial(stage_n1b_batch, configs=partial(subcut_configurations, impl="lean"),
                                      name="n1b_batch_subcut")}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=tuple(STAGES))
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--process", type=int, required=True)
    parser.add_argument("--scale", choices=tuple(SCALES), default="full")
    parser.add_argument("--processor", type=int, default=8)
    parser.add_argument("--mode", choices=("flush", "default"), default="flush")
    args = parser.parse_args()
    run_dir = Path(args.run_dir)
    attempt = uuid.uuid4().hex[:12]
    winperf.no_power_throttling()
    winperf.pin(args.processor)
    record = {"stage": args.stage, "process": args.process, "attempt": attempt, "scale": args.scale,
              "status": "running", "started": datetime.now().astimezone().isoformat(),
              "processor_requested": args.processor}
    with threadpool_limits(limits=1):
        record["mode"] = fpmode.record(args.mode == "flush")
        check = SpeedCheck()
        check.measure()  # warm-up of the check itself
        record["speed_first"] = check.measure()
        with JsonlWriter(run_dir / f"raw_{args.stage}.jsonl") as writer:
            STAGES[args.stage](writer, args.process, SCALES[args.scale], attempt)
        record["speed_last"] = check.measure()
        record["probe_after"] = fpmode.probe()
    record["processor_after"] = winperf.current_processor()
    record["finished"] = datetime.now().astimezone().isoformat()
    record["status"] = "done"
    with JsonlWriter(run_dir / "processes.jsonl") as writer:
        writer.write(record)
    print(f"{args.stage} p{args.process} done: speed {record['speed_first']['median_us']:.1f} -> "
          f"{record['speed_last']['median_us']:.1f} us per update", flush=True)


if __name__ == "__main__":
    main()
