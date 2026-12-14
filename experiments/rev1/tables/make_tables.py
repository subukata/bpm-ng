"""Tables 2-4 of the revision and the values that Sections 5 and 6 cite, generated from saved results only.

  Table 2 (manuscript/tab_target_matched.tex, RQ3): the large-scale problem (C=2048, d=32, lambda=8, 12,000 updates,
      32 seeds; seeds32/results/20261211_164229_large_full).  First row, exact NG at lambda=8: median [interquartile
      range] over the seeds of the final NG objective at lambda=8 (J8) and at lambda_eff=24.67 (J24.6659), and of the
      final quantization error (qe).  Other rows: the paired difference from exact NG at lambda=8 in percent, median
      [95% percentile-bootstrap interval] (paired_stats_large_targets.csv of rev1/paired_stats.py).
  Table 3 (manuscript/tab_real_data.tex, RQ5): speed S and retained objective reduction R on the large synthetic problem
      and the six real datasets (C=2048, lambda=8).
        S: the per-update time of exact NG with the precision cut (Truncated NG K=294) over that of the method, Numba,
           from fixed states (timing/results/20261212_115745_night2_full: stages n2a_* at C=2048, d=32 for the
           synthetic problem, n2b_* for the real data); the median over the three processes of the per-process ratio,
           each stage against the reference timed in the same stage.  BPM-NG runs with its precision cut.
        R: 100 (J_init - J) / (J_init - J_exact) per seed under the common learning-rate schedule, the median over the
           32 seeds (synthetic: seeds32 large_full, as in Figure 6; real data: realdata/results/20261211_184905_e2b_full).
  Table 4 (manuscript/tab_tuned_lr.tex, RQ6): the final J8 after the per-method learning-rate tuning, as the paired
      difference from tuned exact NG in percent, median over the 32 seeds; a dagger marks a 95% interval that contains
      zero (tuning/results/20261212_150353_e3eval_wide_full/paired_stats_e3_adopted.csv).
  experiments/rev1/tables/cited_values.json: the numbers of the three tables, the summary tables of the figures
      (figures/data/*.csv, except the per-prototype layout and the per-target times), the paired statistics of the
      large-scale run, the summary of the times to every target (tuning/results/20261212_160300_time_to_target), the memory
      measurements (timing/results/20261212_160609_e7_memory/summary.csv), the checks of the fixed-state times
      against directly timed learning (summary_warm.md of the timing run), the ratio of exact NG without and with
      the precision cut at the conditions of Figure 5, the comparisons of Scaled Sub-NG with BPM-NG at the same tau
      in E2a and E8, the long-horizon differences of E10, the values of Section 6 from the lambda sweep (E4) and the
      checks of the budget rules (lambda_tau/results: 20261212_130830_t7, 20261212_132140_t7a), and derived values
      that the text cites; the input of check_numbers.py.

Each table file holds only the tabular environment; the caption and label stay in the manuscript.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.tables.make_tables
"""
from __future__ import annotations

import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.rev1.common import read_jsonl
from experiments.rev1.figures import style
from experiments.rev1.figures.fig_subng_comparison import final_objectives

REV1 = style.REV1
HERE = Path(__file__).resolve().parent
LARGE = REV1 / "seeds32" / "results" / "20261211_164229_large_full"
E2B = REV1 / "realdata" / "results" / "20261211_184905_e2b_full"
E3 = REV1 / "tuning" / "results" / "20261212_150353_e3eval_wide_full"
TIMING = REV1 / "timing" / "results" / "20261212_115745_night2_full"
TIME_TO_TARGET = REV1 / "tuning" / "results" / "20261212_160300_time_to_target"
MEMORY = REV1 / "timing" / "results" / "20261212_160609_e7_memory"
REFERENCE_CUT = "Truncated NG K=294"  # exact NG with the precision cut at C=2048, lambda=8 (both stages)
UNCUT = " (uncut stage)"
LAMBDA = 8.0
C = 2048

# the order and names of Figure 7 (fig_time_to_target.py)
PROBLEMS = [("digits70k", "Digits70k", 784), ("fashion70k", "Fashion70k", 784), ("worms_64", "Worms64", 64),
            ("synthetic-large", "Synthetic", 32), ("birch1", "Birch1", 2), ("birch2", "Birch2", 2),
            ("worms_2", "Worms2", 2)]
