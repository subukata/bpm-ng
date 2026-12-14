"""E6 (and the common-schedule arm of E12): the submitted experiments with 32 seeds (experiments/PLAN.md, E6, E12).

Stages:
  online  the submitted C=32 online comparison (synthetic and Digits; the submitted methods plus the truncation K=15,
          25), seeds 0-31, the submitted schedule, NumPy engine: seeds 0-7 reproduce the submitted results bitwise
  large   the submitted C=2048, d=32 comparison (Table 2; the submitted methods with exact NG at lambda_eff, plus
          Sub-NG and Scaled Sub-NG at tau=0.1 and the truncation K=15, 25, 49, 73), seeds 0-31; the NG objective at
          lambda=8 and at lambda_eff=24.666 (E12)
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.seeds32.run --stage online
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.rev1 import engine, suite

THEME = Path(__file__).resolve().parent
STAGES = ("online", "large")
CHECKPOINTS = [0, 500, 1000, 2000, 4000, 8000, 12000]  # the submitted checkpoints


def units(stage: str, scale: str) -> list[dict]:
    seeds = (0, 1) if scale == "smoke" else suite.EVALUATION_SEEDS
    common = {"function": "experiments.rev1.engine:trials_unit", "engine": "numpy", "checkpoints": CHECKPOINTS}
    if stage == "online":
        methods = suite.online_methods()
        return [{**common, "key": f"online/{name}/s{seed}", "problem": {"family": "online", "name": name, "seed": seed},
                 "trials": methods, "lams": [engine.LAMBDA], "cost": 1.0}
                for name in ("synthetic", "digits") for seed in seeds]
    methods = suite.large_methods()
    return [{**common, "key": f"large/s{seed}", "problem": {"family": "large", "seed": seed}, "trials": methods,
             "lams": [engine.LAMBDA, suite.LAMBDA_EFF], "cost": 30.0} for seed in seeds]


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "seeds32", "stage": args.stage, "scale": args.scale, "plan": "experiments/PLAN.md E6, E12",
                     "schedule": engine.SUBMITTED_SCHEDULE, "lambda": engine.LAMBDA, "lambda_eff": suite.LAMBDA_EFF,
                     "probabilities": engine.check_probabilities()}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
