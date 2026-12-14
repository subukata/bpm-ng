"""T7(a): the per-update time of BPM-NG [cut] against the expected number of candidates, on the tau sweep of the
night-2 timing (experiments/PLAN.md, E4 and section 10; revision01/PLAN.md, T7).

Model: t(tau) = a + b m(tau), with m(tau) = C p_cand(lambda, tau) = C (p_keep + tau (1 - p_keep)) the expected number
of distance evaluations per update (the cut K' bounds only the ranking).  The rule of T7(a): measure t at two values of
tau in a short trial, fit a and b, and for a time budget t_B take the tau with m(tau) = (t_B - a) / b.  The error of
the time so chosen is the error of the two-point prediction at the other values of tau.
No target is set (the author, 2026-12-12).  Reported per configuration and engine:
  fit       least squares on the seven tau in {0.05, 0.1, 0.15, 0.2, 0.25, 0.5, 0.75}: a, b, R^2, the largest
            relative residual |t_fit / t - 1|
  two       the line through tau = 0.05 and 0.5: the largest relative error of its prediction at the other five tau
  jump      the largest ratio of the time per candidate, t / m, between successive tau (below 1 when the line has a
            positive intercept; a large value marks a change of regime)
  copy      the size of the candidate matrix (m x d doubles; the NumPy version copies it) at tau = 0.05 and 0.75, MiB
  m check   the largest relative deviation of the measured distance evaluations from m(tau)
The end points (IPW-ODKM at tau = 0 and exact NG [cut] at tau = 1) have their own implementations and are left out.
Timing: Numba from the warm re-measurement (n2a_cut_warm on the synthetic grid, n2b_cut_warm on the six real data sets
at C = 2048, lambda = 8; 20261212_115745_night2_full), NumPy from night 2 (n1a_batch_cut, n1b_batch_cut;
20261212_111634_night2_full).
Writes results/<run-id>_t7a/: table.csv, summary_t7a.md, config.json.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.lambda_tau.t7a
"""
from experiments.rev1 import runner  # noqa: F401, I001 - first: sets the thread environment before NumPy

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.estimators import candidate_probability

THEME = Path(__file__).resolve().parent
TIMING = THEME.parent / "timing" / "results"
SOURCES = (("Numba", "n2a_cut_warm", "20261212_115745_night2_full"),
           ("Numba", "n2b_cut_warm", "20261212_115745_night2_full"),
           ("NumPy", "n1a_batch_cut", "20261212_111634_night2_full"),
           ("NumPy", "n1b_batch_cut", "20261212_111634_night2_full"))
TWO = (0.05, 0.5)
REAL_C, REAL_LAM = 2048, 8.0


def configurations():
    for engine_name, stage, run in SOURCES:
        table = pd.read_csv(TIMING / run / f"summary_{stage}.csv")
        keys = ["dataset", "d"] if "dataset" in table.columns else ["C", "d", "lam"]
        for values, part in table.groupby(keys):
            group = dict(zip(keys, values))
            n_prototypes, lam = int(group.get("C", REAL_C)), float(group.get("lam", REAL_LAM))
            problem = group.get("dataset") or f"grid-C{n_prototypes}-d{group['d']}"
            yield engine_name, stage, problem, n_prototypes, int(group["d"]), lam, part


def analyse(n_prototypes: int, d: int, lam: float, part: pd.DataFrame) -> dict:
    bpm = part[part.method == "bpm_topk"].sort_values("tau")
    tau = bpm.tau.to_numpy(float)
    t = bpm.median_us.to_numpy(float)
    m = n_prototypes * np.array([candidate_probability(lam, x) for x in tau])
    b, a = np.polyfit(m, t, 1)
    fitted = a + b * m
    i, j = (int(np.flatnonzero(np.isclose(tau, x))[0]) for x in TWO)
    b2 = (t[j] - t[i]) / (m[j] - m[i])
    a2 = t[i] - b2 * m[i]
    others = [k for k in range(tau.size) if k not in (i, j)]
    per_candidate = t / m
    return {"taus": tau.size, "a_us": a, "b_ns": b * 1e3,
            "R2": 1 - np.sum((t - fitted) ** 2) / np.sum((t - t.mean()) ** 2),
            "fit_max_pct": 100 * np.max(np.abs(fitted / t - 1)),
            "two_max_pct": 100 * np.max(np.abs((a2 + b2 * m[others]) / t[others] - 1)),
            "jump": np.max(per_candidate[1:] / per_candidate[:-1]),
            "copy_mib_lo": m[0] * d * 8 / 2**20, "copy_mib_hi": m[-1] * d * 8 / 2**20,
            "m_check_pct": 100 * np.max(np.abs(bpm.distance_evaluations.to_numpy(float) / m - 1)),
            "t_min_us": t.min(), "t_max_us": t.max()}


def main() -> None:
    run_dir = THEME / "results" / f"{datetime.now():%Y%m%d_%H%M%S}_t7a"
    run_dir.mkdir(parents=True)
    rows = [{"engine": engine_name, "stage": stage, "problem": problem, "C": n_prototypes, "d": d, "lam": lam,
             **analyse(n_prototypes, d, lam, part)}
            for engine_name, stage, problem, n_prototypes, d, lam, part in configurations()]
    table = pd.DataFrame(rows)
    table.to_csv(run_dir / "table.csv", index=False)
    lines = [f"# T7(a): per-update time against the expected number of candidates ({run_dir.name})", "",
             "t = a + b m, m = C p_cand(lambda, tau).  fit: least squares on the seven tau; two: the line through "
             "tau = 0.05 and 0.5, largest error at the other five (%); jump: largest ratio of t / m between successive "
             "tau; copy: candidate matrix at tau = 0.05 and 0.75 (MiB); m check: measured distance evaluations "
             "against m (%).", ""]
    for engine_name in ("Numba", "NumPy"):
        part = table[table.engine == engine_name]
        lines += [f"## {engine_name}", "",
                  f"Over {len(part)} configurations: largest residual of the fit {part.fit_max_pct.max():.1f}% "
                  f"(median {part.fit_max_pct.median():.1f}%), largest two-point error {part.two_max_pct.max():.1f}% "
                  f"(median {part.two_max_pct.median():.1f}%), R^2 >= {part.R2.min():.4f}.", "",
                  part.drop(columns=["engine", "stage"]).to_markdown(index=False, floatfmt=".3g"), ""]
    text = "\n".join(lines) + "\n"
    (run_dir / "summary_t7a.md").write_text(text, encoding="utf-8")
    (run_dir / "config.json").write_text(json.dumps(
        {"sources": SOURCES, "two_point_taus": TWO, "real_data": {"C": REAL_C, "lam": REAL_LAM},
         "note": "no target (the author, 2026-12-12)"}, indent=1), encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
