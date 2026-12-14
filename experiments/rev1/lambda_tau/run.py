"""E4: the interaction of lambda and tau (experiments/PLAN.md, E4).

Problems: the grid C in {256, 2048} x d in {8, 32, 128} of the large synthetic generator (data shared by both C) and
the real data digits70k and worms_64 (C=2048, one pass).  lambda in {2, 4, 8, 16, 32}, BPM-NG at tau in {0, 0.05,
0.1, 0.25, 0.5} and exact NG (tau = 1) at every lambda, seeds 0-7, the submitted schedule, numba engine.  The NG
objective is evaluated at every lambda; the retained reduction R(tau) uses the run's own lambda.  The speed ratio S(tau)
comes from the controlled timing (N2-a, n1a_batch; decision D15) and the relative MSE from the closed form, in the
analysis.  The validation of the T7 rule is a later stage.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.lambda_tau.run --stage e4
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.rev1 import engine, suite

THEME = Path(__file__).resolve().parent
STAGES = ("e4",)
LAMBDAS = (2.0, 4.0, 8.0, 16.0, 32.0)
TAUS = (0.0, 0.05, 0.1, 0.25, 0.5)


def methods(updates: int | None) -> list[dict]:
    out = []
    for lam in LAMBDAS:
        out.append(engine.trial("ng", lam=lam))
        out += [engine.trial("bpm", tau=tau, lam=lam) for tau in TAUS]
    return [{**spec, **({"updates": updates} if updates else {})} for spec in out]


def units(stage: str, scale: str) -> list[dict]:
    smoke = scale == "smoke"
    seeds = (0,) if smoke else tuple(range(8))
    problems = [({"family": "grid", "C": c, "d": d}, 12000, d, c) for c in (256, 2048) for d in (8, 32, 128)]
    problems += [({"family": "real", "name": name}, suite.UPDATES[name], suite.DIMENSIONS[name], 2048)
                 for name in ("digits70k", "worms_64")]
    out = []
    for problem, updates, dimension, n_prototypes in problems:
        length = 2000 if smoke else updates
        specs = methods(2000 if smoke else None)
        name = problem.get("name") or f"C{problem['C']}-d{problem['d']}"
        for seed in seeds:
            out.append({"key": f"e4/{name}/s{seed}", "function": "experiments.rev1.engine:trials_unit",
                        "engine": "numba", "problem": {**problem, "seed": seed}, "trials": specs,
                        "checkpoints": [0, length], "lams": list(LAMBDAS),
                        "cost": sum(suite.cost(s, length, dimension, n_prototypes) for s in specs)})
    return out


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "lambda_tau", "stage": args.stage, "scale": args.scale, "plan": "experiments/PLAN.md E4",
                     "lambdas": list(LAMBDAS), "taus": list(TAUS), "schedule": engine.SUBMITTED_SCHEDULE}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
