"""Summary of the timing of Sub-NG and Scaled Sub-NG with the precision cut (n2a_subcut_warm, n2b_subcut_warm,
n1a_batch_subcut, n1b_batch_subcut; child.py, added 2026-12-12 after the E3 time to target; experiments/PLAN.md,
section 10).

Reads results/<run-id>/raw_*.jsonl and processes.jsonl and uses only attempts with a "done" record (as summarize.py).
Writes into the run directory:
  summary_<stage>.csv  median over the processes of the per-process medians, the process CV, the mean number of
                       distance evaluations, and the median of the same configuration in the earlier runs
                       (old_median_us, this / old: Numba from n2a_warm and n2b_warm, else n2a_cut_warm and
                       n2b_cut_warm, of --numba-old; NumPy from n1a_batch and n1b_batch of --numpy-old, else
                       n1a_batch_cut and n1b_batch_cut of --numpy-cut-old)
  summary_subcut.md    per stage: [cut] / without the cut for Sub-NG and Scaled Sub-NG, the [cut] times over those of
                       BPM-NG [cut] at the same tau and of exact NG [cut], all measured in the same processes, and
                       this run / the earlier runs for the configurations measured before
Run it after the timing (never while a timing process runs).

Usage (from the repository root):
  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.summarize_subcut RUN_ID
      [--numba-old 20261212_115745_night2_full] [--numpy-old 20261211_145555_night1_full]
      [--numpy-cut-old 20261212_111634_night2_full]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from experiments.rev1.common import read_jsonl
from experiments.rev1.timing.run import RESULTS
from experiments.rev1.timing.summarize import done_attempts

SYNTHETIC_KEYS = ["C", "d", "lam"]
REAL_KEYS = ["dataset", "d"]
# stage, keys, implementation, the earlier stages holding the same configurations (first found wins)
STAGES = (("n2a_subcut_warm", SYNTHETIC_KEYS, "numba", (("numba", "n2a_warm"), ("numba", "n2a_cut_warm"))),
          ("n2b_subcut_warm", REAL_KEYS, "numba", (("numba", "n2b_warm"), ("numba", "n2b_cut_warm"))),
          ("n1a_batch_subcut", SYNTHETIC_KEYS, "numpy", (("numpy", "n1a_batch"), ("numpy_cut", "n1a_batch_cut"))),
          ("n1b_batch_subcut", REAL_KEYS, "numpy", (("numpy", "n1b_batch"), ("numpy_cut", "n1b_batch_cut"))))
TAUS = (0.1, 0.25)
FAMILIES = ("Sub-NG", "Scaled Sub-NG")


def stage_summary(rows: list[dict], keys: list[str]) -> pd.DataFrame:
    frame = pd.DataFrame([{**{key: row[key] for key in keys}, "label": row["label"], "method": row["method"],
                           "tau": row["tau"], "top_k": row["top_k"], "process": row["process"],
                           "median_us": row["median_us"],
                           "distance_evaluations": float(np.mean(row["distance_evaluations"]))} for row in rows])
    return frame.groupby(keys + ["label"], sort=False).agg(
        method=("method", "first"), tau=("tau", "first"), top_k=("top_k", "first"), median_us=("median_us", "median"),
        process_cv=("median_us", lambda v: v.std() / v.mean()), processes=("median_us", "size"),
        distance_evaluations=("distance_evaluations", "mean")).reset_index()


def old_medians(sources: tuple, olds: dict, keys: list[str]) -> pd.DataFrame:
    """The earlier medians of every configuration, from the first source holding it."""
    frames = []
    for run, stage in sources:
        path = olds[run] / f"summary_{stage}.csv"
        if path.exists():
            frames.append(pd.read_csv(path)[keys + ["label", "median_us"]])
    old = pd.concat(frames).drop_duplicates(keys + ["label"], keep="first")
    return old.rename(columns={"median_us": "old_median_us"})


def spread(values: pd.Series) -> str:
    values = values.dropna()
    if values.empty:
        return "none"
    return f"median {values.median():.3f}, range {values.min():.3f}-{values.max():.3f} ({values.size})"


def ratios(table: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Per condition and tau: [cut] / without the cut, [cut] / BPM-NG [cut] and [cut] / exact NG [cut] for Sub-NG and
    Scaled Sub-NG (times of the same processes)."""
    out = []
    for condition, group in table.groupby(keys, sort=False):
        time = dict(zip(group.label, group.median_us))
        evaluations = dict(zip(group.label, group.distance_evaluations))
        kept = dict(zip(group.label, group.top_k))
        exact = next((label for label in time if label.startswith("Truncated NG K=") or label == "Exact NG"), None)
        for family in FAMILIES:
            for tau in TAUS:
                cut, full, bpm = f"{family} tau={tau:g} [cut]", f"{family} tau={tau:g}", f"BPM-NG tau={tau:g} [cut]"
                if cut not in time:
                    continue
                out.append({**dict(zip(keys, condition if isinstance(condition, tuple) else (condition,))),
                            "family": family, "tau": tau, "candidates": evaluations[cut], "K": int(kept[cut]),
                            "cut_us": time[cut], "full_us": time.get(full, np.nan),
                            "cut_over_full": time[cut] / time.get(full, np.nan),
                            "cut_over_bpm_cut": time[cut] / time.get(bpm, np.nan),
                            "cut_over_exact_cut": time[cut] / time[exact] if exact else np.nan,
                            "exact_cut": exact})
    return pd.DataFrame(out)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--numba-old", default="20261212_115745_night2_full",
                        help="run with n2a_warm, n2b_warm, n2a_cut_warm, n2b_cut_warm")
    parser.add_argument("--numpy-old", default="20261211_145555_night1_full", help="run with n1a_batch, n1b_batch")
    parser.add_argument("--numpy-cut-old", default="20261212_111634_night2_full",
                        help="run with n1a_batch_cut, n1b_batch_cut")
    args = parser.parse_args()
    run_dir = RESULTS / args.run_id
    olds = {"numba": RESULTS / args.numba_old, "numpy": RESULTS / args.numpy_old,
            "numpy_cut": RESULTS / args.numpy_cut_old}
    attempts, processes = done_attempts(run_dir)
    lines = [f"# Sub-NG and Scaled Sub-NG with the precision cut: per-update times ({args.run_id})", "",
             "Times: median over the processes of the per-process medians (us per update).  [cut] / without: the "
             "same tau, the same processes.  [cut] / BPM-NG [cut]: the same tau.  [cut] / exact NG [cut]: truncated "
             "NG at K = ceil(53 log(2) lambda), or exact NG when K >= C.  Old: the same configuration in the earlier "
             "runs (this / old).", ""]
    if not processes.empty:
        lines += ["## Processes", "", processes.drop(columns=["attempt"]).to_markdown(index=False, floatfmt=".2f"), ""]
    for stage, keys, implementation, sources in STAGES:
        rows = [row for row in read_jsonl(run_dir / f"raw_{stage}.jsonl") if row["attempt"] in attempts]
        if not rows:
            continue
        table = stage_summary(rows, keys).merge(old_medians(sources, olds, keys), on=keys + ["label"], how="left")
        table["this_over_old"] = table.median_us / table.old_median_us
        table.to_csv(run_dir / f"summary_{stage}.csv", index=False)
        ratio = ratios(table, keys)
        ratio.to_csv(run_dir / f"summary_{stage}_ratios.csv", index=False)
        lines += [f"## {stage} ({implementation}; {len(table)} rows)", "",
                  f"Process CV of the medians: median {table.process_cv.median():.3f}, max "
                  f"{table.process_cv.max():.3f}.  This / old (configurations measured before): "
                  f"{spread(table.this_over_old)}.", ""]
        old_by_label = table.groupby("label", sort=False).this_over_old.apply(spread)
        lines += ["| configuration | this / old |", "|---|---|"]
        lines += [f"| {label} | {text} |" for label, text in old_by_label.items()] + [""]
        # conditions where the cut leaves candidates out (mean number of candidates above K) and the others
        lines += ["Conditions where the mean number of candidates exceeds K (the cut leaves candidates out); in "
                  "the others [cut] / without measures the same update twice.", ""]
        for family in FAMILIES:
            for tau in TAUS:
                part = ratio[(ratio.family == family) & (ratio.tau == tau)]
                if part.empty:
                    continue
                active, rest = part[part.candidates > part.K], part[part.candidates <= part.K]
                lines += [f"{family} tau={tau:g}, cut active: [cut] / without {spread(active.cut_over_full)}; "
                          f"[cut] / BPM-NG [cut] {spread(active.cut_over_bpm_cut)}; "
                          f"[cut] / exact NG [cut] {spread(active.cut_over_exact_cut)}.  Cut inactive: [cut] / "
                          f"without {spread(rest.cut_over_full)}.", ""]
        if "dataset" in keys:
            shown = ratio
        else:
            shown = ratio[(ratio.C == 2048) & (ratio.lam == 8.0)]
        lines += [shown.drop(columns=["exact_cut"]).to_markdown(index=False, floatfmt=".3f"), ""]
    text = "\n".join(lines) + "\n"
    (run_dir / "summary_subcut.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
