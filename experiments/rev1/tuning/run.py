"""Learning-rate tuning (experiments/PLAN.md, section 3.2, D6 and E3).

Stages:
  d6      tuner pre-comparison: Optuna's TPE and ubukit's TPE, 40 trials each, tuner seeds 0-4, on the C=2048 synthetic
          problem for exact NG and BPM-NG tau=0.1 (validation seeds 5000, 5001).  Rule (fixed before the run): for
          each method, the median over the tuner seeds of the best value; a tuner is adopted if its median is lower
          for both methods; otherwise Optuna (citable) is used
  e3tune  E3: every method of suite.e3_methods tuned with the adopted tuner (--tuner), 40 trials, tuner seed 0, on the
          C=2048 synthetic problem and the six large real data sets (one pass over the training part)
  e3eval  E3: the tuned schedules (best trial of --tune-run) evaluated on seeds 0-31, checkpoints every 500 updates
          (the objective along the run); the synthetic problem also at lambda_eff (E12)
  e3tune_add, e3eval_add  (2026-12-12, the author's decision) BPM-NG tau = 0.25 on the six real data sets, tuned and
          evaluated as in e3tune and e3eval (the synthetic problem has it already as the E12 arm), so that every E3
          problem has BPM-NG at tau = 0.1 and 0.25.  It replaces the arm "BPM-NG at the tau chosen by T7", dropped
          with the target of T7(b).  e3eval_add takes --tune-run <run-id of e3tune_add>
  e3tune_wide, e3eval_wide  (2026-12-12, the author's decision) every E3 method on birch1, birch2 and the synthetic
          problem tuned again with a wider search range (eta0 in [1e-4, 10], eta_end/eta0 in [1e-4, 1]) and evaluated
          as in e3eval: on these problems some tuned values lay at the ends of the first range (eta0 up to 1.97 of 2;
          Scaled Sub-NG tau = 0.1 at eta0 = 0.001).  Every method of a problem has the same range.  e3eval_wide takes
          --tune-run <run-id of e3tune_wide>
Engine: numba (methods_numba; exact NG and BPM-NG with the precision cut).
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.tuning.run --stage d6
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

from pathlib import Path

from experiments.rev1 import engine, suite
from experiments.rev1.common import read_jsonl

THEME = Path(__file__).resolve().parent
STAGES = ("d6", "e3tune", "e3eval", "e3tune_add", "e3eval_add", "e3tune_wide", "e3eval_wide")
N_TRIALS = 40
TUNE_FUNCTION = "experiments.rev1.tuning.tune:tune_unit"
WIDE = {"low": {"eta0": 1e-4, "ratio": 1e-4}, "high": {"eta0": 10.0, "ratio": 1.0}}
WIDE_PROBLEMS = ("synthetic-large", "birch1", "birch2")


def added_methods(name: str) -> list[dict]:
    """The arm of e3tune_add and e3eval_add: BPM-NG tau = 0.25 on the real data sets."""
    return [] if name == "synthetic-large" else [engine.trial("bpm", tau=0.25)]


def conditions(scale: str) -> list[tuple[str, dict, int, int]]:
    """(name, problem without seed, updates, dimension)."""
    out = [("synthetic-large", {"family": "large"}, 12000, 32)]
    out += [(name, {"family": "real", "name": name}, suite.UPDATES[name], suite.DIMENSIONS[name])
            for name in suite.large_problems()]
    return out


def units(stage: str, scale: str, tuner: str | None, tune_run: str | None) -> list[dict]:
    smoke = scale == "smoke"
    n_trials = 4 if smoke else N_TRIALS
    short = 2000 if smoke else None
    if stage == "d6":
        out = []
        for name in ("optuna", "ubukit"):
            for tuner_seed in range(1 if smoke else 5):
                for spec in (engine.trial("ng"), engine.trial("bpm", tau=0.1)):
                    out.append({"key": f"d6/{name}/t{tuner_seed}/{spec['label']}", "function": TUNE_FUNCTION,
                                "engine": "numba", "problem": {"family": "large"},
                                "validation_seeds": list(suite.VALIDATION_SEEDS), "trial": spec, "tuner": name,
                                "tuner_seed": tuner_seed, "n_trials": n_trials, "updates": short,
                                "cost": n_trials * 2 * suite.cost(spec, short or 12000, 32)})
        return out
    if stage in ("e3tune", "e3tune_add", "e3tune_wide"):
        if tuner not in ("optuna", "ubukit"):
            raise SystemExit("--tuner optuna|ubukit is required (the tuner adopted by d6)")
        out = []
        wide = stage == "e3tune_wide"
        for name, problem, updates, dimension in conditions(scale):
            if (wide and name not in WIDE_PROBLEMS) or (smoke and name not in ("synthetic-large", "birch1" if wide
                                                                               else "worms_64")):
                continue
            methods = {"e3tune": suite.e3_methods(name == "synthetic-large"), "e3tune_add": added_methods(name),
                       "e3tune_wide": suite.e3_methods(name == "synthetic-large") + added_methods(name)}[stage]
            for spec in methods:
                out.append({"key": f"{stage}/{name}/{spec['label']}", "function": TUNE_FUNCTION, "engine": "numba",
                            "problem": problem, "validation_seeds": list(suite.VALIDATION_SEEDS), "trial": spec,
                            "tuner": tuner, "tuner_seed": 0, "n_trials": n_trials, "updates": short,
                            "cost": n_trials * 2 * suite.cost(spec, short or updates, dimension),
                            **(WIDE if wide else {})})
        return out
    if not tune_run:
        raise SystemExit("--tune-run <run-id of e3tune> is required")
    best: dict[tuple[str, str], dict] = {}
    for row in read_jsonl(THEME / "results" / tune_run / "raw.jsonl"):
        if row.get("kind") == "best":
            name = row["problem"].get("name", "synthetic-large")
            best[(name, row["label"])] = row
    out = []
    seeds = (0, 1) if smoke else suite.EVALUATION_SEEDS
    for name, problem, updates, dimension in conditions(scale):
        specs = []
        for spec in suite.e3_methods(name == "synthetic-large") + added_methods(name):
            tuned = best.get((name, spec["label"]))
            if tuned is None:
                continue
            specs.append({**spec, "schedule": tuned["schedule"], "tuned_value": tuned["value"],
                          **({"updates": short} if short else {})})
        if not specs:
            continue
        length = short or updates
        lams = [engine.LAMBDA, suite.LAMBDA_EFF] if name == "synthetic-large" else [engine.LAMBDA]
        for seed in seeds:
            out.append({"key": f"{stage}/{name}/s{seed}", "function": "experiments.rev1.engine:trials_unit",
                        "engine": "numba", "problem": {**problem, "seed": seed}, "trials": specs, "every": 500,
                        "checkpoints": [0, length], "lams": lams,
                        "cost": sum(suite.cost(s, length, dimension) for s in specs) + length / 500 * 0.05})
    return out


def main() -> None:
    parser = runner.parser(__doc__, STAGES)
    parser.add_argument("--tuner", choices=("optuna", "ubukit"), help="e3tune: the tuner adopted by d6")
    parser.add_argument("--tune-run", help="e3eval: the run id of the e3tune stage")
    args = parser.parse_args()
    configuration = {"theme": "tuning", "stage": args.stage, "scale": args.scale, "tuner": args.tuner,
                     "tune_run": args.tune_run, "plan": "experiments/PLAN.md 3.2, D6, E3, E12",
                     "search_space": {"eta0": [1e-4, 10.0, "log-uniform"], "ratio": [1e-4, 1.0, "log-uniform"],
                                      "first_trial": {"eta0": 0.08, "ratio": 0.125}} if args.stage.endswith("_wide")
                     else {"eta0": [1e-3, 2.0, "log-uniform"], "ratio": [1e-3, 1.0, "log-uniform"],
                           "first_trial": {"eta0": 0.08, "ratio": 0.125}},
                     "budget": N_TRIALS, "validation_seeds": list(suite.VALIDATION_SEEDS),
                     "objective": "mean final NG objective (lambda=8) of the validation problems; non-finite or "
                                  "above 10x initial counts as 10x initial",
                     "d6_rule": "per method, median over tuner seeds of the best value; a tuner is adopted if lower "
                                "for both methods, otherwise Optuna"}
    runner.run(units(args.stage, args.scale, args.tuner, args.tune_run), runner.run_directory(THEME, args),
               args.workers, configuration, before_start=engine.warm_up)


if __name__ == "__main__":
    main()
