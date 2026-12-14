"""Exact NG, IPW-ODKM, and BPM-NG on the synthetic mixture of the paper, with the code of the experiments.

One seed of the C=32 online protocol (Section 5.3 of the paper): 12,000 inputs from a mixture of eight Gaussian
components in eight dimensions, 32 prototypes, neighborhood scale lambda = 8, and a learning rate that decays
geometrically from 0.08 to 0.01.  All methods share the inputs, the initial prototypes, and the schedule.
The updates lower the NG objective at this scale (the last line gives its value at the initial prototypes); the
quantization error is a second measure of the paper and is not the quantity that the updates minimize.

    python example.py
"""
from __future__ import annotations

import numpy as np

from experiments import estimators, learning

UPDATES = 12_000
NEIGHBORHOOD_SCALE = 8.0


def main() -> None:
    dataset = learning.load_experiment_dataset("synthetic", seed=0, n_updates=UPDATES)
    initial = learning.initialize_prototypes(dataset, np.random.default_rng(1))
    rates = learning.geometric_schedule(0.08, 0.01, UPDATES)
    checkpoints = np.array([0, UPDATES])
    keep = estimators.retention_probability(NEIGHBORHOOD_SCALE)
    print(f"C = {dataset.n_prototypes}, d = {dataset.stream.shape[1]}, lambda = {NEIGHBORHOOD_SCALE:g}, "
          f"p_keep = {keep:.4f}")
    print(f"{'method':<18}{'distances/update':>18}{'NG objective':>14}{'quantization error':>20}")
    for label, method, tau in (("Exact NG", "ng", None), ("IPW-ODKM", "ipw_odkm", None),
                               ("BPM-NG, tau=0.10", "bpm", 0.10), ("BPM-NG, tau=0.25", "bpm", 0.25),
                               ("BPM-NG, tau=0.50", "bpm", 0.50)):
        trajectory, summary = learning.train(method, dataset, initial, rates, NEIGHBORHOOD_SCALE, checkpoints,
                                             np.random.default_rng(2), tau=tau)
        final = trajectory[-1]
        print(f"{label:<18}{summary['mean_distance_evaluations']:>18.2f}{final['ng_objective']:>14.4f}"
              f"{final['quantization_error']:>20.4f}")
    start = learning.evaluate(dataset.evaluation, dataset.labels, initial, NEIGHBORHOOD_SCALE)
    print(f"{'(initial)':<18}{'':>18}{start['ng_objective']:>14.4f}{start['quantization_error']:>20.4f}")


if __name__ == "__main__":
    main()
