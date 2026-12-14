"""E2: real data (experiments/PLAN.md, section 2.2 and E2).  The theme folder is realdata/ because rev1/real_data.py is
the loader.

Stages:
  e2a  C=32: the eight uci data sets, 12,000 updates (concatenated permutations of the training part, as the
       submitted Digits), BPM-NG, Sub-NG and Scaled Sub-NG at tau in {0, 0.25, 0.5, 0.75, 1} and the truncation K=15,
       25 (suite.c32_methods), seeds 0-31, the submitted schedule, NumPy engine.  Digits is in seeds32 (online)
  e2b  C=2048: the six data sets with at least 50,000 objects, one pass over the training part, exact NG, BPM-NG at
       tau in {0, 0.05, 0.1, 0.25, 0.5, 1}, Sub-NG and Scaled Sub-NG at tau 0.1 and 0.25, the truncation K=15, 25,
       49, 73 (suite.e2b_methods), seeds 0-31, the submitted schedule, numba engine; checkpoints every tenth of the pass
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.realdata.run --stage e2a
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.rev1 import engine, real_data, suite

THEME = Path(__file__).resolve().parent
STAGES = ("e2a", "e2b")


def units(stage: str, scale: str) -> list[dict]:
    smoke = scale == "smoke"
    seeds = (0,) if smoke else suite.EVALUATION_SEEDS
    if stage == "e2a":
        names = real_data.UCI[:2] if smoke else real_data.UCI
        return [{"key": f"e2a/{name}/s{seed}", "function": "experiments.rev1.engine:trials_unit", "engine": "numpy",
                 "problem": {"family": "uci", "name": name, "seed": seed}, "trials": suite.c32_methods(),
                 "checkpoints": [0, 500, 1000, 2000, 4000, 8000, 12000], "lams": [engine.LAMBDA], "cost": 1.0}
                for name in names for seed in seeds]
    out = []
    for name in suite.large_problems():
        updates = 3000 if smoke else suite.UPDATES[name]
        specs = [{**spec, **({"updates": updates} if smoke else {})} for spec in suite.e2b_methods()]
        every = updates // 10
        for seed in seeds:
            out.append({"key": f"e2b/{name}/s{seed}", "function": "experiments.rev1.engine:trials_unit",
                        "engine": "numba", "problem": suite.real_problem(name, seed), "trials": specs,
                        "every": every, "checkpoints": [0, updates], "lams": [engine.LAMBDA],
                        "cost": sum(suite.cost(s, updates, suite.DIMENSIONS[name]) for s in specs)})
    return out


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "realdata", "stage": args.stage, "scale": args.scale, "plan": "experiments/PLAN.md E2",
                     "schedule": engine.SUBMITTED_SCHEDULE, "lambda": engine.LAMBDA,
                     "collection": f"clustering-data-v1 {real_data.VERSION}", "updates": suite.UPDATES,
                     "evaluation_points": engine.EVALUATION_LIMIT}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
