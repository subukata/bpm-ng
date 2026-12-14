"""Validate BPM-NG MSE, endpoints, and Rao-Blackwell decomposition."""

from __future__ import annotations

import numpy as np
import pandas as pd

from experiments.artifacts import experiment_dir, metadata, save_json
from experiments.config import (
    FIXED_C,
    FIXED_D,
    FIXED_LAMBDA,
    MASTER_SEED,
    MSE_DRAWS,
    MSE_STATES,
    TAU_GRID,
)
from experiments.estimators import (
    bpm_trials,
    candidate_probability,
    make_fixed_state,
    theoretical_bpm_mse,
)


def main() -> None:
    frames: list[pd.DataFrame] = []
    for state_id in range(MSE_STATES):
        rng = np.random.default_rng(MASTER_SEED + 2000 + state_id)
        state = make_fixed_state(rng, FIXED_C, FIXED_D, FIXED_LAMBDA)
        ipw_theory = theoretical_bpm_mse(state, 0.0)
        for tau in TAU_GRID:
            trials = bpm_trials(
                state,
                float(tau),
                MSE_DRAWS,
                rng,
                sample_second_stage=True,
            )
            frames.append(
                pd.DataFrame(
                    {
                        "state": state_id,
                        "draw": np.arange(MSE_DRAWS),
                        "tau": tau,
                        "expected_candidates": FIXED_C
                        * candidate_probability(FIXED_LAMBDA, float(tau)),
                        "theoretical_mse": theoretical_bpm_mse(
                            state, float(tau)
                        ),
                        "theoretical_ipw_mse": ipw_theory,
                        **trials,
                    }
                )
            )
    output = experiment_dir("conditional_mse")
    raw = pd.concat(frames, ignore_index=True)
    raw.to_csv(output / "raw.csv", index=False)
    save_json(
        metadata(
            {
                "claims": [
                    "BPM-NG empirical MSE matches the closed form.",
                    "MSE decreases from IPW-ODKM at tau=0 to zero at tau=1.",
                    "IPW MSE equals residual BPM MSE plus removed MSE.",
                ],
                "statistical_unit": "paired candidate-set draw within state",
                "n_states": MSE_STATES,
                "draws_per_state_tau": MSE_DRAWS,
                "tau": TAU_GRID.tolist(),
                "n_prototypes": FIXED_C,
                "dimension": FIXED_D,
                "neighborhood_scale": FIXED_LAMBDA,
                "master_seed": MASTER_SEED,
            }
        ),
        output / "metadata.json",
    )
    print(f"conditional_mse: {len(raw)} rows")


if __name__ == "__main__":
    main()
