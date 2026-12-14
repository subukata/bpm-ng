"""Verify that the IPW-ODKM sample mean converges to exact NG."""

from __future__ import annotations

import numpy as np

from experiments.artifacts import experiment_dir, metadata, save_frame, save_json
from experiments.config import (
    FIXED_C,
    FIXED_D,
    FIXED_LAMBDA,
    MASTER_SEED,
    MEAN_CHECKPOINTS,
    MEAN_STATES,
)
from experiments.estimators import (
    ipw_mean_path,
    make_fixed_state,
    theoretical_bpm_mse,
)


def main() -> None:
    rows: list[dict[str, float | int]] = []
    for state_id in range(MEAN_STATES):
        rng = np.random.default_rng(MASTER_SEED + 1000 + state_id)
        state = make_fixed_state(rng, FIXED_C, FIXED_D, FIXED_LAMBDA)
        theory = theoretical_bpm_mse(state, 0.0)
        for result in ipw_mean_path(state, MEAN_CHECKPOINTS, rng):
            rows.append(
                {
                    "state": state_id,
                    **result,
                    "theoretical_conditional_mse": theory,
                    "conditional_mse_ratio": (
                        result["estimated_conditional_mse"] / theory
                    ),
                }
            )
    output = experiment_dir("conditional_mean")
    save_frame(rows, output / "raw.csv")
    save_json(
        metadata(
            {
                "claim": "The IPW-ODKM conditional mean equals exact NG.",
                "statistical_unit": "fixed input-prototype state",
                "n_states": MEAN_STATES,
                "n_prototypes": FIXED_C,
                "dimension": FIXED_D,
                "neighborhood_scale": FIXED_LAMBDA,
                "checkpoints": MEAN_CHECKPOINTS.tolist(),
                "master_seed": MASTER_SEED,
            }
        ),
        output / "metadata.json",
    )
    print(f"conditional_mean: {len(rows)} rows")


if __name__ == "__main__":
    main()
