"""Diagnose why the NumPy single-update times of n1a exceed the per-update times of the n1c learning runs.

At C=2048, d=32, lambda=8 (the n1c setting), lean implementation, five methods, on logical processor 8 with power
throttling off and FTZ/DAZ on (as the timing processes of experiments/rev1/timing/child.py):
  interleaved  the n1a design: all configurations of the condition, one update each per repetition in a random
               order, every configuration on its own copy of the state, fixed x
  consecutive  one configuration alone, fixed x
  stream       one configuration alone, a fresh input N(0, I) at every update
  learning     the n1c data and initial prototypes of seed 0, 256 warm-up updates, then 12,000 updates timed one by
               one (the timed call of learning.train), garbage collection off, no evaluations
Median and mean of the single-update times are recorded for each.  Run on 2026-12-11 after the night-1 run
(results/20261211_144726_diagnose_n1a); it led to the stages n1a_batch and n1b_batch of child.py.

Usage: python -X utf8 experiments/rev1/timing/diagnose_n1a.py <repository root> <output json>
"""
import gc
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])

from experiments.rev1.timing import child  # noqa: E402  (sets the single-thread environment on import)

import numpy as np  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

MAIN = ["Exact NG", "IPW-ODKM", "BPM-NG tau=0.1", "BPM-NG tau=0.1 [cut]", "Truncated NG K=15"]
REPS = 2000


def stats(times_ns) -> dict:
    t = np.asarray(times_ns, dtype=float) / 1e3
    return {"median_us": float(np.median(t)), "mean_us": float(t.mean()), "n": int(t.size)}


def main() -> None:
    out = Path(sys.argv[2])
    child.winperf.no_power_throttling()
    child.winperf.pin(8)
    with threadpool_limits(limits=1):
        result = {"mode": child.fpmode.record(True), "processor_start": child.winperf.current_processor()}
        c, d, lam = 2048, 32, 8.0
        state_rng = np.random.default_rng(child.MASTER_SEED + 4000)
        state = child.make_fixed_state(state_rng, c, d, lam)
        base = state.prototypes[state_rng.permutation(c)]
        cfgs = child.configurations(lam, c)
        by_label = {cfg["label"]: cfg for cfg in cfgs}
        fixed_x = state.x[None, :]
        inputs = np.random.default_rng(77).standard_normal((child.WARMUP_FIXED + REPS, d))

        rows = child.fixed_state_block(cfgs, base, fixed_x, lam, 80, child.MASTER_SEED + 5000,
                                       np.random.default_rng(1))
        result["interleaved"] = {row["label"]: stats(row["times_ns"]) for row in rows if row["label"] in MAIN}
        result["consecutive"], result["stream"], result["learning"] = {}, {}, {}
        for label in MAIN:
            row = child.fixed_state_block([by_label[label]], base, fixed_x, lam, REPS, child.MASTER_SEED + 5000,
                                          np.random.default_rng(1))[0]
            result["consecutive"][label] = stats(row["times_ns"])
            row = child.fixed_state_block([by_label[label]], base, inputs, lam, REPS, child.MASTER_SEED + 5000,
                                          np.random.default_rng(1))[0]
            result["stream"][label] = stats(row["times_ns"])

        rates = child.geometric_schedule(0.08, 0.01, 12000)
        data_seed = child.MASTER_SEED + 30000
        dataset = child.make_dataset(data_seed)
        indices = np.random.default_rng(data_seed + 1000).choice(dataset.initial_pool.shape[0],
                                                                 size=child.N_PROTOTYPES, replace=False)
        initial = dataset.initial_pool[indices].copy()
        for label in MAIN:
            cfg = by_label[label]
            stream = 0 if cfg["method"] == "ng" else 1
            scratch = initial.copy()
            warm_rng = np.random.default_rng(data_seed + 9000 + stream)
            for t in range(child.WARMUP_LEARNING):
                child.online_step_lean(scratch, dataset.stream[t], float(rates[t]), child.NEIGHBORHOOD_SCALE,
                                       cfg["method"], warm_rng, tau=cfg["tau"], top_k=cfg["top_k"])
            prototypes = initial.copy()
            rng = np.random.default_rng(data_seed + 2000 + stream)
            times = []
            gc.collect()
            gc.disable()
            try:
                for t in range(rates.size):
                    start = child.perf_counter_ns()
                    child.online_step_lean(prototypes, dataset.stream[t], float(rates[t]), child.NEIGHBORHOOD_SCALE,
                                           cfg["method"], rng, tau=cfg["tau"], top_k=cfg["top_k"])
                    times.append(child.perf_counter_ns() - start)
            finally:
                gc.enable()
            result["learning"][label] = stats(times)
        result["processor_end"] = child.winperf.current_processor()
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"{'method':24s} {'interleaved':>12s} {'consec med':>11s} {'consec mean':>11s} {'stream med':>11s} "
          f"{'stream mean':>11s} {'learn med':>10s} {'learn mean':>10s}")
    for label in MAIN:
        print(f"{label:24s} {result['interleaved'][label]['median_us']:12.1f} "
              f"{result['consecutive'][label]['median_us']:11.1f} {result['consecutive'][label]['mean_us']:11.1f} "
              f"{result['stream'][label]['median_us']:11.1f} {result['stream'][label]['mean_us']:11.1f} "
              f"{result['learning'][label]['median_us']:10.1f} {result['learning'][label]['mean_us']:10.1f}")
    print("processor", result["processor_start"], "->", result["processor_end"])


if __name__ == "__main__":
    main()
