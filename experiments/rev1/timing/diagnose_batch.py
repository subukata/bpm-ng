"""Choose the batch size of the NumPy stages n1a_batch and n1b_batch: per-update time against the batch size.

At C=2048, d=32, lambda=8, all NumPy configurations of the condition run in the design of n1a_batch
(child.numpy_batch_block: the configurations take turns, `batch` consecutive updates per sample) with batch 32, 128
and 512 and about the same number of timed updates per configuration.  The medians are compared with the per-update
time of the n1c learning runs (one configuration for 12,000 updates without switching), read from the summary of the
night-1 run.  Logical processor 8, power throttling off, FTZ/DAZ on, as the timing processes.  The result
20261211_145334_diagnose_batch was produced while numpy_batch_block warmed up with WARMUP_FIXED (5) samples; it now
uses WARMUP_NUMPY_SAMPLES (2).

Usage: python -X utf8 experiments/rev1/timing/diagnose_batch.py <repository root> <output directory>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])

from experiments.rev1.timing import child  # noqa: E402  (sets the single-thread environment on import)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

LEARNING = Path(sys.argv[1]) / "experiments/rev1/timing/results/20261211_140317_night1_full/summary_n1c.csv"
PLAN = [(32, 30), (128, 8), (512, 2)]  # (batch, timed samples): 960, 1024, 1024 timed updates per configuration


def main() -> None:
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    child.winperf.no_power_throttling()
    child.winperf.pin(8)
    learning = pd.read_csv(LEARNING).set_index(["label", "impl"]).median_runtime_s / 12000 * 1e6
    rows = []
    with threadpool_limits(limits=1):
        mode = child.fpmode.record(True)
        c, d, lam = 2048, 32, 8.0
        state_rng = np.random.default_rng(child.MASTER_SEED + 4000)
        state = child.make_fixed_state(state_rng, c, d, lam)
        base = np.ascontiguousarray(state.prototypes[state_rng.permutation(c)])
        cfgs = child.configurations(lam, c)
        for batch, reps in PLAN:
            inputs = np.random.default_rng(child.MASTER_SEED + 4500).normal(
                size=((child.WARMUP_FIXED + reps) * batch, d))
            for row in child.numpy_batch_block(cfgs, base, inputs, lam, reps, batch, child.MASTER_SEED + 5000,
                                               np.random.default_rng(1)):
                per_update = learning.get((row["label"], row["impl"]), np.nan)
                rows.append({"batch": batch, "samples": reps, "label": row["label"], "impl": row["impl"],
                             "median_us": row["median_us"], "learning_us": per_update,
                             "over_learning": row["median_us"] / per_update})
            print(f"batch {batch} done", flush=True)
        processor = child.winperf.current_processor()
    frame = pd.DataFrame(rows)
    frame.to_csv(out / "diagnose_batch.csv", index=False)
    (out / "diagnose_batch.json").write_text(json.dumps({"mode": mode, "processor_end": processor}, indent=1),
                                            encoding="utf-8")
    summary = frame.groupby("batch").over_learning.describe()[["count", "min", "50%", "max"]]
    print(summary.to_string())
    main_rows = frame[frame.label.isin(["Exact NG", "IPW-ODKM", "BPM-NG tau=0.1", "BPM-NG tau=0.1 [cut]",
                                        "Truncated NG K=15"]) & (frame.impl == "lean")]
    print(main_rows.pivot(index="label", columns="batch", values="over_learning").round(3).to_string())


if __name__ == "__main__":
    main()
