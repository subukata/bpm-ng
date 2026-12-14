"""Diagnose the gap between the Numba fixed-state per-update times on digits70k and the n2d learning runs.

Night 2 (20261212_111634_night2_full): on digits70k (C=2048, d=784) the fixed-state times of n2b_cut, measured with
child.numba_fixed_block at the batch of child.numba_batch (32 updates per sample), exceed the per-update times of the
n2d learning runs (5,250 updates per timed segment) by 6-44 %.  Here the same block (same state, inputs from the
training part, configurations taking turns, the state restored outside the time) runs with the batches and untimed
warm-up updates of PLAN for IPW-ODKM, BPM-NG tau=0.1 [cut] and exact NG [cut] (K=294), and the medians are compared
with the n2d per-update times.  Logical processor 8, power throttling off, FTZ/DAZ on, as the timing processes.

Usage: python -X utf8 experiments/rev1/timing/diagnose_numba_batch.py <repository root> <output directory>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])

from experiments.rev1.timing import child  # noqa: E402  (sets the single-thread environment on import)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

LEARNING = Path(sys.argv[1]) / "experiments/rev1/timing/results/20261212_111634_night2_full/summary_n2d.csv"
# (batch, timed samples, untimed updates after each restore).  First run (results 20261212_diagnose_numba_batch,
# warm 0 only): fixed / learning at batch 32, 128, 512, 2048 = IPW-ODKM 1.565, 1.199, 1.102, 1.002; BPM-NG tau=0.1
# [cut] 1.326, 1.109, 1.066, 0.999; exact NG [cut] 1.137, 1.095, 1.103, 1.033.  Second run: the warm variants.
PLAN = [(32, 32, 0), (32, 32, 64), (128, 16, 64), (2048, 2, 0)]
LEARNING_LABEL = {"IPW-ODKM": "IPW-ODKM", "BPM-NG tau=0.1 [cut]": "BPM-NG tau=0.1 [cut]",
                  "Truncated NG K=294": "Exact NG [cut]"}


def main() -> None:
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    child.winperf.no_power_throttling()
    child.winperf.pin(8)
    learning = pd.read_csv(LEARNING).set_index("label").us_per_update
    rows = []
    with threadpool_limits(limits=1):
        mode = child.fpmode.record(True)
        child.nb.compile_all()
        index = list(child.real_data.LARGE).index("digits70k")
        part = child.real_data.split("digits70k", 0)
        rng = np.random.default_rng(child.MASTER_SEED + 7000 + index)
        base = np.ascontiguousarray(part.train[rng.choice(part.train.shape[0], size=child.N_PROTOTYPES,
                                                          replace=False)])
        cfgs = [c for c in child.cut_configurations(child.NEIGHBORHOOD_SCALE, child.N_PROTOTYPES, "numba")
                if c["label"] in LEARNING_LABEL]
        for batch, reps, warm in PLAN:
            inputs = np.ascontiguousarray(part.train[rng.choice(part.train.shape[0],
                                                                size=(child.WARMUP_FIXED + reps) * (warm + batch),
                                                                replace=False)])
            result = child.numba_fixed_block(cfgs, base, inputs, child.NEIGHBORHOOD_SCALE, reps, batch,
                                             child.MASTER_SEED + 8000 + 100000 * index,
                                             np.random.default_rng(child.MASTER_SEED + 9000 + index), warm)
            for r in result:
                learn = float(learning[LEARNING_LABEL[r["label"]]])
                row = {"batch": batch, "samples": reps, "warm": warm, "label": r["label"],
                       "median_us": r["median_us"], "learning_us": learn,
                       "fixed_over_learning": r["median_us"] / learn, "processor": child.winperf.current_processor()}
                rows.append(row)
                print(f"batch {batch:5d} warm {warm:3d}  {r['label']:22s} {r['median_us']:9.2f} us  "
                      f"learning {learn:9.2f} us  ratio {row['fixed_over_learning']:.3f}", flush=True)
    (out / "diagnose.json").write_text(json.dumps({"mode": mode, "rows": rows}, indent=1, default=str),
                                       encoding="utf-8")


if __name__ == "__main__":
    main()