SPEED_ROWS = [("BPM-NG tau=0.1 [cut]", r"BPM-NG, $\tau=0.1$"), ("BPM-NG tau=0.25 [cut]", r"BPM-NG, $\tau=0.25$"),
              ("Truncated NG K=15", r"Truncated NG, $K=15$"), ("Truncated NG K=25", r"Truncated NG, $K=25$"),
              ("Truncated NG K=49", r"Truncated NG, $K=49$"), ("PDE truncated NG K=15", r"PDE + truncation, $K=15$"),
              ("PDE truncated NG K=49", r"PDE + truncation, $K=49$")]
RETAINED_ROWS = [("BPM-NG tau=0.1", r"BPM-NG, $\tau=0.1$"), ("BPM-NG tau=0.25", r"BPM-NG, $\tau=0.25$"),
                 ("Truncated NG K=15", r"Truncated NG, $K=15$"), ("Truncated NG K=25", r"Truncated NG, $K=25$"),
                 ("Truncated NG K=49", r"Truncated NG, $K=49$")]
TUNED_ROWS = [("IPW-ODKM", r"IPW-ODKM ($\tau=0$)"), ("BPM-NG tau=0.1", r"BPM-NG, $\tau=0.1$"),
              ("BPM-NG tau=0.25", r"BPM-NG, $\tau=0.25$"), ("Scaled Sub-NG tau=0.1", r"Scaled Sub-NG, $\tau=0.1$"),
              ("Scaled Sub-NG tau=0.25", r"Scaled Sub-NG, $\tau=0.25$"), ("Truncated NG K=15", r"Truncated NG, $K=15$"),
              ("Truncated NG K=49", r"Truncated NG, $K=49$")]
FIGURE_SUMMARIES = ["fig_theory_mse", "fig_bpm_trajectories", "fig_subng_comparison", "fig_runtime_scaling",
                    "fig_speed_accuracy", "fig_lr_boundary"]


def probabilities(lam: float, tau: float) -> dict[str, float]:
    p_drop = math.exp(-1.0 / lam)
    p_keep = 1.0 - p_drop
    p_cand = p_keep + tau * (1.0 - p_keep)
    return dict(p_drop=p_drop, p_keep=p_keep, p_cand=p_cand)


def lambda_eff(lam: float, q: float) -> float:
    return -1.0 / math.log(1.0 - q + q * math.exp(-1.0 / lam))


def quartiles(values) -> tuple[float, float, float]:
    q1, q2, q3 = np.percentile(np.asarray(values, dtype=float), [25, 50, 75])
    return float(q1), float(q2), float(q3)


def signed(value: float, digits: int = 2) -> str:
    return f"{value:+.{digits}f}"


