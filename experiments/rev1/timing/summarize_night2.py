"""Summaries of a night-2 timing run (run.py --night 2; experiments/PLAN.md, section 6; D15).

Reads results/<run-id>/raw_*.jsonl and processes.jsonl and uses only attempts with a "done" record (as summarize.py).
Writes into the run directory:
  summary_<stage>_cut.csv  per-update times of the precision-cut curve (n2a_cut, n2b_cut, n1a_batch_cut,
                           n1b_batch_cut): median over the processes of the per-process medians, the process CV, the
                           ratio to exact NG [cut] (truncated NG at K = ceil(53 log(2) lambda), or exact NG when that K
                           >= C) and its inverse, the speed S = t(exact NG [cut]) / t
  summary_n2d.csv, summary_n1d.csv  digits70k learning: median learning time, the time per update, and the check
                           per-update time (n2b_cut / n1b_batch_cut of this run for the cut configurations and IPW-ODKM,
                           else n2b / n1b_batch of night 1) x updates / learning time
  summary_e7.csv           E7: median over the processes of each part of the whole time, the share of the learning
  summary_night2.md        the tables, the anchors (configurations measured on both nights: night 2 / night 1), the
                           speed checks of the processes, and the final objectives against the untimed runs and the
                           submitted runs where they exist
Run it after the timing (never while a timing process runs).

Usage (from the repository root):
  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.summarize_night2 RUN_ID
      [--night1 20261211_140317_night1_full] [--night1-numpy 20261211_145555_night1_full]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from experiments.rev1.common import read_jsonl
from experiments.rev1.timing.run import RESULTS
from experiments.rev1.timing.summarize import SUBMITTED_LARGE, done_attempts

CUT_STAGES = (("n2a_cut", ["C", "d", "lam"], "n2a"), ("n2b_cut", ["dataset", "d"], "n2b"),
              ("n1a_batch_cut", ["C", "d", "lam"], "n1a_batch"), ("n1b_batch_cut", ["dataset", "d"], "n1b_batch"))


def is_exact_cut(row: dict) -> bool:
    return row.get("rule") in ("2^-53", "K>=C") and row["method"] in ("truncated_ng", "ng")


def cut_summary(rows: list[dict], keys: list[str]) -> pd.DataFrame:
    frame = pd.DataFrame([{**{key: row.get(key) for key in keys}, "label": row["label"], "method": row["method"],
                           "tau": row["tau"], "top_k": row["top_k"], "exact_cut": is_exact_cut(row),
                           "process": row["process"], "median_us": row["median_us"], "batch": row.get("batch"),
                           "distance_evaluations": float(np.mean(row["distance_evaluations"]))} for row in rows])
    exact = frame[frame.exact_cut].set_index(keys + ["process"]).median_us
    frame["ratio_to_exact_cut"] = [row.median_us / exact[tuple(row[key] for key in keys) + (row.process,)]
                                   for _, row in frame.iterrows()]
    out = frame.groupby(keys + ["label"], sort=False).agg(
        method=("method", "first"), tau=("tau", "first"), top_k=("top_k", "first"), median_us=("median_us", "median"),
        process_cv=("median_us", lambda v: v.std() / v.mean()), processes=("median_us", "size"),
        ratio_to_exact_cut=("ratio_to_exact_cut", "median"), distance_evaluations=("distance_evaluations", "mean"),
        batch=("batch", "first")).reset_index()
    out["speed_vs_exact_cut"] = 1.0 / out.ratio_to_exact_cut
    return out


def night1_table(run_id: str, stage: str) -> pd.DataFrame | None:
    path = RESULTS / run_id / f"summary_{stage}.csv"
    return pd.read_csv(path) if path.exists() else None


def anchors(night2: pd.DataFrame, night1: pd.DataFrame | None, keys: list[str]) -> pd.DataFrame | None:
    """Configurations measured on both nights: the ratio of the medians, night 2 / night 1."""
    if night1 is None:
        return None
    merged = night2.merge(night1[keys + ["label", "median_us"]], on=keys + ["label"], suffixes=("", "_night1"))
    if merged.empty:
        return None
    merged["night2_over_night1"] = merged.median_us / merged.median_us_night1
    return merged


def learning_summary(rows: list[dict], per_update: dict[str, float]) -> pd.DataFrame:
    frame = pd.DataFrame([{key: row[key] for key in ("label", "process", "runtime_seconds", "updates",
                                                     "final_ng_objective", "initial_ng_objective",
                                                     "final_quantization_error", "mean_distance_evaluations",
                                                     "implementation")} for row in rows])
    out = frame.groupby("label", sort=False).agg(
        implementation=("implementation", "first"), updates=("updates", "first"),
        median_runtime_s=("runtime_seconds", "median"),
        process_cv=("runtime_seconds", lambda v: v.std() / v.mean()), processes=("runtime_seconds", "size"),
        final_ng_objective=("final_ng_objective", "median"),
        objective_spread=("final_ng_objective", lambda v: float(v.max() - v.min())),
        mean_distance_evaluations=("mean_distance_evaluations", "mean")).reset_index()
    out["us_per_update"] = 1e6 * out.median_runtime_s / out.updates
    out["fixed_state_us"] = [per_update.get(label, np.nan) for label in out.label]
    out["product_over_learning"] = out.fixed_state_us / out.us_per_update
    return out


def per_update_sources(cut: pd.DataFrame | None, night1: pd.DataFrame | None, dataset: str) -> dict[str, float]:
    """Per-update times on the dataset by the labels of learning_configurations(): the cut curve of this run first,
    then night 1."""
    names = {"Exact NG [cut]": "Truncated NG K=294", "BPM-NG tau=0.1 [cut]": "BPM-NG tau=0.1 [cut]",
             "IPW-ODKM": "IPW-ODKM",
             "Exact NG": "Exact NG", "BPM-NG tau=0.1": "BPM-NG tau=0.1",
             "Scaled Sub-NG tau=0.1": "Scaled Sub-NG tau=0.1", "Scaled Sub-NG tau=0.25": "Scaled Sub-NG tau=0.25",
             "Truncated NG K=15": "Truncated NG K=15", "Truncated NG K=49": "Truncated NG K=49"}
    out: dict[str, float] = {}
    if cut is not None:
        at = cut[cut.dataset == dataset]
        for _, row in at.iterrows():
            if row.label.startswith("Truncated NG K=") and row.method == "truncated_ng" and row.top_k > 100:
                out["Exact NG [cut]"] = row.median_us
            elif row.label in names.values():
                out[row.label] = row.median_us
    if night1 is not None:
        at = night1[night1.dataset == dataset]
        for label, source in names.items():
            if label not in out and source is not None:
                match = at[at.label == source]
                if not match.empty:
                    out[label] = float(match.median_us.iloc[0])
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--night1", default="20261211_140317_night1_full", help="night-1 run with n2a, n2b")
    parser.add_argument("--night1-numpy", default="20261211_145555_night1_full",
                        help="night-1 run with n1a_batch, n1b_batch")
    args = parser.parse_args()
    run_dir = RESULTS / args.run_id
    attempts, processes = done_attempts(run_dir)
    lines = [f"# Night-2 timing summary {args.run_id}", ""]
    if not processes.empty:
        lines += ["## Processes", "", processes.drop(columns=["attempt"]).to_markdown(index=False, floatfmt=".2f"), ""]
    cut_tables: dict[str, pd.DataFrame] = {}
    for stage, keys, night1_stage in CUT_STAGES:
        rows = [row for row in read_jsonl(run_dir / f"raw_{stage}.jsonl") if row["attempt"] in attempts]
        if not rows:
            continue
        table = cut_summary(rows, keys)
        table.to_csv(run_dir / f"summary_{stage}.csv", index=False)
        cut_tables[stage] = table
        lines += [f"## {stage}: process CV of the medians: median {table.process_cv.median():.3f}, "
                  f"max {table.process_cv.max():.3f}", ""]
        night1_run = args.night1 if night1_stage.startswith("n2") else args.night1_numpy
        both = anchors(table, night1_table(night1_run, night1_stage), keys)
        if both is not None:
            lines += [f"Anchors against {night1_stage} of {night1_run} ({len(both)} configurations): night 2 / night 1 "
                      f"median {both.night2_over_night1.median():.3f}, range {both.night2_over_night1.min():.3f}-"
                      f"{both.night2_over_night1.max():.3f}", ""]
            by_label = both.groupby("label").night2_over_night1.median()
            lines += ["| label | median night 2 / night 1 |", "|---|---|"]
            lines += [f"| {label} | {value:.3f} |" for label, value in by_label.items()] + [""]
        if "dataset" in keys:
            view = table[["dataset", "d", "label", "median_us", "process_cv", "speed_vs_exact_cut"]]
            lines += [view.to_markdown(index=False, floatfmt=".3f"), ""]
    for stage, cut_stage, night1_stage, night1_run in (("n2d", "n2b_cut", "n2b", args.night1),
                                                        ("n1d", "n1b_batch_cut", "n1b_batch", args.night1_numpy)):
        rows = [row for row in read_jsonl(run_dir / f"raw_{stage}.jsonl") if row["attempt"] in attempts]
        if not rows:
            continue
        sources = per_update_sources(cut_tables.get(cut_stage), night1_table(night1_run, night1_stage), "digits70k")
        table = learning_summary(rows, sources)
        table.to_csv(run_dir / f"summary_{stage}.csv", index=False)
        lines += [f"## {stage}: digits70k learning ({int(table.updates.iloc[0])} updates); per-update time x updates / "
                  f"learning: median {table.product_over_learning.median():.3f}, range "
                  f"{table.product_over_learning.min():.3f}-{table.product_over_learning.max():.3f}", "",
                  table.drop(columns=["implementation"]).to_markdown(index=False, floatfmt=".4f"), ""]
    rows = [row for row in read_jsonl(run_dir / "raw_e7.jsonl") if row["attempt"] in attempts]
    if rows:
        frame = pd.DataFrame(rows)
        parts = ["prepare_seconds", "initialize_seconds", "learn_seconds", "evaluate_seconds", "total_seconds"]
        table = frame.groupby(["dataset", "engine", "label"], sort=False).agg(
            updates=("updates", "first"), **{part: (part, "median") for part in parts},
            total_cv=("total_seconds", lambda v: v.std() / v.mean()), processes=("total_seconds", "size"),
            final_ng_objective=("final_ng_objective", "median"),
            objective_spread=("final_ng_objective", lambda v: float(v.max() - v.min()))).reset_index()
        table["learning_share"] = table.learn_seconds / table.total_seconds
        table.to_csv(run_dir / "summary_e7.csv", index=False)
        compile_seconds = frame.groupby("process").compile_seconds.first()
        lines += ["## e7: the whole time of a run (median over the processes)", "",
                  f"Loading the compiled kernels (once per process): median {compile_seconds.median():.2f} s", "",
                  table.to_markdown(index=False, floatfmt=".3f"), ""]
        submitted = pd.read_csv(SUBMITTED_LARGE)
        checks = []
        for _, row in table[(table.dataset == "synthetic-large") & (table.engine == "numpy")].iterrows():
            name = {"Exact NG": "Exact NG", "BPM-NG tau=0.1": "BPM-NG tau=0.1"}.get(row.label)
            match = submitted[(submitted.seed == 0) & (submitted.method == name)] if name else submitted.iloc[0:0]
            if not match.empty and int(row.updates) == 12000:
                checks.append((row.label, row.final_ng_objective, float(match.final_ng_objective.iloc[0])))
        if checks:
            lines += ["E7 NumPy runs on the large synthetic data (submitted streams, seed 0) against the submitted "
                      "runs_raw.csv (the evaluation differs in rounding only: engine.evaluate_fast):", ""]
            lines += [f"- {label}: {value:.10f} vs {reference:.10f}" for label, value, reference in checks] + [""]
    (run_dir / "summary_night2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
