"""One learning-rate search (experiments/PLAN.md, section 3.2): a TPE over the geometric schedule of one method.

Search space: eta0 in [1e-3, 2] and eta_end/eta0 in [1e-3, 1], both log-uniform, unless the unit gives "low" and
"high" (e3tune_wide: eta0 in [1e-4, 10], eta_end/eta0 in [1e-4, 1]; 2026-12-12, after tuned values at the ends of the
first range); the submitted schedule (0.08 to 0.01) is the first trial.  Objective: the mean over the validation problems (other seeds, splits and streams than the
evaluation) of the final NG objective at lambda = 8.  A run whose final value is not finite or exceeds 10 times its
initial value counts as 10 times the initial value (the same transformation for both tuners); the raw values and a
divergence flag (not finite, or worse than the initial value) are recorded.  Tuners (decision D6): Optuna's TPE
(multivariate) and ubukit's TPE, each with its default settings and the same budget.
"""
from __future__ import annotations

import math
import time
import warnings

import numpy as np

SUBMITTED = {"eta0": 0.08, "ratio": 0.125}
LOW = {"eta0": 1e-3, "ratio": 1e-3}
HIGH = {"eta0": 2.0, "ratio": 1.0}


def tune_unit(unit: dict) -> list[dict]:
    from experiments.rev1 import engine as E

    problems = [E.cached_problem({**unit["problem"], "seed": seed}) for seed in unit["validation_seeds"]]
    base = dict(unit["trial"])
    if unit.get("updates"):
        base["updates"] = int(unit["updates"])
    records: list[dict] = []

    def objective(params: dict) -> float:
        started = time.perf_counter()
        eta0, ratio = float(params["eta0"]), float(params["ratio"])
        schedule = {"kind": "geometric", "eta0": eta0, "eta_end": eta0 * ratio}
        initials, finals, values, diverged = [], [], [], []
        for problem in problems:
            record, _ = E.run_trial(problem, {**base, "schedule": schedule}, unit["engine"], [], (E.LAMBDA,))
            initial = record["initial"]["J8"]
            final = record["final"]["J8"] if record["final"] else float("nan")
            initials.append(initial)
            finals.append(final)
            diverged.append(bool(record["diverged"] or not math.isfinite(final) or final > initial))
            values.append(final if math.isfinite(final) and final <= 10 * initial else 10 * initial)
        value = float(np.mean(values))
        records.append({"kind": "trial", "index": len(records), "eta0": eta0, "ratio": ratio, "schedule": schedule,
                        "value": value, "finals": finals, "initials": initials, "diverged": diverged,
                        "seconds": time.perf_counter() - started})
        return value

    n_trials = int(unit["n_trials"])
    low, high = unit.get("low", LOW), unit.get("high", HIGH)
    if unit["tuner"] == "optuna":
        import optuna

        optuna.logging.set_verbosity(optuna.logging.WARNING)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sampler = optuna.samplers.TPESampler(multivariate=True, seed=int(unit["tuner_seed"]))
        study = optuna.create_study(direction="minimize", sampler=sampler)
        study.enqueue_trial(dict(SUBMITTED))
        distributions = {name: optuna.distributions.FloatDistribution(low[name], high[name], log=True)
                         for name in ("eta0", "ratio")}
        for _ in range(n_trials):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                handle = study.ask(distributions)
            study.tell(handle, objective(handle.params))
        version = optuna.__version__
    elif unit["tuner"] == "ubukit":
        import ubukit
        from ubukit import TPE, loguniform

        tpe = TPE({name: loguniform(low[name], high[name]) for name in ("eta0", "ratio")}, seed=int(unit["tuner_seed"]))
        params = dict(SUBMITTED)
        tpe.tell(params, objective(params))
        for _ in range(n_trials - 1):
            params = tpe.ask()
            tpe.tell(params, objective(params))
        version = ubukit.__version__
    else:
        raise ValueError(unit["tuner"])
    best = min(records, key=lambda r: (r["value"], r["index"]))
    records.append({"kind": "best", "index": best["index"], "eta0": best["eta0"], "ratio": best["ratio"],
                    "schedule": best["schedule"], "value": best["value"], "tuner_version": version,
                    "search_space": {"low": low, "high": high}})
    shared = {"label": base["label"], "method": base["method"], "tau": base["tau"], "top_k": base["top_k"],
              "lam": base["lam"], "tuner": unit["tuner"], "tuner_seed": unit["tuner_seed"], "problem": unit["problem"],
              "validation_seeds": unit["validation_seeds"], "engine": unit["engine"],
              "updates": problems[0].n_updates if not unit.get("updates") else int(unit["updates"])}
    return [{**shared, **record} for record in records]
