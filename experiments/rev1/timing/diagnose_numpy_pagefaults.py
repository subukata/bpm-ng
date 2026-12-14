"""Page faults per NumPy gather of an m x d candidate matrix, around the size where the NumPy per-update time of BPM-NG
[cut] jumps (T7(a): about 0.95 MiB; experiments/PLAN.md, section 10).  Counts only, no timing, so it can run beside
other work.  Question: does the jump start where the temporaries begin to fault in fresh pages?

Results (2026-12-12, three runs while other work ran; the counts vary between runs): no page faults up to 0.20 MiB;
169 per update at 0.30 MiB, rising with the size (450-631 at 0.80 MiB); at 0.98 MiB 533-623, at 1.00 MiB 772-774 (a
step), 926-928 at 1.20 MiB.  The faults start near 0.25 MiB, well below the jump of the time (between 0.91 and 0.97
MiB at lambda = 2), and the step at 1.00 MiB lies above it.  The cause of the jump is not established.
Usage: python -X utf8 experiments/rev1/timing/diagnose_numpy_pagefaults.py
"""
import numpy as np
import psutil

SIZES_MIB = (0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.94, 0.96, 0.98, 1.00, 1.05, 1.20)


def main() -> None:
    process = psutil.Process()
    rng = np.random.default_rng(0)
    n_prototypes, d = 8192, 128
    prototypes = rng.normal(size=(n_prototypes, d))
    x = rng.normal(size=d)
    for mib in SIZES_MIB:
        m = int(mib * 2**20 / (8 * d))
        candidates = np.sort(rng.choice(n_prototypes, size=m, replace=False))
        for _ in range(5):
            ((x - prototypes[candidates]) ** 2).sum(1)
        before = process.memory_info().num_page_faults
        for _ in range(200):
            ((x - prototypes[candidates]) ** 2).sum(1)
        after = process.memory_info().num_page_faults
        print(f"{mib:.2f} MiB ({m * d * 8} bytes): {(after - before) / 200:.1f} page faults per update")


if __name__ == "__main__":
    main()
