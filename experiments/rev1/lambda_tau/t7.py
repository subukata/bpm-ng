"""T7(b): the closed-form relative MSE before training against the measured outcomes, on the E4 and E2b runs
(experiments/PLAN.md, E4 and section 10; revision01/THEORY_ADDITIONS_JA.md, section 8).

No target is set (the author, 2026-12-12: report the measurements as they are).  For every run (problem, seed) and tau:
  rho(tau)  the closed-form relative MSE of one BPM-NG update at the initial prototypes of the run: the sum over the
            first 64 inputs of E_BPM(x; tau) divided by the same sum at tau = 0 (IPW-ODKM)
            (estimators.theoretical_bpm_mse; 1 at tau = 0, 0 at tau = 1, strictly decreasing)
  R(tau)    the retained reduction (J(initial) - J(final, BPM-NG tau)) / (J(initial) - J(final, exact NG)): the NG
            objective at the run's lambda, the same problem and seed (the same initial prototypes and inputs)
  excess    J(final, BPM-NG tau) / J(final, exact NG) - 1, in percent
  S(tau)    t(exact NG [cut]) / t(BPM-NG tau [cut]) per update from the warm Numba timing (n2a_cut_warm on the
            synthetic grid, n2b_cut_warm at lambda = 8 on the real data; IPW-ODKM at tau = 0)
Runs: E4 (synthetic grid C in {256, 2048} x d in {8, 32, 128}, digits70k, worms_64; lambda in {2, 4, 8, 16, 32}; seeds
0-7) and E2b (six real data sets, lambda = 8, seeds 0-31).  The rule of T7(b) (the smallest tau with rho <= eps) can be
read off the table for any eps.
Writes results/<run-id>_t7/: rho.csv (rho per run), runs.csv (rho, R, excess per run and tau), table.csv (medians per
source, problem, lambda, tau, with S), summary_t7.md.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.lambda_tau.t7
"""
from experiments.rev1 import runner  # noqa: F401, I001 - first: sets the thread environment before NumPy

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.estimators import FixedState, retention_probability, theoretical_bpm_mse
from experiments.rev1 import engine
from experiments.rev1.common import read_jsonl

THEME = Path(__file__).resolve().parent
REV1 = THEME.parent
E4_RUN = THEME / "results" / "20261211_171906_e4_full"
E2B_RUN = REV1 / "realdata" / "results" / "20261211_184905_e2b_full"
WARM = REV1 / "timing" / "results" / "20261212_115745_night2_full"
TAUS = (0.05, 0.1, 0.25, 0.5)
INPUTS = 64


def relative_mse(prototypes: np.ndarray, inputs: np.ndarray, lam: float, taus=TAUS) -> dict[float, float]:
    keep = retention_probability(lam)
    total = dict.fromkeys((0.0,) + tuple(taus), 0.0)
    for x in inputs:
        squared = np.sort(((prototypes - x) ** 2).sum(axis=1))
        state = FixedState(x=x, prototypes=prototypes, squared_displacements=squared,
                           exact_coefficients=(1.0 - keep) ** np.arange(squared.size), neighborhood_scale=lam)
        for tau in total:
            total[tau] += theoretical_bpm_mse(state, tau)
    return {tau: total[tau] / total[0.0] for tau in taus}


def outcomes(rows: list[dict]) -> pd.DataFrame:
    """R and the excess per (problem, seed, lambda, tau) against the exact-NG run of the same problem and seed."""
    finals = {}
    for row in rows:
        if row.get("final") is None or row["method"] not in ("ng", "bpm"):
            continue
        key = f"J{row['lam']:g}"
        tau = None if row["method"] == "ng" else float(row["tau"])
        finals[(row["problem_name"], row["seed"], row["lam"], tau)] = (row["initial"][key], row["final"][key],
                                                                     json.dumps(row["problem"]))
    out = []
    for (name, seed, lam, tau), (initial, final, spec) in finals.items():
        exact = finals.get((name, seed, lam, None))
        if tau not in TAUS or exact is None:
            continue
        out.append({"problem": name, "seed": seed, "lam": lam, "tau": tau, "spec": spec,
                    "R": (initial - final) / (exact[0] - exact[1]), "excess_pct": 100.0 * (final / exact[1] - 1.0),
                    "exact_reduction_pct": 100.0 * (1.0 - exact[1] / exact[0])})
    return pd.DataFrame(out)


