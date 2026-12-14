"""E8: more complex distributions (experiments/PLAN.md, section 2.1 and E8).

The C=32 synthetic generator (8 components, sigma = 0.6) with one factor changed at a time from the base (centre norm
4, equal weights, no noise, d = 8): centre norm 1 and 2 (overlap); mixing weights proportional to k^-alpha, alpha = 1
and 2 (imbalance); a fraction 0.1 and 0.3 of the points replaced by uniform noise in the box of the centres +- 3 sigma;
d = 32 and 128.  Methods as E2a (suite.c32_methods; BPM-NG at tau = 1 is exact NG, the reference of the matched
distance), seeds 0-31, the submitted schedule, NumPy engine.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.distributions.run --stage e8
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.rev1 import engine, suite

THEME = Path(__file__).resolve().parent
STAGES = ("e8",)
CONDITIONS = (
    ("base", 4.0, 0.0, 0.0, 8),
    ("norm1", 1.0, 0.0, 0.0, 8),
    ("norm2", 2.0, 0.0, 0.0, 8),
    ("alpha1", 4.0, 1.0, 0.0, 8),
    ("alpha2", 4.0, 2.0, 0.0, 8),
    ("noise0.1", 4.0, 0.0, 0.1, 8),
    ("noise0.3", 4.0, 0.0, 0.3, 8),
    ("d32", 4.0, 0.0, 0.0, 32),
    ("d128", 4.0, 0.0, 0.0, 128),
)


def units(stage: str, scale: str) -> list[dict]:
    seeds = (0,) if scale == "smoke" else suite.EVALUATION_SEEDS
    specs = suite.c32_methods()
    out = []
    for index, (name, norm, alpha, noise, dimension) in enumerate(CONDITIONS):
        for seed in seeds:
            out.append({"key": f"e8/{name}/s{seed}", "function": "experiments.rev1.engine:trials_unit",
                        "engine": "numpy",
                        "problem": {"family": "e8", "condition": index, "norm": norm, "alpha": alpha, "noise": noise,
                                    "d": dimension, "seed": seed},
                        "trials": specs, "checkpoints": [0, 500, 1000, 2000, 4000, 8000, 12000],
                        "match_at": [12000], "reference": "BPM-NG tau=1", "lams": [engine.LAMBDA],
                        "cost": 1.0 + dimension / 32})
    return out


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "distributions", "stage": args.stage, "scale": args.scale,
                     "plan": "experiments/PLAN.md E8", "conditions": [list(c) for c in CONDITIONS],
                     "schedule": engine.SUBMITTED_SCHEDULE}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