def write_tabular(name: str, lines: list[str]) -> Path:
    path = style.MANUSCRIPT_DIR / f"{name}.tex"
    path.parent.mkdir(parents=True, exist_ok=True)
    header = [f"% Generated by experiments/rev1/tables/make_tables.py from saved results; do not edit by hand."]
    path.write_text("\n".join(header + lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{name}: {path}")
    return path


# ------------------------------------------------------------------------------------------------------- Table 2


def table_target_matched() -> dict:
    runs = [row for row in read_jsonl(LARGE / "raw.jsonl") if row.get("final")]
    exact = {row["seed"]: row for row in runs if row["label"] == "Exact NG"}
    assert len(exact) == 32
    effective = [row for row in runs if row["label"] == "Exact NG lambda_eff"]
    q = probabilities(LAMBDA, 0.25)["p_cand"]
    lam_eff = lambda_eff(LAMBDA, q)
    assert all(abs(row["lam"] - lam_eff) < 1e-9 for row in effective) and len(effective) == 32
    assert abs(lam_eff - 24.6659) < 1e-4  # the metric key J24.6659
    metrics = [("J8", 2), ("J24.6659", 1), ("qe", 2)]
    absolute = {}
    for metric, _ in metrics:
        absolute[metric] = quartiles([exact[s]["final"][metric] for s in sorted(exact)])
    paired = pd.read_csv(LARGE / "paired_stats_large_targets.csv")
    versus_effective = pd.read_csv(LARGE / "paired_stats_large_vs_lambda_eff.csv")

    def lookup(frame: pd.DataFrame, method: str, metric: str) -> dict:
        row = frame[(frame["method"] == method) & (frame["metric"] == metric)]
        assert len(row) == 1, (method, metric)
        return row.iloc[0][["n", "median", "ci_low", "ci_high", "lower", "p", "p_holm"]].to_dict()

    rows = [("BPM-NG tau=0.25", r"BPM-NG, $\lambda=8$, $\tau=0.25$", r"$\boldsymbol G^{\mathrm{NG}}_{8}$"),
            ("Exact NG lambda_eff", r"Exact NG, $\lambda=24.67$", r"$\boldsymbol G^{\mathrm{NG}}_{24.67}$"),
            ("Scaled Sub-NG tau=0.25", r"Scaled Sub-NG, $\lambda=8$, $\tau=0.25$",
             r"$\boldsymbol G^{\mathrm{NG}}_{24.67}$"),
            ("Sub-NG tau=0.25", r"Sub-NG, $\lambda=8$, $\tau=0.25$", r"$q\boldsymbol G^{\mathrm{NG}}_{24.67}$")]
    lines = [r"\begin{tabular}{@{}llccc@{}}", r"\hline",
             r"Method & \makecell[l]{Conditional\\mean} & $\widehat J_{\mathrm{NG},8}$ & "
             r"$\widehat J_{\mathrm{NG},24.67}$ & \makecell{Quantization\\error} \\", r"\hline",
             r"\multicolumn{5}{@{}l}{\textit{Median [interquartile range] over 32 seeds}} \\"]
    cells = []
    for metric, digits in metrics:
        q1, q2, q3 = absolute[metric]
        cells.append(f"${q2:.{digits}f}\\ [{q1:.{digits}f},\\ {q3:.{digits}f}]$")
    lines.append(r"Exact NG, $\lambda=8$ & $\boldsymbol G^{\mathrm{NG}}_{8}$ & " + " & ".join(cells) + r" \\")
    lines.append(r"\multicolumn{5}{@{}l}{\textit{Paired difference from exact NG at $\lambda=8$ (\%): median "
                 r"[95\% bootstrap interval]}} \\")
    record = {"lambda_eff": lam_eff, "q": q, "absolute_exact_lambda8": {}, "difference_from_exact_lambda8": {},
              "difference_from_exact_lambda_eff": {}}
    for metric, _ in metrics:
        record["absolute_exact_lambda8"][metric] = dict(zip(("q1", "median", "q3"), absolute[metric]))
    for method, name, mean in rows:
        cells = []
        record["difference_from_exact_lambda8"][method] = {}
        record["difference_from_exact_lambda_eff"][method] = {}
        for metric, _ in metrics:
            stat = lookup(paired, method, metric)
            record["difference_from_exact_lambda8"][method][metric] = stat
            cells.append(f"${signed(stat['median'])}\\ [{signed(stat['ci_low'])},\\ {signed(stat['ci_high'])}]$")
            if method != "Exact NG lambda_eff":
                record["difference_from_exact_lambda_eff"][method][metric] = lookup(versus_effective, method, metric)
        lines.append(f"{name} & {mean} & " + " & ".join(cells) + r" \\")
    for metric, _ in metrics:  # exact NG at lambda=8 against exact NG at lambda_eff
        record["difference_from_exact_lambda_eff"].setdefault("Exact NG", {})[metric] = lookup(
            versus_effective, "Exact NG", metric)
    lines += [r"\hline", r"\end{tabular}"]
    write_tabular("tab_target_matched", lines)
    return record


# ------------------------------------------------------------------------------------------------------- Table 3


def per_update_ns(stages: tuple[str, str], keep) -> dict[str, dict[int, dict[str, float]]]:
    """"uncut" or "cut" -> process -> label -> median time per update (ns), for the records that keep() selects."""
    out: dict[str, dict[int, dict[str, float]]] = {}
    for stage in stages:
        kind = "cut" if stage.endswith("_cut_warm") else "uncut"
        by_process: dict[int, dict[str, float]] = defaultdict(dict)
        for record in read_jsonl(TIMING / f"raw_{stage}.jsonl"):
            if keep(record):
                assert record["label"] not in by_process[record["process"]], (stage, record["label"])
                by_process[record["process"]][record["label"]] = statistics.median(record["times_ns"])
        assert sorted(by_process) == [0, 1, 2], stage
        out[kind] = by_process
    return out


def speedups(times: dict[str, dict[int, dict[str, float]]]) -> dict[str, dict]:
    """S of every label against the reference timed in the same stage and process: the median over the processes of
    the per-process ratio.  Labels of the uncut stage that the cut stage also holds (IPW-ODKM) get UNCUT."""
    out = {}
    for kind in ("uncut", "cut"):
        by_process = times[kind]
        for label in sorted(by_process[0]):
            if label == REFERENCE_CUT:
                continue
            key = label + UNCUT if kind == "uncut" and label in times["cut"][0] else label
            ratios = [by_process[p][REFERENCE_CUT] / by_process[p][label] for p in sorted(by_process)]
            out[key] = dict(S_median=statistics.median(ratios), S_min=min(ratios), S_max=max(ratios),
                            us_median=statistics.median(by_process[p][label] for p in sorted(by_process)) / 1000.0)
    uncut = times["uncut"]
    ratios = [uncut[p]["Exact NG"] / uncut[p][REFERENCE_CUT] for p in sorted(uncut)]
    out["Exact NG (uncut) over exact NG with the cut"] = dict(ratio_median=statistics.median(ratios))
    return out


def retained(runs: list[dict], problem: str | None) -> dict[str, dict]:
    by: dict[str, dict[int, dict]] = defaultdict(dict)
    for row in runs:
        if problem is not None and row.get("problem_name") != problem:
            continue
        by[row["label"]][row["seed"]] = row
    exact = by["Exact NG"]
    assert len(exact) == 32, (problem, len(exact))
    out = {}
    reductions = []
    for seed, row in exact.items():
        initial, final = row["initial"]["J8"], row["final"]["J8"]
        assert initial > final, (problem, seed)
        reductions.append(100.0 * (initial - final) / initial)
    out["Exact NG"] = dict(reduction_percent_median=float(np.median(reductions)), seeds=len(exact))
    for label, by_seed in by.items():
        if label == "Exact NG":
            continue
        assert by_seed.keys() == exact.keys(), (problem, label)
        values = []
        for seed, row in by_seed.items():
            initial = exact[seed]["initial"]["J8"]
            assert row["initial"]["J8"] == initial
            values.append(100.0 * (initial - row["final"]["J8"]) / (initial - exact[seed]["final"]["J8"]))
        q1, q2, q3 = quartiles(values)
        out[label] = dict(R_median=q2, R_q1=q1, R_q3=q3, seeds=len(values))
    return out


def table_real_data() -> dict:
    large_runs = [row for row in read_jsonl(LARGE / "raw.jsonl") if row.get("final")]
    real_runs = [row for row in read_jsonl(E2B / "raw.jsonl") if row.get("final") and row.get("kind") not in (
        "trial", "best")]
    assert {(row.get("schedule") or {}).get("kind") for row in real_runs} == {"geometric"}
    record = {}
    for problem, _, dimension in PROBLEMS:
        if problem == "synthetic-large":
            times = per_update_ns(("n2a_warm", "n2a_cut_warm"),
                                  lambda r: (r["C"], r["d"], r["lam"]) == (C, 32, LAMBDA))
            objective = retained(large_runs, None)
        else:
            times = per_update_ns(("n2b_warm", "n2b_cut_warm"), lambda r, p=problem: r["dataset"] == p)
            assert all(r["d"] == dimension for r in read_jsonl(TIMING / "raw_n2b_cut_warm.jsonl")
                       if r["dataset"] == problem)
            objective = retained(real_runs, problem)
        record[problem] = dict(d=dimension, S=speedups(times), R=objective)
    header = " & ".join(name for _, name, _ in PROBLEMS)
    dims = " & ".join(str(d) for _, _, d in PROBLEMS)
    lines = [r"\begin{tabular}{@{}l" + "c" * len(PROBLEMS) + "@{}}", r"\hline", f" & {header} \\\\",
             f"Dimension $d$ & {dims} \\\\", r"\hline",
             r"\multicolumn{" + str(len(PROBLEMS) + 1) + r"}{@{}l}{\textit{Speedup per update over exact NG, $S$}} \\"]
    for label, name in SPEED_ROWS:
        cells = [f"{record[p]['S'][label]['S_median']:.2f}" for p, _, _ in PROBLEMS]
        lines.append(f"{name} & " + " & ".join(cells) + r" \\")
    lines += [r"\hline", r"\multicolumn{" + str(len(PROBLEMS) + 1) +
              r"}{@{}l}{\textit{Retained objective reduction under the common schedule, $R$ (\%)}} \\"]
    for label, name in RETAINED_ROWS:
        cells = []
        for p, _, _ in PROBLEMS:
            value = record[p]["R"][label]["R_median"]
            cells.append(f"${value:.1f}$" if abs(value) < 1000 else f"${value:.0f}$")
        lines.append(f"{name} & " + " & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}"]
    write_tabular("tab_real_data", lines)
    return record


# ------------------------------------------------------------------------------------------------------- Table 4


def table_tuned() -> dict:
    frame = pd.read_csv(E3 / "paired_stats_e3_adopted.csv")
    frame = frame[frame["reference"] == "Exact NG"]
    record = {}
    for _, row in frame.iterrows():
        record.setdefault(row["problem"], {}).setdefault(row["method"], {})[row["metric"]] = row[
            ["n", "median", "ci_low", "ci_high", "lower", "p", "p_holm"]].to_dict()
    header = " & ".join(name for _, name, _ in PROBLEMS)
    lines = [r"\begin{tabular}{@{}l" + "c" * len(PROBLEMS) + "@{}}", r"\hline", f"Method & {header} \\\\",
             r"\hline"]
    for label, name in TUNED_ROWS:
        cells = []
        for problem, _, _ in PROBLEMS:
            stat = record[problem][label]["J8"]
            assert stat["n"] == 32
            dagger = r"^{\dagger}" if stat["ci_low"] <= 0.0 <= stat["ci_high"] else ""
            cells.append(f"${signed(stat['median'])}{dagger}$")
        lines.append(f"{name} & " + " & ".join(cells) + r" \\")
    lines += [r"\hline", r"\end{tabular}"]
    write_tabular("tab_tuned_lr", lines)
    return record


# ------------------------------------------------------------------------------------------------- cited values


def figure_summaries() -> dict:
    out = {}
    for name in FIGURE_SUMMARIES:
        frame = pd.read_csv(style.DATA_DIR / f"{name}.csv")
        out[name] = [{k: v for k, v in row.items() if not (isinstance(v, float) and math.isnan(v))}
                     for row in frame.to_dict(orient="records")]
    return out


def time_to_target_summary() -> dict:
    """The tables of summary_time_to_target.md (time_to_target.py): per problem and method, the median largest f
    reached, the intervals of f where the method is faster than exact NG, and the range of the speed ratio there."""
    out: dict[str, dict] = {}
    problem = None
    for line in (TIME_TO_TARGET / "summary_time_to_target.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            problem = line[3:].strip()
            out[problem] = {}
        elif problem and line.startswith("| ") and not line.startswith("| method") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            method, reached, faster, ratio, us = cells
            entry = {"f_reached": float(reached), "faster_intervals": faster}
            if ratio != "-":
                low, high = ratio.split("-")
                entry.update(ratio_low=float(low), ratio_high=float(high))
            numbers = [u.strip() for u in us.split(",")]
            if numbers[0] != "-" and numbers[0] != "not measured":
                entry.update(numba_us=float(numbers[0]), numpy_us=float(numbers[1]))
            out[problem][method] = entry
    return out


def learning_checks() -> dict:
    """The checks of summary_warm.md (timing/summarize_warm.py): per label, the fixed-state per-update time times the
    number of updates over the directly timed learning time, on digits70k (52,500 updates) and on the large synthetic
    problem (C=2048, d=32, lambda=8, 12,000 updates); with the range over the labels without PDE."""
    sections = {"## Check against learning: digits70k": "digits70k",
                "## Check against learning: large synthetic data": "synthetic-large"}
    column = {"digits70k": "warm_over_learning", "synthetic-large": "warm_over_learning"}
    out: dict[str, dict] = {}
    current, header = None, None
    for line in (TIMING / "summary_warm.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = next((name for prefix, name in sections.items() if line.startswith(prefix)), None)
            header = None
            if current:
                out[current] = {"ratios": {}}
            continue
        if current is None or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if set(line) <= set("|:- "):
            continue
        row = dict(zip(header, cells))
        out[current]["ratios"][row["label"]] = float(row[column[current]])
    for problem, entry in out.items():
        plain = [v for label, v in entry["ratios"].items() if not label.startswith("PDE")]
        pde = [v for label, v in entry["ratios"].items() if label.startswith("PDE")]
        entry.update(without_pde_min=min(plain), without_pde_max=max(plain), labels=len(entry["ratios"]))
        if pde:
            entry.update(pde_min=min(pde), pde_max=max(pde))
    assert out.keys() == set(sections.values()), out.keys()
    return out


def exact_uncut_over_cut() -> dict:
    """Per-update time of exact NG without the precision cut over that with it (Truncated NG K=294), Numba, at the
    conditions of Figure 5 with C > 294 (median over the processes of the per-process ratio)."""
    out = {}
    conditions = [(c, 32) for c in (512, 2048, 8192)] + [(2048, d) for d in (4, 8, 128, 512)]
    for c, d in conditions:
        times = per_update_ns(("n2a_warm", "n2a_cut_warm"), lambda r, c=c, d=d: (r["C"], r["d"], r["lam"]) == (
            c, d, LAMBDA))
        out[f"C={c}, d={d}"] = speedups(times)["Exact NG (uncut) over exact NG with the cut"]["ratio_median"]
    values = list(out.values())
    return dict(by_condition=out, min=min(values), max=max(values))


def same_tau_comparisons() -> dict:
    """Scaled Sub-NG against BPM-NG at the same tau < 1 (paired_stats.py --same-tau): E2a (eight UCI datasets, C=32)
    and E8 (nine synthetic variations, C=32), final J8 and quantization error over 32 seeds."""
    sources = {"e2a": REV1 / "realdata" / "results" / "20261211_165004_e2a_full" / "paired_stats_e2a.csv",
               "e8": REV1 / "distributions" / "results" / "20261211_165739_e8_full" / "paired_stats_e8.csv"}
    out = {}
    for name, path in sources.items():
        frame = pd.read_csv(path)
        entry = {}
        for metric in ("J8", "qe"):
            rows = frame[(frame["table"] == f"{metric} vs BPM-NG at the same tau")
                         & frame["method"].str.startswith("Scaled Sub-NG") & ~frame["method"].str.endswith("tau=1")]
            assert (rows["n"] == 32).all()
            entry[metric] = dict(combinations=len(rows), problems=int(rows["problem"].nunique()),
                                 higher=int((rows["median"] > 0).sum()),
                                 higher_holm=int(((rows["median"] > 0) & (rows["p_holm"] < 0.05)).sum()),
                                 median_min=float(rows["median"].min()), median_max=float(rows["median"].max()))
        out[name] = entry
    return out


def long_horizon() -> dict:
    """E10 (120,000 updates, eight seeds): paired difference of the final J8 from exact NG at lambda=8, per
    initialization and schedule, for BPM-NG tau=0.25, exact NG at lambda_eff and Scaled Sub-NG tau=0.25."""
    frame = pd.read_csv(REV1 / "long_horizon" / "results" / "20261211_182854_e10_full" / "paired_stats_e10.csv")
    frame = frame[(frame["table"] == "J8 vs Exact NG")
                  & frame["method"].isin(["BPM-NG tau=0.25", "Exact NG lambda_eff", "Scaled Sub-NG tau=0.25"])]
    out: dict[str, dict] = {}
    for _, row in frame.iterrows():
        condition = row["problem"].split("[", 1)[1].rstrip("]")
        out.setdefault(condition, {})[row["method"]] = dict(median=row["median"], ci_low=row["ci_low"],
                                                            ci_high=row["ci_high"], lower=int(row["lower"]),
                                                            n=int(row["n"]))
    return out


def first_to_target() -> dict:
    """From the curves of every target (time_to_target.py, curves.csv): per problem, for BPM-NG tau=0.1 and 0.25, the
    number of targets f (grid 0.001, median over the seeds finite, i.e. at least 17 of 32 seeds reach f) that the method
    reaches before Truncated NG K=49, among the targets that both reach, and the largest such f."""
    curves = pd.read_csv(TIME_TO_TARGET / "curves.csv")
    curves = curves[curves["seeds_reached"] >= 17]
    out: dict[str, dict] = {}
    for problem, _, _ in PROBLEMS:
        table = curves[curves["problem"] == problem].pivot(index="f", columns="method", values="numba_s_median")
        for method in ("BPM-NG tau=0.1", "BPM-NG tau=0.25"):
            both = table[[method, "Truncated NG K=49"]].dropna()
            first = both.index[both[method] < both["Truncated NG K=49"]]
            out.setdefault(problem, {})[method] = dict(
                targets_both=int(len(both)), first=int(len(first)), largest_f_both=float(both.index.max()),
                largest_f_first=float(first.max()) if len(first) else None)
    return out


def candidate_counts() -> dict:
    """E11 (C=2048, lambda=8, 100,000 draws per sampler): the realized number of candidates against
    Binomial(C, p_cand(tau)), per tau and sampler."""
    out: dict[str, dict] = {}
    for row in read_jsonl(REV1 / "candidate_counts" / "results" / "20261211_184827_e11_full" / "raw.jsonl"):
        if "tau" not in row:
            continue
        sampler = "numba" if row["sampler"].startswith("numba") else "numpy"
        out.setdefault(f"tau={row['tau']:g}", {})[sampler] = dict(
            draws=row["draws"], mean=row["mean"], sd=math.sqrt(row["variance"]), binomial_mean=row["binomial_mean"],
            binomial_sd=row["binomial_sd"], above_3sd_percent=100 * row["above_3sd"],
            binomial_above_3sd_percent=100 * row["binomial_above_3sd"], total_variation=row["total_variation"])
    return out


def budget_rules() -> dict:
    """Values that Section 6 cites from the lambda sweep (E4) and the checks of the two budget rules (T7).

      speed_by_lambda: on the six synthetic problems of E4 (C in {256, 2048}, d in {8, 32, 128}), per lambda, the range
          over the problems of the speedup S at tau=0.1, and over all lambda the range of the median retained
          reduction R at tau=0.1 (percent); p_keep at lambda=2.
      time_rule: Numba rows of T7(a): over the configurations, the largest and the median of the largest error (percent)
          of the line through the times at tau=0.05 and 0.5 at the other five tau.
      error_rule: E4 and E2b without worms_64 (rho: the closed-form relative MSE from the first 64 inputs at the initial
          state): the successive-tau pairs within a source, problem and lambda in which the median R increased, the
          largest decrease among the other pairs (percentage points), the smallest median R where rho <= 0.1 and over
          all conditions (percent), and rho at tau=0.1, lambda=8 on worms_64, digits70k and fashion70k (E2b).
          worms_64 (E4 and E2b), reported apart: the same pair counts, the range of the median R where rho <= 0.1
          (percent), and the range over its lambda sweep and E2b of the median reduction by exact NG (percent of the
          initial objective).
      truncation_weight: the fraction of the total NG weight in the ranks that Truncated NG omits at C=2048, lambda=8.
    """
    t7 = pd.read_csv(REV1 / "lambda_tau" / "results" / "20261212_130830_t7" / "table.csv")
    t7a = pd.read_csv(REV1 / "lambda_tau" / "results" / "20261212_132140_t7a" / "table.csv")
    grids = t7[(t7["source"] == "E4") & t7["problem"].str.startswith("grid")]
    at_tau = grids[grids["tau"] == 0.1]
    speed = {f"lambda={lam:g}": dict(S_min=float(group["S"].min()), S_max=float(group["S"].max()))
             for lam, group in at_tau.groupby("lam")}
    speed_by_lambda = dict(per_lambda=speed, R_min_percent=100 * float(at_tau["R"].min()),
                           R_max_percent=100 * float(at_tau["R"].max()),
                           p_keep_lambda_2=probabilities(2.0, 0.0)["p_keep"])
    numba = t7a[t7a["engine"] == "Numba"]
    time_rule = dict(configurations=int(len(numba)), two_point_max_percent=float(numba["two_max_pct"].max()),
                     two_point_median_percent=float(numba["two_max_pct"].median()))
    def successive(frame: pd.DataFrame) -> tuple[int, int, float]:
        increased, pairs, largest_drop = 0, 0, 0.0
        for _, group in frame.groupby(["source", "problem", "lam"]):
            values = group.sort_values("tau")["R"].to_numpy()
            for before, after in zip(values[:-1], values[1:]):
                pairs += 1
                if after > before:
                    increased += 1
                else:
                    largest_drop = max(largest_drop, before - after)
        return increased, pairs, largest_drop

    kept = t7[t7["problem"] != "worms_64"]
    increased, pairs, largest_drop = successive(kept)
    e2b = t7[(t7["source"] == "E2b") & (t7["lam"] == LAMBDA) & (t7["tau"] == 0.1)].set_index("problem")
    worms = t7[t7["problem"] == "worms_64"]
    worms_increased, worms_pairs, _ = successive(worms)
    worms_reduction = worms.groupby(["source", "lam"])["exact_reduction_pct"].agg(["min", "max"])
    assert np.allclose(worms_reduction["min"], worms_reduction["max"])  # one exact NG reduction per run set
    low_rho = worms.loc[worms["rho"] <= 0.1, "R"]
    error_rule = dict(conditions=int(len(kept)), pairs=pairs, increased=increased,
                      largest_drop_points=100 * largest_drop,
                      R_min_rho_le_0p1_percent=100 * float(kept.loc[kept["rho"] <= 0.1, "R"].min()),
                      R_min_percent=100 * float(kept["R"].min()),
                      rho_tau_0p1={p: float(e2b.loc[p, "rho"]) for p in ("worms_64", "digits70k", "fashion70k")},
                      worms_64=dict(pairs=worms_pairs, increased=worms_increased,
                                    R_min_rho_le_0p1_percent=100 * float(low_rho.min()),
                                    R_max_rho_le_0p1_percent=100 * float(low_rho.max()),
                                    conditions_rho_le_0p1=int(low_rho.size),
                                    exact_reduction_min_percent=float(worms_reduction["min"].min()),
                                    exact_reduction_max_percent=float(worms_reduction["min"].max())))
    omitted = {f"K={k}": 100 * (math.exp(-k / LAMBDA) - math.exp(-C / LAMBDA)) / (1 - math.exp(-C / LAMBDA))
               for k in (15, 49)}
    return dict(speed_by_lambda=speed_by_lambda, time_rule=time_rule, error_rule=error_rule,
                truncation_weight_omitted_percent=omitted)


def derived() -> dict:
    out = {}
    knee = probabilities(LAMBDA, 0.1)
    out["representative_tau_0.1"] = dict(candidate_fraction_percent=100 * knee["p_cand"],
                                         expected_candidates=C * knee["p_cand"],
                                         reduction_percent=100 * (1 - knee["p_cand"]),
                                         ipw_fraction_percent=100 * knee["p_keep"])
    speed = pd.read_csv(style.DATA_DIR / "fig_speed_accuracy.csv")
    end = speed[(speed["t"] == 12000)].set_index("label")
    exact_s, bpm_s = end.loc["Exact NG", "seconds"], end.loc["BPM-NG tau=0.1", "seconds"]
    out["learning_time_at_12000"] = dict(exact_seconds=exact_s, bpm_seconds=bpm_s,
                                         time_ratio_percent=100 * bpm_s / exact_s,
                                         exact_J8_median=end.loc["Exact NG", "J8_median"],
                                         bpm_J8_median=end.loc["BPM-NG tau=0.1", "J8_median"])
    _, pairs = final_objectives()
    out["online_scaled_sub_ng_above_bpm"] = {k: int(v) for k, v in pairs.items()}
    return out


def main() -> None:
    values = {"table2_target_matched": table_target_matched(), "table3_real_data": table_real_data(),
              "table4_tuned": table_tuned(), "figures": figure_summaries(), "derived": derived(),
              "time_to_target": time_to_target_summary(),
              "memory": pd.read_csv(MEMORY / "summary.csv").to_dict(orient="records"),
              "paired_large": pd.read_csv(LARGE / "paired_stats_large_targets.csv").to_dict(orient="records"),
              "learning_checks": learning_checks(), "exact_uncut_over_cut": exact_uncut_over_cut(),
              "same_tau_comparisons": same_tau_comparisons(), "long_horizon": long_horizon(),
              "candidate_counts": candidate_counts(), "first_to_target": first_to_target(),
              "budget_rules": budget_rules()}
    path = HERE / "cited_values.json"
    path.write_text(json.dumps(values, indent=1, default=float), encoding="utf-8", newline="\n")
    print(f"cited values: {path}")


if __name__ == "__main__":
    main()
