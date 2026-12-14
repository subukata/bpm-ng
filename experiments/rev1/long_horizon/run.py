"""E10 (and the long-run arm of E12): long horizons, initial values and learning-rate schedules (experiments/PLAN.md,
E10, E12).

The large synthetic generator with 120,000 inputs (ten times the submitted run), C=2048, d=32.  Initial prototypes:
pool (drawn from training points, as submitted), kmeans++ (scikit-learn's seeding on the same pool), box (uniform in the
pool's bounding box).  Schedules (rule fixed before the run: the same start and the same final rate as the stretched
submitted schedule): geometric 0.08 -> 0.01; eta0 / (1 + t / t0) with eta0 = 0.08 and t0 = 120,000 / 7 (rate 0.01 at
the end); constant 0.01.  Methods: exact NG (the reference, first), BPM-NG tau in {0, 0.1, 0.25}, Sub-NG and Scaled
Sub-NG tau = 0.25, truncation K = 49 (Choy and Siu's r = 6), exact NG at lambda_eff (E12).  Seeds 0-7, numba engine;
checkpoints every 5,000 updates with the NG objective at lambda = 8 and lambda_eff, the quantization error and the
largest prototype norm; the matched distance to exact NG (Eq. (48)) every 20,000 updates.  Hypothesis H1 (E12): in
the long run exact NG and BPM-NG are below Scaled Sub-NG in the lambda = 8 objective.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.long_horizon.run --stage e10
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.rev1 import engine, suite

THEME = Path(__file__).resolve().parent
STAGES = ("e10",)
UPDATES = 120_000
SCHEDULES = {
    "geometric": {"kind": "geometric", "eta0": 0.08, "eta_end": 0.01},
    "inverse": {"kind": "inverse", "eta0": 0.08, "t0": UPDATES / 7.0},
    "constant": {"kind": "constant", "eta": 0.01},
}
INITS = ("pool", "kmeans++", "box")


def methods() -> list[dict]:
    return [engine.trial("ng"), engine.trial("bpm", tau=0.0), engine.trial("bpm", tau=0.1),
            engine.trial("bpm", tau=0.25), engine.trial("subsampled_ng", tau=0.25),
            engine.trial("scale_corrected_subsampled_ng", tau=0.25), engine.trial("truncated_ng", top_k=49),
            engine.trial("ng", lam=suite.LAMBDA_EFF, label="Exact NG lambda_eff")]


def units(stage: str, scale: str) -> list[dict]:
    smoke = scale == "smoke"
    updates = 10_000 if smoke else UPDATES
    every = updates // 24
    match_every = updates // 6
    seeds = (0,) if smoke else tuple(range(8))
    out = []
    for seed in seeds:
        for init in INITS:
            for name, schedule in SCHEDULES.items():
                schedule = dict(schedule)
                if schedule["kind"] == "inverse":
                    schedule["t0"] = updates / 7.0
                specs = [{**spec, "init": init, "schedule": schedule} for spec in methods()]
                out.append({"key": f"e10/s{seed}/{init}/{name}", "function": "experiments.rev1.engine:trials_unit",
                            "engine": "numba", "problem": {"family": "long", "updates": updates, "seed": seed},
                            "trials": specs, "every": every, "checkpoints": [0, updates],
                            "match_at": list(range(match_every, updates + 1, match_every)), "reference": "Exact NG",
                            "lams": [engine.LAMBDA, suite.LAMBDA_EFF],
                            "cost": sum(suite.cost(s, updates, 32) for s in specs) + 6 * 8 * 0.5})
    return out


def main() -> None:
    args = runner.parser(__doc__, STAGES).parse_args()
    configuration = {"theme": "long_horizon", "stage": args.stage, "scale": args.scale,
                     "plan": "experiments/PLAN.md E10, E12", "updates": UPDATES, "schedules": SCHEDULES,
                     "inits": list(INITS), "lambda_eff": suite.LAMBDA_EFF}
    runner.run(units(args.stage, args.scale), runner.run_directory(THEME, args), args.workers, configuration,
               before_start=engine.warm_up)


if __name__ == "__main__":
    main()
