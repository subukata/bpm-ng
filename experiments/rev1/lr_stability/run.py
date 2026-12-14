"""E5: learning rates around the bound of T1 (experiments/PLAN.md, E5).

eta0 = kappa * b with kappa in {0.25, 0.5, 1, 1.5, 1.9, 2.5, 4} and eta_end = eta0 / 8 (the submitted decay ratio);
b is the bound of each method's convex update (T1): p_cand(tau) for BPM-NG and Scaled Sub-NG, p_keep for IPW-ODKM,
1 for exact NG, Sub-NG and the truncation.  Methods: IPW-ODKM, BPM-NG tau=0.1 and 0.25, exact NG, Sub-NG and Scaled
Sub-NG tau=0.25, truncation K=15.  Problems: the submitted C=32 synthetic and Digits and the C=2048 synthetic, seeds
0-7, checkpoints every 250 updates, NumPy engine (the submitted problems and streams).
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.lr_stability.run --stage e5
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.estimators import candidate_probability, retention_probability
from experiments.rev1 import engine

THEME = Path(__file__).resolve().parent
STAGES = ("e5",)
KAPPAS = (0.25, 0.5, 1.0, 1.5, 1.9, 2.5, 4.0)


def bound(spec: dict) -> float:
    if spec["method"] in ("bpm", "scale_corrected_subsampled_ng"):
        return candidate_probability(engine.LAMBDA, float(spec["tau"]))
    if spec["method"] == "ipw_odkm":
        return retention_probability(engine.LAMBDA)
    return 1.0


def methods() -> list[dict]:
    out = []
    for base in (engine.trial("ipw_odkm"), engine.trial("bpm", tau=0.1), engine.trial("bpm", tau=0.25),
                 engine.trial("ng"), engine.trial("subsampled_ng", tau=0.25),
                 engine.trial("scale_corrected_subsampled_ng", tau=0.25), engine.trial("truncated_ng", top_k=15)):
        b = bound(base)
        for kappa in KAPPAS:
            eta0 = kappa * b
            out.append({**base, "label": f"{base['label']} kappa={kappa:g}", "kappa": kappa, "bound": b,
                        "schedule": {"kind": "geometric", "eta0": eta0, "eta_end": eta0 / 8.0}})
    return out


def units(stage: str, scale: str) -> list[dict]:
    seeds = (0,) if scale == "smoke" else tuple(range(8))
    specs = methods()
    problems = [({"family": "online", "name": "synthetic"}, 1.0), ({"family": "online", "name": "digits"}, 1.0),
                ({"family": "large"}, 40.0)]
    return [{"key": f"e5/{problem.get('name', 'synthetic-large')}/s{seed}",
             "function": "experiments.rev1.engine:trials_unit", "engine": "numpy",
             "problem": {**problem, "seed": seed}, "trials": specs, "every": 250, "checkpoints": [0, 12000],
             "lams": [engine.LAMBDA], "cost": cost} for problem, cost in problems for seed in seeds]


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "lr_stability", "stage": args.stage, "scale": args.scale, "plan": "experiments/PLAN.md E5",
                     "kappas": list(KAPPAS), "decay_ratio": 8.0, "probabilities": engine.check_probabilities()}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
