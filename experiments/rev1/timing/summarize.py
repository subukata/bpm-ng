"""Summaries of a night-1 timing run (run.py): per process medians, medians over processes, checks.

Reads results/<run-id>/raw_*.jsonl and processes.jsonl; uses only attempts with a "done" record.  Writes
summary_<stage>.csv for n1a, n1b, n1a_batch, n1b_batch, n1c (NumPy; ratios to lean exact NG) and n2a, n2b, n2c
(Numba; ratios to compiled exact NG; coordinates_fraction = coordinates computed per update / (C d), below 1 for PDE
only) and summary.md into the run directory.  summary.md also holds the check of revision01/PLAN.md, section 2: the
per-update time at the learning setting (C=2048, d=32, lambda=8) times the number of updates against the median
learning time (n1a and n1a_batch against n1c, n2a against n2c; PDE depends on the state and is not expected to
match).  The learning runs come from this run or, if it has none, from --learning-run.  Run it after the timing
(never while a timing process runs).

Usage (from the repository root):  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.summarize RUN_ID
                              [--learning-run RUN_ID]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from experiments.rev1.common import EXPERIMENTS, read_jsonl
from experiments.rev1.timing.run import RESULTS

SUBMITTED_LARGE = EXPERIMENTS / "large_scale_learning" / "results" / "runs_raw.csv"
SUBMITTED_LABEL = {"Exact NG": "Exact NG", "Sub-NG tau=0.25": "Subsampled NG tau=0.25",
                   "Scaled Sub-NG tau=0.25": "Scale-corrected Subsampled NG tau=0.25"}


def done_attempts(run_dir) -> tuple[set[str], pd.DataFrame]:
    rows = [row for row in read_jsonl(run_dir / "processes.jsonl") if row.get("status") == "done"]
    frame = pd.DataFrame([{
        "stage": row["stage"], "process": row["process"], "attempt": row["attempt"],
        "speed_first_us": row["speed_first"]["median_us"], "speed_last_us": row["speed_last"]["median_us"],
        "processor_first": row["speed_first"]["processor"], "processor_after": row["processor_after"],
        "mode_ok": all(row["mode"]["probe"].values()) and all(row["probe_after"].values()),
        "started": row["started"], "finished": row["finished"],
    } for row in rows])
    if not frame.empty:
        frame["speed_change_pct"] = 100 * (frame.speed_last_us / frame.speed_first_us - 1)
    return set(frame.attempt) if not frame.empty else set(), frame


def fixed_state_summary(rows: list[dict], keys: list[str], reference_impl: str) -> pd.DataFrame:
    frame = pd.DataFrame([{**{key: row.get(key) for key in keys}, "label": row["label"], "impl": row["impl"],
                           "process": row["process"], "median_us": row["median_us"],
                           "distance_evaluations": float(np.mean(row["distance_evaluations"])),
                           "coordinates_fraction": (float(np.mean(row["coordinates"])) / (row["C"] * row["d"])
                                                    if "coordinates" in row else np.nan),
                           "batch": row.get("batch", 1)} for row in rows])
    exact = frame[(frame.label == "Exact NG") & (frame.impl == reference_impl)].set_index(keys + ["process"]).median_us
    frame["ratio_to_exact"] = [row.median_us / exact[tuple(row[key] for key in keys) + (row.process,)]
                               for _, row in frame.iterrows()]
    grouped = frame.groupby(keys + ["label", "impl"], sort=False)
    out = grouped.agg(median_us=("median_us", "median"), process_cv=("median_us", lambda v: v.std() / v.mean()),
                      processes=("median_us", "size"), ratio_to_exact=("ratio_to_exact", "median"),
                      distance_evaluations=("distance_evaluations", "mean"),
                      coordinates_fraction=("coordinates_fraction", "mean"), batch=("batch", "first")).reset_index()
    return out


def learning_summary(rows: list[dict], reference_impl: str) -> pd.DataFrame:
    frame = pd.DataFrame([{**{key: row[key] for key in ("seed", "process", "label", "impl", "runtime_seconds",
                                                        "final_ng_objective", "initial_ng_objective",
                                                        "final_quantization_error", "mean_distance_evaluations",
                                                        "updates")},
                           "mean_coordinates": row.get("mean_coordinates", np.nan)}
                          for row in rows])
    exact = frame[(frame.label == "Exact NG") & (frame.impl == reference_impl)].set_index(["seed", "process"])
    frame["time_ratio"] = [row.runtime_seconds / exact.runtime_seconds[(row.seed, row.process)]
                           for _, row in frame.iterrows()]
    frame["retained_reduction"] = [
        (row.initial_ng_objective - row.final_ng_objective)
        / (exact.initial_ng_objective[(row.seed, row.process)] - exact.final_ng_objective[(row.seed, row.process)])
        for _, row in frame.iterrows()]
    spread = frame.groupby(["seed", "label", "impl"]).agg(
        objective_spread=("final_ng_objective", lambda v: float(v.max() - v.min())),
        runtime=("runtime_seconds", "median"))
    by_seed = frame.groupby(["seed", "label", "impl"]).agg(time_ratio=("time_ratio", "median"),
                                                           retained=("retained_reduction", "median"),
                                                           final=("final_ng_objective", "median")).reset_index()
    out = by_seed.groupby(["label", "impl"], sort=False).agg(
        median_runtime_s=("final", "size"),
        time_ratio_median=("time_ratio", "median"), time_ratio_q1=("time_ratio", lambda v: v.quantile(0.25)),
        time_ratio_q3=("time_ratio", lambda v: v.quantile(0.75)), retained_median=("retained", "median"),
        final_median=("final", "median"), seeds=("seed", "nunique")).reset_index()
    coordinates = frame.groupby(["label", "impl"]).mean_coordinates.mean()
    out["mean_coordinates"] = [coordinates[(row.label, row.impl)] for _, row in out.iterrows()]
    runtime = frame.groupby(["label", "impl"]).runtime_seconds.median()
    out["median_runtime_s"] = [runtime[(row.label, row.impl)] for _, row in out.iterrows()]
    out["max_objective_spread_over_processes"] = [
        spread.xs((row.label, row.impl), level=("label", "impl")).objective_spread.max() for _, row in out.iterrows()]
    process_cv = frame.groupby(["seed", "label", "impl"]).runtime_seconds.agg(lambda v: v.std() / v.mean())
    out["process_cv_median"] = [process_cv.xs((row.label, row.impl), level=("label", "impl")).median()
                                for _, row in out.iterrows()]
    return out, frame


def learning_tables(run_dir, attempts: set[str]) -> dict:
    """{stage: (table, frame)} of the learning stages n1c and n2c found in the run."""
    tables = {}
    for stage, reference in (("n1c", "lean"), ("n2c", "numba")):
        rows = [row for row in read_jsonl(run_dir / f"raw_{stage}.jsonl") if row["attempt"] in attempts]
        if rows:
            tables[stage] = learning_summary(rows, reference)
    return tables


def per_update_check(fixed: pd.DataFrame, learning: pd.DataFrame, updates: int) -> pd.DataFrame:
    """Per-update time at the learning setting (C=2048, d=32, lambda=8) times the number of updates, against the
    median learning time over seeds and processes (revision01/PLAN.md, section 2: the product must match)."""
    at = fixed[(fixed.C == 2048) & (fixed.d == 32) & (fixed.lam == 8.0)]
    merged = at.merge(learning[["label", "impl", "median_runtime_s"]], on=["label", "impl"])
    merged["product_s"] = merged.median_us * updates / 1e6
    merged["product_over_learning"] = merged.product_s / merged.median_runtime_s
    return merged[["label", "impl", "median_us", "product_s", "median_runtime_s", "product_over_learning"]]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--learning-run", default=None,
                        help="run whose n1c/n2c serve the per-update check when this run has none")
    args = parser.parse_args()
    run_dir = RESULTS / args.run_id
    attempts, processes = done_attempts(run_dir)
    lines = [f"# Timing summary {args.run_id}", ""]
    if not processes.empty:
        lines += ["## Processes", "", processes.drop(columns=["attempt"]).to_markdown(index=False, floatfmt=".2f"), ""]
    fixed = {}
    for stage, keys, reference in (("n1a", ["C", "d", "lam"], "lean"), ("n1b", ["dataset", "d"], "lean"),
                                   ("n1a_batch", ["C", "d", "lam"], "lean"), ("n1b_batch", ["dataset", "d"], "lean"),
                                   ("n2a", ["C", "d", "lam"], "numba"), ("n2b", ["dataset", "d"], "numba")):
        rows = [row for row in read_jsonl(run_dir / f"raw_{stage}.jsonl") if row["attempt"] in attempts]
        if rows:
            table = fixed_state_summary(rows, keys, reference)
            table.to_csv(run_dir / f"summary_{stage}.csv", index=False)
            fixed[stage] = table
            lines += [f"## {stage}: process CV of the medians: median {table.process_cv.median():.3f}, "
                      f"max {table.process_cv.max():.3f}", ""]
    learning = learning_tables(run_dir, attempts)
    sources = {stage: args.run_id for stage in learning}
    for stage, (table, frame) in learning.items():
        reference = "lean" if stage == "n1c" else "numba"
        table.to_csv(run_dir / f"summary_{stage}.csv", index=False)
        lines += [f"## {stage} (learning, C=2048, d=32)", "", table.to_markdown(index=False, floatfmt=".4f"), ""]
        submitted = pd.read_csv(SUBMITTED_LARGE)
        checks = []
        # n1c: every configuration with the submitted streams; n2c: exact NG only (no candidates, rounding only)
        compared = frame[(frame.impl == reference) & (frame.updates == 12000)]
        if stage == "n2c":
            compared = compared[compared.label == "Exact NG"]
        for _, row in compared.iterrows():
            name = SUBMITTED_LABEL.get(row.label, row.label)
            match = submitted[(submitted.seed == row.seed) & (submitted.method == name)]
            if not match.empty:
                checks.append(abs(row.final_ng_objective - float(match.final_ng_objective.iloc[0])))
        if checks:
            lines += [f"{stage} final objectives vs submitted runs_raw.csv: {len(checks)} comparisons, max abs "
                      f"difference {max(checks):.3e}", ""]
    if args.learning_run:
        other = RESULTS / args.learning_run
        for stage, value in learning_tables(other, done_attempts(other)[0]).items():
            if stage not in learning:
                learning[stage] = value
                sources[stage] = args.learning_run
    for fixed_stage, learning_stage in (("n1a", "n1c"), ("n1a_batch", "n1c"), ("n2a", "n2c")):
        if fixed_stage in fixed and learning_stage in learning:
            table, frame = learning[learning_stage]
            check = per_update_check(fixed[fixed_stage], table, int(frame.updates.iloc[0]))
            lines += [f"## Per-update time x updates vs learning: {fixed_stage} against {learning_stage} of "
                      f"{sources[learning_stage]} (C=2048, d=32, lambda=8)", "",
                      f"product_over_learning: median {check.product_over_learning.median():.3f}, range "
                      f"{check.product_over_learning.min():.3f}-{check.product_over_learning.max():.3f}", "",
                      check.to_markdown(index=False, floatfmt=".4f"), ""]
    (run_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
