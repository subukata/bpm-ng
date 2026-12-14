"""Summary of the Numba fixed-state stages with untimed updates after each restore (n2a_warm, n2b_warm, n2a_cut_warm,
n2b_cut_warm; child.py, added 2026-12-12 after the night-2 run; experiments/PLAN.md, section 6).

Reads results/<run-id>/raw_*.jsonl and processes.jsonl and uses only attempts with a "done" record (as summarize.py).
Writes into the run directory:
  summary_<stage>.csv  median over the processes of the per-process medians, the process CV, and the ratio to the same
                       configuration measured without the untimed updates (night 1: n2a, n2b; night 2: n2a_cut,
                       n2b_cut), warm / old
  summary_warm.md      the ratios by dimension and data set, and the checks against learning: per-update time x
                       updates / learning time on digits70k (n2d of night 2) and on the large synthetic data (n2c of
                       night 1: C=2048, d=32, lambda=8, 12,000 updates)
Run it after the timing (never while a timing process runs).

Usage (from the repository root):
  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.summarize_warm RUN_ID
      [--night1 20261211_140317_night1_full] [--night2 20261212_111634_night2_full]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from experiments.rev1.common import read_jsonl
from experiments.rev1.timing.run import RESULTS
from experiments.rev1.timing.summarize import done_attempts
from experiments.rev1.timing.summarize_night2 import per_update_sources

# stage, keys, the run holding the measurement without the untimed updates, that stage
STAGES = (("n2a_warm", ["C", "d", "lam"], "night1", "n2a"), ("n2b_warm", ["dataset", "d"], "night1", "n2b"),
          ("n2a_cut_warm", ["C", "d", "lam"], "night2", "n2a_cut"),
          ("n2b_cut_warm", ["dataset", "d"], "night2", "n2b_cut"))
SYNTHETIC = {"C": 2048, "d": 32, "lam": 8.0}
SYNTHETIC_UPDATES = 12000


def stage_summary(rows: list[dict], keys: list[str]) -> pd.DataFrame:
    frame = pd.DataFrame([{**{key: row[key] for key in keys}, "label": row["label"], "method": row["method"],
                           "tau": row["tau"], "top_k": row["top_k"], "process": row["process"],
                           "median_us": row["median_us"], "batch": row["batch"], "warm": row["warm"],
                           "distance_evaluations": float(np.mean(row["distance_evaluations"]))} for row in rows])
    return frame.groupby(keys + ["label"], sort=False).agg(
        method=("method", "first"), tau=("tau", "first"), top_k=("top_k", "first"), median_us=("median_us", "median"),
        process_cv=("median_us", lambda v: v.std() / v.mean()), processes=("median_us", "size"),
        batch=("batch", "first"), warm=("warm", "first"),
        distance_evaluations=("distance_evaluations", "mean")).reset_index()


def spread(values: pd.Series) -> str:
    return f"median {values.median():.3f}, range {values.min():.3f}-{values.max():.3f}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--night1", default="20261211_140317_night1_full", help="night-1 run with n2a, n2b, n2c")
    parser.add_argument("--night2", default="20261212_111634_night2_full", help="night-2 run with the cut stages, n2d")
    args = parser.parse_args()
    run_dir = RESULTS / args.run_id
    olds = {"night1": RESULTS / args.night1, "night2": RESULTS / args.night2}
    attempts, processes = done_attempts(run_dir)
    lines = [f"# Numba fixed-state times with untimed updates after each restore ({args.run_id})", ""]
    if not processes.empty:
        lines += ["## Processes", "", processes.drop(columns=["attempt"]).to_markdown(index=False, floatfmt=".2f"), ""]
    tables: dict[str, pd.DataFrame] = {}
    for stage, keys, old_run, old_stage in STAGES:
        rows = [row for row in read_jsonl(run_dir / f"raw_{stage}.jsonl") if row["attempt"] in attempts]
        if not rows:
            continue
        table = stage_summary(rows, keys)
        old = pd.read_csv(olds[old_run] / f"summary_{old_stage}.csv")
        table = table.merge(old[keys + ["label", "median_us"]].rename(columns={"median_us": "old_median_us"}),
                            on=keys + ["label"], how="left")
        table["warm_over_old"] = table.median_us / table.old_median_us
        table.to_csv(run_dir / f"summary_{stage}.csv", index=False)
        tables[stage] = table
        lines += [f"## {stage} ({len(table)} configurations; old: {old_stage} of {olds[old_run].name})", "",
                  f"Process CV of the medians: median {table.process_cv.median():.3f}, max "
                  f"{table.process_cv.max():.3f}.  Warm / old: {spread(table.warm_over_old)}.", ""]
        group = "dataset" if "dataset" in keys else "d"
        by = table.groupby(group if group == "dataset" else ["C", "d"], sort=False).warm_over_old
        lines += [f"| {group if group == 'dataset' else 'C, d'} | median | min | max |", "|---|---|---|---|"]
        lines += [f"| {name} | {v.median():.3f} | {v.min():.3f} | {v.max():.3f} |" for name, v in by] + [""]
    # learning checks
    n2d = pd.read_csv(olds["night2"] / "summary_n2d.csv")
    sources = per_update_sources(tables.get("n2b_cut_warm"), tables.get("n2b_warm"), "digits70k")
    n2d["fixed_state_warm_us"] = [sources.get(label, np.nan) for label in n2d.label]
    n2d["warm_over_learning"] = n2d.fixed_state_warm_us / n2d.us_per_update
    lines += ["## Check against learning: digits70k (n2d of night 2, 52,500 updates)", "",
              f"Per-update time x updates / learning time: warm {spread(n2d.warm_over_learning)} (without the "
              f"untimed updates: {spread(n2d.product_over_learning)}).", "",
              n2d[["label", "us_per_update", "fixed_state_us", "product_over_learning", "fixed_state_warm_us",
                   "warm_over_learning"]].to_markdown(index=False, floatfmt=".3f"), ""]
    n2c = pd.read_csv(olds["night1"] / "summary_n2c.csv")
    n2c["us_per_update"] = 1e6 * n2c.median_runtime_s / SYNTHETIC_UPDATES
    fixed = pd.concat([tables[s] for s in ("n2a_warm", "n2a_cut_warm") if s in tables])
    fixed = fixed[(fixed.C == SYNTHETIC["C"]) & (fixed.d == SYNTHETIC["d"]) & (fixed.lam == SYNTHETIC["lam"])]
    fixed = fixed.drop_duplicates("label")[["label", "median_us", "old_median_us"]]
    check = n2c[["label", "us_per_update"]].merge(fixed, on="label")
    check["old_over_learning"] = check.old_median_us / check.us_per_update
    check["warm_over_learning"] = check.median_us / check.us_per_update
    lines += ["## Check against learning: large synthetic data (n2c of night 1, C=2048, d=32, lambda=8)", "",
              f"Warm {spread(check.warm_over_learning)}; without the untimed updates "
              f"{spread(check.old_over_learning)}.", "", check.to_markdown(index=False, floatfmt=".3f"), ""]
    text = "\n".join(lines) + "\n"
    (run_dir / "summary_warm.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