def rho_table(specs: list[tuple[str, int, str]], lams: list[float]) -> pd.DataFrame:
    rows = []
    for name, seed, spec in specs:
        problem = engine.make_problem(json.loads(spec))
        prototypes = problem.initials["pool"]
        inputs = problem.data[problem.order[:INPUTS]]
        for lam in lams:
            rows += [{"problem": name, "seed": seed, "lam": lam, "tau": tau, "rho": value}
                     for tau, value in relative_mse(prototypes, inputs, lam).items()]
    return pd.DataFrame(rows)


def speeds() -> pd.DataFrame:
    rows = []
    for stage, keys in (("n2a_cut_warm", ["C", "d", "lam"]), ("n2b_cut_warm", ["dataset", "d"])):
        table = pd.read_csv(WARM / f"summary_{stage}.csv")
        for group, part in table.groupby(keys):
            group = dict(zip(keys, group if isinstance(group, tuple) else (group,)))
            exact = part[part.label.str.startswith("Truncated NG") | (part.label == "Exact NG")].median_us.iloc[0]
            name = group.get("dataset") or f"grid-C{group['C']}-d{group['d']}"
            for _, row in part.iterrows():
                if row.label.startswith("BPM-NG tau="):
                    rows.append({"problem": name, "lam": float(group.get("lam", 8.0)),
                                 "tau": float(row.label.split("=")[1].split()[0]), "S": exact / row.median_us})
    return pd.DataFrame(rows)


def main() -> None:
    run_dir = THEME / "results" / f"{datetime.now():%Y%m%d_%H%M%S}_t7"
    run_dir.mkdir(parents=True)
    parts = []
    for source, run in (("E4", E4_RUN), ("E2b", E2B_RUN)):
        found = outcomes(read_jsonl(run / "raw.jsonl"))
        specs = sorted({(r.problem, r.seed, r.spec) for r in found.itertuples()})
        rho = rho_table(specs, sorted(found.lam.unique()))
        parts.append(found.merge(rho, on=["problem", "seed", "lam", "tau"]).assign(source=source))
    runs = pd.concat(parts).drop(columns="spec")
    runs.to_csv(run_dir / "runs.csv", index=False)
    table = runs.groupby(["source", "problem", "lam", "tau"]).agg(
        seeds=("seed", "nunique"), rho=("rho", "median"), R=("R", "median"), R_min=("R", "min"),
        R_max=("R", "max"), excess_pct=("excess_pct", "median"),
        exact_reduction_pct=("exact_reduction_pct", "median")).reset_index()
    table = table.merge(speeds(), on=["problem", "lam", "tau"], how="left")
    table.to_csv(run_dir / "table.csv", index=False)
    lines = [f"# T7(b): relative MSE before training against the measured outcomes ({run_dir.name})", "",
             "Medians over the seeds.  rho: closed-form relative MSE at the initial state (64 inputs); R: retained "
             "reduction against exact NG; excess: final objective against exact NG (%); exact: reduction of the "
             "objective by exact NG from the initial state (%); S: speed per update against exact NG [cut].", ""]
    for source in ("E4", "E2b"):
        part = table[table.source == source].drop(columns="source")
        lines += [f"## {source}", "", part.to_markdown(index=False, floatfmt=".3f"), ""]
    text = "\n".join(lines) + "\n"
    (run_dir / "summary_t7.md").write_text(text, encoding="utf-8")
    (run_dir / "config.json").write_text(json.dumps(
        {"inputs": INPUTS, "taus": TAUS, "e4_run": E4_RUN.name, "e2b_run": E2B_RUN.name, "timing_run": WARM.name,
         "note": "no target (the author, 2026-12-12); supersedes 20261212_122104_t7"}, indent=1), encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
