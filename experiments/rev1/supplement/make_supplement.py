"""Tables, figures and cited values of the supplementary material of the revision (the supplementary material).

Reads saved results only and writes
  manuscript/supp/tab_s_<name>.tex   tabular environments (booktabs) whose captions and labels stay in the TeX, and
                                     complete longtables, which may break across pages, for the tables too tall or
                                     too many for the tops of the pages of their section: lambda_tau and time_model
                                     (S4), times_grid, times_problems and learning_check (S8), and
                                     s9_<family>-<exact|same> (S9); their labels are tab:S-<name with hyphens> and
                                     tab:S9-<family>-<exact|same>, and their caption is the macro \SuppCaption,
                                     which the TeX defines before each \input,
  manuscript/supp/fig_s_<name>.pdf   figures drawn at the text width of the supplement (article, 11 pt, A4, 25 mm
                                     margins: 455.24 pt), with PNG copies in figures/png and the plotted data in
                                     figures/data,
  experiments/rev1/supplement/supp_values.json   the values that the supplement text cites (input of check_numbers.py).

Sources (under experiments/rev1):
  S1  checks/results/20261212_151112_numba_equivalence; methods_numba.ng_cut and bpm_cut (ranks of the precision cut).
  S2  tuning/results: 20261211_163113_e3tune_full (first range), 20261212_145551_e3tune_wide_full (wider range),
      20261212_131417_e3tune_add_full (BPM-NG tau=0.25 on the benchmark data, first range); the adopted runs as
      recorded in 20261212_160300_time_to_target/config.json and 20261212_150353_e3eval_wide_full/adopted.json;
      paired_stats_e3_adopted.csv of the latter (quantization error with the tuned schedules).
  S3  realdata/results/20261211_165004_e2a_full (UCI, C=32), 20261211_184905_e2b_full (benchmark data, C=2048);
      data_cache (sizes and classes).
  S4  lambda_tau/results/20261212_130830_t7/table.csv (S, R and the closed-form relative MSE rho, medians over the
      seeds) and 20261212_132140_t7a/table.csv (affine model of the time per update).
  S5  figures/data/fig_lr_boundary.csv (the summary of lr_stability/results/20261211_170711_e5_full drawn in Figure 8).
  S6  long_horizon/results/20261211_182854_e10_full/paired_stats_e10.csv.
  S7  distributions/results/20261211_165739_e8_full/paired_stats_e8.csv.
  S8  timing/results: 20261212_115745_night2_full (Numba, fixed states), 20261211_145555_night1_full and
      20261212_111634_night2_full (NumPy), 20261212_154837_subcut_full (Sub-NG and Scaled Sub-NG with the precision
      cut), 20261212_160609_e7_memory (memory); tables/cited_values.json (fixed-state times against timed learning);
      tuning/results/20261212_160300_time_to_target/curves.csv (times to every target with the NumPy times).
  S9  every paired_stats_*.csv above, with seeds32/results 20261211_164000_online_full and 20261211_164229_large_full.
  S10 candidate_counts/results/20261211_184827_e11_full/raw.jsonl.

Times per update: the median over the three timing processes of the median over the timed batches of a process.

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.supplement.make_supplement
"""
from __future__ import annotations

import json
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

from experiments.rev1.common import read_jsonl
from experiments.rev1.figures import fig_time_to_target as ttt
from experiments.rev1.figures import style
from experiments.rev1.methods_numba import bpm_cut, ng_cut

R = style.REV1
HERE = Path(__file__).resolve().parent
SUPP = style.MANUSCRIPT_DIR / "supp"
TEXT_WIDTH_IN = 455.24411 / 72.27

CHECKS = R / "checks" / "results" / "20261212_151112_numba_equivalence"
TUNE = {"first": R / "tuning" / "results" / "20261211_163113_e3tune_full",
        "wide": R / "tuning" / "results" / "20261212_145551_e3tune_wide_full",
        "add": R / "tuning" / "results" / "20261212_131417_e3tune_add_full"}
EVALUATION_SEARCH = {"20261211_204658_e3eval_full": "first", "20261212_150353_e3eval_wide_full": "wide",
                     "20261212_133646_e3eval_add_full": "add"}
SEARCH_SPACE = {"first": {"eta0": (1e-3, 2.0), "ratio": (1e-3, 1.0)},
                "add": {"eta0": (1e-3, 2.0), "ratio": (1e-3, 1.0)},
                "wide": {"eta0": (1e-4, 10.0), "ratio": (1e-4, 1.0)}}
E3 = R / "tuning" / "results" / "20261212_150353_e3eval_wide_full"
TIME_TO_TARGET = R / "tuning" / "results" / "20261212_160300_time_to_target"
E2A = R / "realdata" / "results" / "20261211_165004_e2a_full"
E2B = R / "realdata" / "results" / "20261211_184905_e2b_full"
T7 = R / "lambda_tau" / "results" / "20261212_130830_t7"
T7A = R / "lambda_tau" / "results" / "20261212_132140_t7a"
E5 = R / "figures" / "data" / "fig_lr_boundary.csv"
E10 = R / "long_horizon" / "results" / "20261211_182854_e10_full"
E8 = R / "distributions" / "results" / "20261211_165739_e8_full"
ONLINE = R / "seeds32" / "results" / "20261211_164000_online_full"
LARGE = R / "seeds32" / "results" / "20261211_164229_large_full"
WARM = R / "timing" / "results" / "20261212_115745_night2_full"
NUMPY_FIRST = R / "timing" / "results" / "20261211_145555_night1_full"
NUMPY_CUT = R / "timing" / "results" / "20261212_111634_night2_full"
SUBCUT = R / "timing" / "results" / "20261212_154837_subcut_full"
MEMORY = R / "timing" / "results" / "20261212_160609_e7_memory"
E11 = R / "candidate_counts" / "results" / "20261211_184827_e11_full"
CITED = R / "tables" / "cited_values.json"
DATA_CACHE = R / "data_cache"

LAMBDA = 8.0
# the order of Table 3 (decreasing dimension)
LARGE_PROBLEMS = [("digits70k", "Digits70k", 784), ("fashion70k", "Fashion70k", 784), ("worms_64", "Worms64", 64),
                  ("synthetic-large", "Synthetic", 32), ("birch1", "Birch1", 2), ("birch2", "Birch2", 2),
                  ("worms_2", "Worms2", 2)]
BENCHMARK = [p for p in LARGE_PROBLEMS if p[0] != "synthetic-large"]
UCI = [("ecoli", "Ecoli"), ("glass", "Glass"), ("ionosphere", "Ionosphere"), ("sonar", "Sonar"),
       ("statlog", "Statlog"), ("wdbc", "WDBC"), ("wine", "Wine"), ("yeast", "Yeast")]
E8_CONDITIONS = [("e8-0", "Original", 4, "equal", 0.0, 8), ("e8-1", "Center norm 1", 1, "equal", 0.0, 8),
                 ("e8-2", "Center norm 2", 2, "equal", 0.0, 8),
                 ("e8-3", r"Weights $\propto k^{-1}$", 4, r"$\propto k^{-1}$", 0.0, 8),
                 ("e8-4", r"Weights $\propto k^{-2}$", 4, r"$\propto k^{-2}$", 0.0, 8),
                 ("e8-5", r"Noise 10\%", 4, "equal", 0.1, 8), ("e8-6", r"Noise 30\%", 4, "equal", 0.3, 8),
                 ("e8-7", r"$d=32$", 4, "equal", 0.0, 32), ("e8-8", r"$d=128$", 4, "equal", 0.0, 128)]
E10_INITS = [("pool", "Sampled"), ("kmeans++", "$k$-means++"), ("box", "Uniform")]
E10_SCHEDULES = [("geometric", "Geom."), ("inverse", "Inv."), ("constant", "Const.")]
TAUS_C32 = (0.0, 0.25, 0.5, 0.75)


# --------------------------------------------------------------------------------------------------------- helpers


def method_tex(label: str) -> str:
    label = label.replace(" [cut]", "")
    match = re.fullmatch(r"(BPM-NG|Sub-NG|Scaled Sub-NG) tau=([0-9.]+)", label)
    if match:
        return f"{match.group(1)}, $\\tau={match.group(2)}$"
    match = re.fullmatch(r"(Truncated NG|PDE truncated NG) K=(\d+)", label)
    if match:
        name = "Truncated NG" if match.group(1) == "Truncated NG" else "PDE + truncation"
        return f"{name}, $K={match.group(2)}$"
    if label == "Exact NG lambda_eff":
        return r"Exact NG, $\lambda=24.67$"
    assert label in ("Exact NG", "IPW-ODKM", "ODKM", "OKM"), label
    return label


def problem_tex(problem: str) -> str:
    names = {p: name for p, name, _ in LARGE_PROBLEMS}
    names.update(dict(UCI))
    names.update({p: name for p, name, *_ in E8_CONDITIONS})
    names.update({"synthetic": r"Synthetic ($C=32$)", "digits": r"Digits ($C=32$)",
                  "synthetic-large": r"Synthetic ($C=2048$)"})
    match = re.fullmatch(r"long-C2048-d32 \[(.+), (.+)\]", problem)
    if match:
        init = dict(E10_INITS)[match.group(1)]
        schedule = {"geometric": "geometric", "inverse": "inverse", "constant": "constant"}[match.group(2)]
        return f"{init}, {schedule}"
    return names[problem]


def clean(value: float, digits: int) -> float:
    value = round(float(value), digits)
    return 0.0 if value == 0 else value


def signed(value: float, digits: int = 2) -> str:
    return f"${clean(value, digits):+.{digits}f}$"


def plain(value: float, digits: int) -> str:
    return f"${clean(value, digits):.{digits}f}$"


def significant(value: float, digits: int = 3) -> str:
    """value with `digits` significant figures (TeX math); a power of ten below 1e-3 and from 1e5."""
    value = float(value)
    if value == 0:
        return "$0$"
    exponent = math.floor(math.log10(abs(value)))
    if exponent < -3 or exponent > 4:
        mantissa = value / 10 ** exponent
        return f"${mantissa:.{digits - 1}f}\\times10^{{{exponent}}}$"
    decimals = max(digits - 1 - exponent, 0)
    return f"${value:.{decimals}f}$"


def count(n: int) -> str:
    """an integer with thin-space-free thousands commas (TeX math)."""
    return f"${int(n):,}$".replace(",", "{,}")


def dagger(row) -> str:
    return r"$^{\dagger}$" if row["ci_low"] <= 0.0 <= row["ci_high"] else ""


def p_text(p: float) -> str:
    """p with three decimals; four where rounding to three would move it across 0.05 (0.0495 is not shown as 0.050)."""
    if p < 0.001:
        return "$<0.001$"
    if (p < 0.05) != (round(p, 3) < 0.05):
        return f"${p:.4f}$"
    return f"${p:.3f}$"


def write_table(name: str, lines: list[str]) -> Path:
    SUPP.mkdir(parents=True, exist_ok=True)
    path = SUPP / f"tab_s_{name}.tex"
    header = ["% Generated by experiments/rev1/supplement/make_supplement.py from saved results; do not edit by hand."]
    path.write_text("\n".join(header + lines) + "\n", encoding="utf-8", newline="\n")
    print(f"tab_s_{name}: {path}")
    return path


def save_figure(fig: plt.Figure, name: str, data: pd.DataFrame) -> Path:
    style.assert_min_fontsize(fig)
    style.assert_text_inside(fig)
    for directory in (SUPP, style.PNG_DIR, style.DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    pdf = SUPP / f"fig_s_{name}.pdf"
    fig.savefig(pdf, metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(style.PNG_DIR / f"fig_s_{name}.png", dpi=400)
    data.to_csv(style.DATA_DIR / f"fig_s_{name}.csv", index=False, lineterminator="\n")
    width, height = fig.get_size_inches()
    plt.close(fig)
    print(f"fig_s_{name}: {width:.4f} x {height:.4f} in -> {pdf}")
    return pdf


def paired(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    assert set(frame.columns) >= {"problem", "method", "reference", "metric", "n", "median", "ci_low", "ci_high",
                                  "lower", "p", "p_holm", "table"}, path
    return frame


def one(frame: pd.DataFrame, **match) -> pd.Series:
    rows = frame
    for key, value in match.items():
        rows = rows[rows[key] == value]
    assert len(rows) == 1, (match, len(rows))
    return rows.iloc[0]


def same_tau_reference(method: str) -> str:
    tau = re.fullmatch(r"(?:Sub-NG|Scaled Sub-NG) tau=([0-9.]+)", method).group(1)
    return f"BPM-NG tau={tau}"


def summary(values) -> dict:
    values = [float(v) for v in values]
    return dict(min=min(values), max=max(values), median=statistics.median(values), count=len(values))


# ------------------------------------------------------------------------------------- S1: implementation details


def s1_implementation() -> dict:
    checks = list(read_jsonl(CHECKS / "checks.jsonl"))
    assert checks and all(c["passed"] for c in checks)
    numba_numpy = [c["max_abs_difference"] for c in checks if c["check"].startswith(("N1/N2", "N4"))]
    pde = [c for c in checks if c["check"].startswith("N3")]
    cut_numpy = [c["max_abs_difference"] for c in checks if c["check"].startswith("N7 NumPy")]
    cut_compiled = [c for c in checks if c["check"].startswith("N7 compiled")]
    record = dict(numba_vs_numpy_max=max(numba_numpy), numba_vs_numpy_checks=len(numba_numpy),
                  pde_bitwise_checks=len(pde),
                  pde_coordinates_fraction={re.search(r"K=(\d+)", c["check"]).group(1): c["coordinates_fraction"]
                                            for c in pde},
                  cut_numpy_500_max=max(cut_numpy),
                  cut_compiled_relative_gap_max=max(c["relative_gap"] for c in cut_compiled),
                  cut_compiled_prototype_max=max(c["max_abs_prototype_difference"] for c in cut_compiled),
                  cut_compiled_checks=len(cut_compiled))
    lams = (2.0, 4.0, 8.0, 16.0, 32.0)
    taus = (0.05, 0.1, 0.15, 0.2, 0.25, 0.5, 0.75)
    lines = [r"\begin{tabular}{@{}rrr" + "r" * len(taus) + "@{}}", r"\toprule",
             r" & & & \multicolumn{" + str(len(taus)) + r"}{c}{BPM-NG, $K'$ at $\tau=$} \\",
             r"\cmidrule(l){4-" + str(3 + len(taus)) + "}",
             r"$\lambda$ & $p^{\mathrm{keep}}$ & Exact NG, $K$ & " + " & ".join(f"${t:g}$" for t in taus) + r" \\",
             r"\midrule"]
    record["ranks"] = {}
    for lam in lams:
        p_keep = 1.0 - math.exp(-1.0 / lam)
        k = ng_cut(lam)
        kprime = [bpm_cut(lam, t) for t in taus]
        record["ranks"][f"{lam:g}"] = dict(p_keep=p_keep, K=k, K_prime=dict(zip((f"{t:g}" for t in taus), kprime)))
        lines.append(f"${lam:g}$ & {plain(p_keep, 3)} & ${k}$ & " + " & ".join(f"${v}$" for v in kprime) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("precision_cut", lines)
    return record


# ------------------------------------------------------------------------------------------- S2: tuned schedules

TUNED_METHODS = ["Exact NG", "Exact NG lambda_eff", "IPW-ODKM", "BPM-NG tau=0.1", "BPM-NG tau=0.25",
                 "Scaled Sub-NG tau=0.1", "Scaled Sub-NG tau=0.25", "Truncated NG K=15", "Truncated NG K=49"]


def s2_tuning() -> dict:
    best: dict[tuple[str, str], dict[str, dict]] = defaultdict(dict)
    for search, run in TUNE.items():
        for row in read_jsonl(run / "raw.jsonl"):
            if row.get("kind") == "best":
                problem = row["problem"].get("name", "synthetic-large")
                assert search not in best[(problem, row["label"])]
                best[(problem, row["label"])][search] = row
    adopted: dict[tuple[str, str], str] = {}
    for key, run in json.loads((TIME_TO_TARGET / "config.json").read_text(encoding="utf-8"))["used"].items():
        problem, label = key.split(" / ")
        adopted[(problem, label)] = EVALUATION_SEARCH[run]
    for key, run in json.loads((E3 / "adopted.json").read_text(encoding="utf-8"))["adopted"].items():
        problem, label = key.split("/", 1)
        assert adopted.get((problem, label), EVALUATION_SEARCH[run]) == EVALUATION_SEARCH[run], key
        adopted[(problem, label)] = EVALUATION_SEARCH[run]
    first_trial: dict[tuple[str, str, str], float] = {}
    for search, run in TUNE.items():
        for row in read_jsonl(run / "raw.jsonl"):
            if row.get("kind") == "trial" and row["index"] == 0:
                assert row["eta0"] == 0.08 and row["ratio"] == 0.125  # the common schedule
                first_trial[(row["problem"].get("name", "synthetic-large"), row["label"], search)] = row["value"]
    record: dict = {"schedules": {}, "at_bound": []}
    cells: dict[tuple[str, str], dict[str, str]] = {}
    for problem, name, _ in LARGE_PROBLEMS:
        for label in TUNED_METHODS:
            if (problem, label) not in adopted:
                assert label == "Exact NG lambda_eff" and problem != "synthetic-large", (problem, label)
                continue
            search = adopted[(problem, label)]
            row = best[(problem, label)][search]
            space = SEARCH_SPACE[search]
            texts = {}
            for key in ("eta0", "ratio"):
                low, high = space[key]
                at_bound = abs(math.log10(row[key] / low)) < 0.05 or abs(math.log10(row[key] / high)) < 0.05
                if at_bound:
                    record["at_bound"].append(dict(problem=problem, method=label, parameter=key, value=row[key],
                                                   search=search))
                marks = (r"\mathrm{w}" if search == "wide" else "") + ("*" if at_bound else "")
                texts[key] = significant(row[key]) + (f"$^{{{marks}}}$" if marks else "")
            cells[(problem, label)] = texts
            other = {s_: r_["value"] for s_, r_ in best[(problem, label)].items() if s_ != search}
            common = first_trial[(problem, label, search)]
            record["schedules"][f"{problem}/{label}"] = dict(search=search, eta0=row["eta0"], ratio=row["ratio"],
                                                            value=row["value"], best_trial=row["index"],
                                                            common_schedule_value=common,
                                                            improvement_pct=100 * (1 - row["value"] / common),
                                                            other_search_values=other)
    lines = [r"\begin{tabular}{@{}l" + "r" * len(LARGE_PROBLEMS) + "@{}}", r"\toprule",
             "Method & " + " & ".join(name for _, name, _ in LARGE_PROBLEMS) + r" \\", r"\midrule"]
    for index, (key, title) in enumerate((("eta0", r"Initial learning rate $\eta_0$"),
                                          ("ratio", r"Ratio $\eta_{\mathrm{end}}/\eta_0$"))):
        if index:
            lines.append(r"\addlinespace")
        lines.append(r"\multicolumn{" + str(1 + len(LARGE_PROBLEMS)) + r"}{@{}l}{\textit{" + title + r"}} \\*")
        for label in TUNED_METHODS:
            row_cells = [cells[(problem, label)][key] if (problem, label) in cells else "--"
                         for problem, _, _ in LARGE_PROBLEMS]
            lines.append(f"{method_tex(label)} & " + " & ".join(row_cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("tuned_schedules", lines)
    improvements = [v["improvement_pct"] for v in record["schedules"].values()]
    record["schedule_count"] = len(record["schedules"])
    record["improvement_pct"] = summary(improvements)
    record["searches"] = {search: sum(1 for (p_, l_), s_ in best.items() if search in s_) for search in TUNE}
    record["wide_adopted"] = sorted(k for k, v in record["schedules"].items() if v["search"] == "wide")

    stats = paired(E3 / "paired_stats_e3_adopted.csv")
    qe = stats[(stats["metric"] == "qe") & (stats["reference"] == "Exact NG")]
    rows = ["IPW-ODKM", "BPM-NG tau=0.1", "BPM-NG tau=0.25", "Scaled Sub-NG tau=0.1", "Scaled Sub-NG tau=0.25",
            "Truncated NG K=15", "Truncated NG K=49", "Exact NG lambda_eff"]
    lines = [r"\begin{tabular}{@{}l" + "r" * len(LARGE_PROBLEMS) + "@{}}", r"\toprule",
             "Method & " + " & ".join(name for _, name, _ in LARGE_PROBLEMS) + r" \\", r"\midrule"]
    record["qe_vs_exact"] = {}
    for label in rows:
        cells = []
        for problem, _, _ in LARGE_PROBLEMS:
            match = qe[(qe["problem"] == problem) & (qe["method"] == label)]
            if match.empty:
                assert label == "Exact NG lambda_eff"
                cells.append("--")
                continue
            row = match.iloc[0]
            record["qe_vs_exact"][f"{problem}/{label}"] = row[["median", "ci_low", "ci_high", "lower", "p_holm"]].to_dict()
            cells.append(signed(row["median"]) + dagger(row))
        lines.append(f"{method_tex(label)} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("tuned_qe", lines)
    for label in ("BPM-NG tau=0.1", "BPM-NG tau=0.25", "Truncated NG K=49", "Truncated NG K=15", "IPW-ODKM"):
        values = [record["qe_vs_exact"][f"{p}/{label}"]["median"] for p, _, _ in LARGE_PROBLEMS]
        record[f"qe_summary/{label}"] = summary(values) | dict(below=sum(v < 0 for v in values))
    two_d = [p for p, _, d in LARGE_PROBLEMS if d == 2]
    for label in ("BPM-NG tau=0.1", "BPM-NG tau=0.25"):
        record[f"qe_two_d/{label}"] = summary(record["qe_vs_exact"][f"{p}/{label}"]["median"] for p in two_d)
        record[f"qe_other/{label}"] = summary(record["qe_vs_exact"][f"{p}/{label}"]["median"]
                                               for p, _, d in LARGE_PROBLEMS if d != 2)
    return record


# ------------------------------------------------------------------------------------------- S3: datasets, real data


def s3_real_data() -> dict:
    record: dict = {"datasets": {}}
    dims: dict[str, set] = defaultdict(set)
    for row in read_jsonl(E2A / "raw.jsonl"):
        if row.get("final"):
            dims[row["problem_name"]].add(int(row["dimension"]))
    lines = [r"\begin{tabular}{@{}lrrrrrr@{}}", r"\toprule",
             r"Dataset & Points & $d$ & Classes & Training & Updates & Evaluation \\", r"\midrule",
             r"\multicolumn{7}{@{}l}{\textit{UCI datasets, $C=32$}} \\*"]
    for name, title in UCI:
        data = np.load(DATA_CACHE / f"{name}.data.npy", mmap_mode="r")
        labels = np.load(DATA_CACHE / f"{name}.labels.npy")
        n, d_raw = data.shape
        test = math.ceil(0.25 * n)
        d_used = sorted(dims[name])
        d_text = f"${d_used[0]}$" if len(d_used) == 1 else f"${d_used[0]}$--${d_used[-1]}$"
        record["datasets"][name] = dict(n=n, d_raw=d_raw, d=d_used, classes=int(np.unique(labels).size),
                                        train=n - test, evaluation=test)
        lines.append(f"{title} & {count(n)} & {d_text} & ${np.unique(labels).size}$ & {count(n - test)} & "
                     f"{count(12000)} & {count(test)}" + r" \\")
    lines.append(r"\addlinespace")
    lines.append(r"\multicolumn{7}{@{}l}{\textit{Benchmark datasets, $C=2048$}} \\*")
    updates = json.loads((E2B / "config.json").read_text(encoding="utf-8"))["updates"]
    for name, title, d in BENCHMARK:
        data = np.load(DATA_CACHE / f"{name}.data.npy", mmap_mode="r")
        labels = np.load(DATA_CACHE / f"{name}.labels.npy")
        n = data.shape[0]
        assert data.shape[1] == d
        test = math.ceil(0.25 * n)
        record["datasets"][name] = dict(n=n, d=d, classes=int(np.unique(labels).size), train=n - test,
                                        evaluation=min(2048, test))
        assert updates[name] == n - test, (name, updates[name], n - test)
        lines.append(f"{title} & {count(n)} & ${d}$ & ${np.unique(labels).size}$ & {count(n - test)} & "
                     f"{count(updates[name])} & {count(min(2048, test))}" + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("datasets", lines)

    # UCI: every method against exact NG (BPM-NG at tau = 1)
    e2a = paired(E2A / "paired_stats_e2a.csv")
    methods = ([f"BPM-NG tau={t:g}" for t in TAUS_C32] + [f"Sub-NG tau={t:g}" for t in TAUS_C32]
               + [f"Scaled Sub-NG tau={t:g}" for t in TAUS_C32] + ["Truncated NG K=15", "Truncated NG K=25"])
    record["uci_vs_exact"] = matrix_table("uci_vs_exact", e2a, "BPM-NG tau=1", methods, UCI, ["J8"])
    record["uci_same_tau"] = same_tau_table("uci_same_tau", e2a, UCI)
    e2b = paired(E2B / "paired_stats_e2b.csv")
    methods = ([f"BPM-NG tau={t:g}" for t in (0.0, 0.05, 0.1, 0.25, 0.5)] + ["Sub-NG tau=0.1", "Sub-NG tau=0.25",
               "Scaled Sub-NG tau=0.1", "Scaled Sub-NG tau=0.25"] + [f"Truncated NG K={k}" for k in (15, 25, 49, 73)])
    record["benchmark_vs_exact"] = matrix_table("benchmark_vs_exact", e2b, "Exact NG", methods,
                                                [(p, name) for p, name, _ in BENCHMARK], ["J8", "qe"])
    return record


def matrix_table(name: str, frame: pd.DataFrame, reference: str, methods: list[str],
                 problems: list[tuple[str, str]], metrics: list[str]) -> dict:
    """Rows: methods (one block per metric); columns: problems; cells: median paired difference (%) from the
    reference, with a dagger when the 95% interval contains zero."""
    titles = {"J8": r"Final NG objective $\widehat J_{\mathrm{NG},8}$", "qe": "Final quantization error"}
    lines = [r"\begin{tabular}{@{}l" + "r" * len(problems) + "@{}}", r"\toprule",
             "Method & " + " & ".join(title for _, title in problems) + r" \\", r"\midrule"]
    record: dict = {}
    for index, metric in enumerate(metrics):
        if len(metrics) > 1:
            if index:
                lines.append(r"\addlinespace")
            lines.append(r"\multicolumn{" + str(len(problems) + 1) + r"}{@{}l}{\textit{" + titles[metric] + r"}} \\*")
        for method in methods:
            cells = []
            for problem, _ in problems:
                row = one(frame, problem=problem, method=method, metric=metric, reference=reference)
                record[f"{metric}/{problem}/{method}"] = row[["median", "ci_low", "ci_high", "lower", "n",
                                                              "p_holm"]].to_dict()
                cells.append(signed(row["median"]) + dagger(row))
            lines.append(f"{method_tex(method)} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table(name, lines)
    return record


def same_tau_table(name: str, frame: pd.DataFrame, problems: list[tuple[str, str]]) -> dict:
    """Scaled Sub-NG against BPM-NG at the same tau: rows problems, columns tau x (J8, quantization error)."""
    lines = [r"\begin{tabular}{@{}l" + "rr" * len(TAUS_C32) + "@{}}", r"\toprule",
             " & " + " & ".join(r"\multicolumn{2}{c}{$\tau=" + f"{t:g}" + "$}" for t in TAUS_C32) + r" \\",
             "".join(r"\cmidrule(l){" + f"{2 + 2 * i}-{3 + 2 * i}" + "}" for i in range(len(TAUS_C32))),
             "Data & " + " & ".join([r"$\widehat J_{\mathrm{NG},8}$ & QE"] * len(TAUS_C32)) + r" \\", r"\midrule"]
    record: dict = {}
    for problem, title in problems:
        cells = []
        for tau in TAUS_C32:
            for metric in ("J8", "qe"):
                row = one(frame, problem=problem, method=f"Scaled Sub-NG tau={tau:g}", metric=metric,
                          reference=f"BPM-NG tau={tau:g}")
                record[f"{metric}/{problem}/{tau:g}"] = row[["median", "ci_low", "ci_high", "lower", "n",
                                                             "p_holm"]].to_dict()
                cells.append(signed(row["median"]) + dagger(row))
        lines.append(f"{title} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table(name, lines)
    j8 = [v for k, v in record.items() if k.startswith("J8/")]
    qe = [v for k, v in record.items() if k.startswith("qe/")]
    record["summary"] = dict(J8_median=summary(v["median"] for v in j8), qe_median=summary(v["median"] for v in qe),
                             J8_p_holm_max=max(v["p_holm"] for v in j8), qe_p_holm_max=max(v["p_holm"] for v in qe),
                             J8_positive=sum(v["median"] > 0 for v in j8), qe_positive=sum(v["median"] > 0 for v in qe),
                             combinations=len(j8))
    return record


# ---------------------------------------------------------------------------------------- S4: lambda and tau


GRIDS = [(f"grid-C{c}-d{d}", c, d) for c in (256, 2048) for d in (8, 32, 128)]


def s4_lambda_tau() -> dict:
    table = pd.read_csv(T7 / "table.csv")
    record: dict = {}
    # Figure S1 (a): S at tau = 0.1 against lambda; (b): R against rho.
    colours = {8: "#E69F00", 32: "#0072B2", 128: "#009E73"}
    markers = {8: "s", 32: "o", 128: "^"}
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH_IN, 2.55), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.06, wspace=0.08)
    ax = axes[0]
    plotted = []
    for problem, c, d in GRIDS:
        sub = table[(table["source"] == "E4") & (table["problem"] == problem) & (table["tau"] == 0.1)].sort_values("lam")
        assert list(sub["lam"]) == [2.0, 4.0, 8.0, 16.0, 32.0], problem
        ax.plot(sub["lam"], sub["S"], color=colours[d], marker=markers[d], linestyle="-" if c == 2048 else "--",
                markersize=4.2, markerfacecolor=colours[d] if c == 2048 else "white", linewidth=1.2)
        plotted.append(sub.assign(panel="a"))
    ax.axhline(1.0, color="0.35", linestyle=":", linewidth=1.0)
    ax.set_xscale("log", base=2)
    ax.set_xticks([2, 4, 8, 16, 32], ["2", "4", "8", "16", "32"])
    ax.minorticks_off()
    ax.set_ylim(0, 8)
    ax.set_xlabel(r"Neighborhood scale, $\lambda$")
    ax.set_ylabel(r"Speedup over exact NG, $S$ ↑")
    ax.grid(axis="y")
    style.clean_axes(ax)
    style.panel_label(ax, "(a)", x=-0.16)
    handles = [Line2D([], [], color=colours[d], marker=markers[d], linestyle="-", markersize=4.2) for d in (8, 32, 128)]
    handles += [Line2D([], [], color="0.3", linestyle="-", marker="o", markersize=4.2),
                Line2D([], [], color="0.3", linestyle="--", marker="o", markerfacecolor="white", markersize=4.2)]
    ax.legend(handles, [r"$d=8$", r"$d=32$", r"$d=128$", r"$C=2048$", r"$C=256$"], loc="upper left", ncol=2,
              handlelength=2.0, columnspacing=0.9, handletextpad=0.4, borderaxespad=0.2)

    ax = axes[1]
    lam_colour = dict(zip((2.0, 4.0, 8.0, 16.0, 32.0), plt.get_cmap("viridis")(np.linspace(0.0, 0.85, 5))))
    check = table[table["problem"] != "worms_64"]
    for (source, problem, lam), sub in check.groupby(["source", "problem", "lam"], sort=True):
        sub = sub.sort_values("tau")
        filled = source == "E4"
        ax.plot(sub["rho"], 100 * sub["R"], color=lam_colour[lam], linewidth=0.7, alpha=0.8,
                marker="o" if filled else "s", markersize=3.4,
                markerfacecolor=lam_colour[lam] if filled else "white", markeredgewidth=0.8)
    plotted.append(check.assign(panel="b"))
    ax.axvline(0.1, color="0.35", linestyle=":", linewidth=1.0)
    ax.set_xlim(0, 0.85)
    ax.set_ylim(84, 102)
    ax.set_yticks([85, 90, 95, 100])
    ax.set_xlabel(r"Relative MSE before learning, $\rho$")
    ax.set_ylabel(r"Retained reduction, $R$ (%) ↑")
    ax.grid(axis="y")
    style.clean_axes(ax)
    style.panel_label(ax, "(b)", x=-0.16)
    handles = [Line2D([], [], color=lam_colour[lam], marker="o", linestyle="-", markersize=3.4, linewidth=0.7)
               for lam in lam_colour]
    handles.append(Line2D([], [], color="0.3", marker="s", markerfacecolor="white", linestyle="none", markersize=3.4))
    # right of the dotted line at rho = 0.1 (x = 0.1 / 0.85 of the axes width), below the curves
    ax.legend(handles, [rf"$\lambda={lam:g}$" for lam in lam_colour] + ["Benchmark"], loc="lower left", ncol=3,
              bbox_to_anchor=(0.14, 0.0), handlelength=1.6, columnspacing=0.8, handletextpad=0.4, borderaxespad=0.2)
    save_figure(fig, "lambda_tau", pd.concat(plotted, ignore_index=True))

    # Table (a longtable, too tall for the top of a page): rho, S and R for every condition.
    taus = (0.05, 0.1, 0.25, 0.5)
    header = [" & & " + " & ".join(r"\multicolumn{3}{c}{$\tau=" + f"{t:g}" + "$}" for t in taus) + r" \\",
              "".join(r"\cmidrule(l){" + f"{3 + 3 * i}-{5 + 3 * i}" + "}" for i in range(len(taus))),
              r"Data & $\lambda$ & " + " & ".join([r"$\rho$ & $S$ & $R$"] * len(taus)) + r" \\"]
    lines = []
    blocks = [("E4", r"Synthetic mixtures ($C$, $d$), eight seeds", [(p, f"${c}$, ${d}$") for p, c, d in GRIDS]),
              ("E4", r"Digits70k and Worms64 ($C=2048$), eight seeds",
               [("digits70k", "Digits70k"), ("worms_64", r"Worms64$^{\ddagger}$")]),
              ("E2b", r"Benchmark datasets ($C=2048$), 32 seeds",
               [(p, name + (r"$^{\ddagger}$" if p == "worms_64" else "")) for p, name, _ in BENCHMARK])]
    for block, (source, heading, problems) in enumerate(blocks):
        if block:
            lines.append(r"\addlinespace")
        lines.append(r"\multicolumn{" + str(2 + 3 * len(taus)) + r"}{@{}l}{\textit{" + heading + r"}} \\*")
        for problem, title in problems:
            sub = table[(table["source"] == source) & (table["problem"] == problem)]
            assert set(sub["seeds"]) == {8 if source == "E4" else 32}, (source, problem)
            for i, lam in enumerate(sorted(sub["lam"].unique())):
                cells = []
                for tau in taus:
                    row = one(sub, lam=lam, tau=tau)
                    cells += [plain(row["rho"], 3), "--" if np.isnan(row["S"]) else plain(row["S"], 2),
                              plain(100 * row["R"], 1)]
                lines.append(f"{title if i == 0 else ''} & ${lam:g}$ & " + " & ".join(cells) + r" \\")
    write_table("lambda_tau", longtable_lines("@{}lr" + "rrr" * len(taus) + "@{}", "tab:S-lambda-tau", header, lines))

    grids = table[(table["source"] == "E4") & table["problem"].str.startswith("grid")]
    record["S_tau_0.1_by_lambda"] = {f"{lam:g}": summary(grids[(grids["lam"] == lam) & (grids["tau"] == 0.1)]["S"])
                                     for lam in sorted(grids["lam"].unique())}
    record["R_tau_0.1_percent"] = summary(100 * grids[grids["tau"] == 0.1]["R"])
    slow = grids[grids["S"] < 1]
    record["slower_than_exact"] = [dict(problem=r["problem"], lam=r["lam"], tau=r["tau"], S=r["S"])
                                   for _, r in slow.iterrows()]
    e2b = table[table["source"] == "E2b"]
    record["benchmark_rho_tau_0.1"] = {r["problem"]: r["rho"] for _, r in e2b[e2b["tau"] == 0.1].iterrows()}
    # Worms64 (left out of Figure S(b) and of the error-rule summary of the main text, reported here)
    worms = table[table["problem"] == "worms_64"]
    record["worms_64"] = dict(R_rho_le_0p1_percent=summary(100 * worms.loc[worms["rho"] <= 0.1, "R"]),
                              R_percent=summary(100 * worms["R"]),
                              exact_reduction_percent=summary(worms.groupby(["source", "lam"])["exact_reduction_pct"]
                                                              .first()),
                              above_initial=int((worms["R"] < 0).sum()), conditions=int(len(worms)))
    others = table[table["problem"] != "worms_64"]
    record["exact_reduction_percent_others"] = summary(others.groupby(["source", "problem", "lam"])
                                                       ["exact_reduction_pct"].first())

    # the time rule: the line through the times per update at tau = 0.05 and 0.5 (BPM-NG with the precision cut),
    # read from the timing summaries as in lambda_tau/t7a.py; its largest error at the five other tau is checked
    # against T7A/table.csv
    time_model = pd.read_csv(T7A / "table.csv")
    sources = {"Numba": [(WARM, "n2a_cut_warm"), (WARM, "n2b_cut_warm")],
               "NumPy": [(NUMPY_CUT, "n1a_batch_cut"), (NUMPY_CUT, "n1b_batch_cut")]}
    two: dict[tuple, dict] = {}
    for engine, stages in sources.items():
        for run, stage in stages:
            summary_table = pd.read_csv(run / f"summary_{stage}.csv")
            keys = ["dataset", "d"] if "dataset" in summary_table.columns else ["C", "d", "lam"]
            for values, part in summary_table.groupby(keys):
                group = dict(zip(keys, values))
                c, lam = int(group.get("C", 2048)), float(group.get("lam", LAMBDA))
                problem = group.get("dataset") or f"grid-C{c}-d{group['d']}"
                bpm = part[part["method"] == "bpm_topk"].sort_values("tau")
                tau = bpm["tau"].to_numpy(float)
                t = bpm["median_us"].to_numpy(float)
                m = c * (1.0 - math.exp(-1.0 / lam)) + c * tau * math.exp(-1.0 / lam)
                i, j = (int(np.flatnonzero(np.isclose(tau, x))[0]) for x in (0.05, 0.5))
                slope = (t[j] - t[i]) / (m[j] - m[i])
                others = [k for k in range(tau.size) if k not in (i, j)]
                error = 100 * np.max(np.abs((t[i] + slope * (m[others] - m[i])) / t[others] - 1))
                saved = time_model[(time_model["engine"] == engine) & (time_model["problem"] == problem)
                                   & (time_model["C"] == c) & (time_model["d"] == int(group["d"]))
                                   & (time_model["lam"] == lam)]
                assert len(saved) == 1 and abs(saved["two_max_pct"].iloc[0] - error) < 1e-9, (engine, problem, lam)
                # the largest rise of the time per candidate between successive tau, and the size of the candidate
                # rows (m x d doubles, copied by NumPy's indexing) before and after it
                per_candidate = t / m
                step = int(np.argmax(per_candidate[1:] / per_candidate[:-1]))
                assert abs(per_candidate[step + 1] / per_candidate[step] - saved["jump"].iloc[0]) < 1e-9
                copy = m * int(group["d"]) * 8 / 2**20
                two[(engine, problem, c, int(group["d"]), lam)] = dict(
                    t005=t[i], t05=t[j], error=error, taus=int(tau.size),
                    jump=float(per_candidate[step + 1] / per_candidate[step]),
                    jump_taus=(float(tau[step]), float(tau[step + 1])),
                    jump_copy_mib=(float(copy[step]), float(copy[step + 1])))
    configurations = sorted({key[1:] for key in two},
                            key=lambda k: (not k[0].startswith("grid"), k[1], k[2], k[3], k[0]))
    assert len(configurations) == 42 and all(("Numba",) + k in two and ("NumPy",) + k in two for k in configurations)
    # a longtable as well
    header = [r" & & & & \multicolumn{3}{c}{Numba} & \multicolumn{3}{c}{NumPy} \\",
              r"\cmidrule(l){5-7}\cmidrule(l){8-10}",
              r"Data & $C$ & $d$ & $\lambda$ & $t(0.05)$ & $t(0.5)$ & Error (\%) & $t(0.05)$ & $t(0.5)$ & Error (\%) \\"]
    lines = []
    names = {p: name for p, name, _ in BENCHMARK}
    previous_grid = True
    for problem, c, d, lam in configurations:
        grid = problem.startswith("grid")
        if previous_grid and not grid:
            lines.append(r"\addlinespace")
        previous_grid = grid
        cells = []
        for engine in ("Numba", "NumPy"):
            item = two[(engine, problem, c, d, lam)]
            cells += [significant(item["t005"], 3), significant(item["t05"], 3), plain(item["error"], 1)]
        lines.append(f"{'Gaussian' if grid else names[problem]} & ${c}$ & ${d}$ & ${lam:g}$ & " + " & ".join(cells)
                     + r" \\")
    write_table("time_model", longtable_lines("@{}lrrrrrrrrr@{}", "tab:S-time-model", header, lines))
    record["time_model"] = {engine: dict(configurations=int(len(sub)), two_max=summary(sub["two_max_pct"]),
                                         fit_max=summary(sub["fit_max_pct"]), R2_min=float(sub["R2"].min()),
                                         jump_max=float(sub["jump"].max()),
                                         above_10=int((sub["two_max_pct"] > 10).sum()))
                            for engine, sub in time_model.groupby("engine")}
    jumps = {key: item for key, item in two.items() if key[0] == "NumPy" and item["jump"] > 1.5}
    record["numpy_time_jumps"] = dict(
        configurations=[dict(problem=k[1], C=k[2], d=k[3], lam=k[4], jump=v["jump"], taus=v["jump_taus"],
                             copy_mib=v["jump_copy_mib"], error=v["error"]) for k, v in sorted(jumps.items())],
        jump=summary(v["jump"] for v in jumps.values()),
        error=summary(v["error"] for v in jumps.values()),
        copy_before_max_mib=max(v["jump_copy_mib"][0] for v in jumps.values()),
        copy_after_min_mib=min(v["jump_copy_mib"][1] for v in jumps.values()),
        numba_jump_max=max(v["jump"] for k, v in two.items() if k[0] == "Numba"),
        numpy_others_error=summary(v["error"] for k, v in two.items() if k[0] == "NumPy" and k not in jumps))
    numpy = time_model[time_model["engine"] == "NumPy"]
    worst = numpy.sort_values("two_max_pct", ascending=False).head(6)
    record["time_model_numpy_worst"] = [dict(problem=r["problem"], C=int(r["C"]), d=int(r["d"]), lam=r["lam"],
                                             two_max_pct=r["two_max_pct"], jump=r["jump"],
                                             copy_mib_hi=r["copy_mib_hi"]) for _, r in worst.iterrows()]
    return record


# ------------------------------------------------------------------------------------- S5: learning-rate range


E5_METHODS = ["IPW-ODKM", "BPM-NG tau=0.1", "BPM-NG tau=0.25", "Exact NG", "Sub-NG tau=0.25",
              "Scaled Sub-NG tau=0.25", "Truncated NG K=15"]


def s5_learning_rate() -> dict:
    frame = pd.read_csv(E5)
    kappas = sorted(frame["kappa"].unique())
    problems = [("synthetic", r"Synthetic, $C=32$"), ("digits", r"Digits, $C=32$"),
                ("synthetic-large", r"Synthetic, $C=2048$")]
    lines = [r"\begin{tabular}{@{}l" + "r" * len(kappas) + "@{}}", r"\toprule",
             r" & \multicolumn{" + str(len(kappas)) + r"}{c}{$\eta_0/b$} \\",
             r"\cmidrule(l){2-" + str(1 + len(kappas)) + "}",
             "Method & " + " & ".join(f"${k:g}$" for k in kappas) + r" \\", r"\midrule"]
    record: dict = {}
    for index, (problem, title) in enumerate(problems):
        if index:
            lines.append(r"\addlinespace")
        lines.append(r"\multicolumn{" + str(len(kappas) + 1) + r"}{@{}l}{\textit{" + title + r"}} \\*")
        for label in E5_METHODS:
            cells = []
            for kappa in kappas:
                row = one(frame, problem=problem, label=label, kappa=kappa)
                assert row["seeds"] == 8
                above = int(row["runs_above_initial"])
                record[f"{problem}/{label}/{kappa:g}"] = dict(median=row["ratio_median"], q1=row["ratio_q1"],
                                                              q3=row["ratio_q3"], above=above)
                text = plain(row["ratio_median"], 3) if row["ratio_median"] < 100 else significant(row["ratio_median"])
                cells.append(text + (f" ({above})" if above else ""))
            lines.append(f"{method_tex(label)} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("learning_rate", lines)
    inside = [v for k, v in record.items() if float(k.rsplit("/", 1)[1]) <= 1.9]
    record["inside_max_median"] = max(v["median"] for v in inside)
    record["inside_runs_above"] = sum(v["above"] for v in inside)
    return record


# ---------------------------------------------------------------------------------------- S6: long horizon


E10_METHODS = ["BPM-NG tau=0", "BPM-NG tau=0.1", "BPM-NG tau=0.25", "Sub-NG tau=0.25", "Scaled Sub-NG tau=0.25",
               "Truncated NG K=49", "Exact NG lambda_eff"]


def s6_long_horizon() -> dict:
    frame = paired(E10 / "paired_stats_e10.csv")
    columns = [(f"long-C2048-d32 [{init}, {schedule}]", init, schedule) for init, _ in E10_INITS
               for schedule, _ in E10_SCHEDULES]
    lines = [r"\begin{tabular}{@{}l" + "rrr" * len(E10_INITS) + "@{}}", r"\toprule",
             " & " + " & ".join(r"\multicolumn{3}{c}{" + title + " initial prototypes}" for _, title in E10_INITS)
             + r" \\",
             "".join(r"\cmidrule(l){" + f"{2 + 3 * i}-{4 + 3 * i}" + "}" for i in range(len(E10_INITS))),
             "Method & " + " & ".join(title for _ in E10_INITS for _, title in E10_SCHEDULES) + r" \\", r"\midrule"]
    record: dict = {}
    titles = {"J8": r"Final NG objective $\widehat J_{\mathrm{NG},8}$", "qe": "Final quantization error"}
    for index, metric in enumerate(("J8", "qe")):
        if index:
            lines.append(r"\addlinespace")
        lines.append(r"\multicolumn{10}{@{}l}{\textit{" + titles[metric] + r"}} \\*")
        for method in E10_METHODS:
            cells = []
            for problem, init, schedule in columns:
                row = one(frame, problem=problem, method=method, metric=metric, reference="Exact NG")
                assert row["n"] == 8
                record[f"{metric}/{init}/{schedule}/{method}"] = row[["median", "ci_low", "ci_high", "lower",
                                                                      "p_holm"]].to_dict()
                cells.append(signed(row["median"]) + dagger(row))
            lines.append(f"{method_tex(method)} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("long_horizon", lines)
    return record


# ----------------------------------------------------------------------------------- S7: mixture variations


def s7_distributions() -> dict:
    lines = [r"\begin{tabular}{@{}llrlrr@{}}", r"\toprule",
             r"Name & Changed factor & Center norm & Mixing weights & Noise fraction & $d$ \\", r"\midrule"]
    factors = ["--", "overlap", "overlap", "imbalance", "imbalance", "background noise", "background noise",
               "dimension", "dimension"]
    for (key, title, norm, weights, noise, d), factor in zip(E8_CONDITIONS, factors):
        lines.append(f"{title} & {factor} & ${norm}$ & {weights} & ${noise:g}$ & ${d}$" + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("mixtures", lines)
    frame = paired(E8 / "paired_stats_e8.csv")
    problems = [(key, title) for key, title, *_ in E8_CONDITIONS]
    methods = ([f"BPM-NG tau={t:g}" for t in TAUS_C32] + [f"Sub-NG tau={t:g}" for t in TAUS_C32]
               + [f"Scaled Sub-NG tau={t:g}" for t in TAUS_C32] + ["Truncated NG K=15", "Truncated NG K=25"])
    short = [(key, title.replace("Center norm ", "Norm ").replace(r"Weights $\propto", r"$\propto")) for key, title
             in problems]
    record = {"vs_exact": matrix_table("mixtures_vs_exact", frame, "BPM-NG tau=1", methods, short, ["J8"]),
              "same_tau": same_tau_table("mixtures_same_tau", frame, problems)}
    return record


def same_tau_overall(uci: dict, mixtures: dict) -> dict:
    j8 = [v for k, v in list(uci.items()) + list(mixtures.items()) if k.startswith("J8/")]
    qe = [v for k, v in list(uci.items()) + list(mixtures.items()) if k.startswith("qe/")]
    return dict(combinations=len(j8), J8_median=summary(v["median"] for v in j8),
                J8_p_holm_max=max(v["p_holm"] for v in j8), J8_positive=sum(v["median"] > 0 for v in j8),
                qe_median=summary(v["median"] for v in qe), qe_p_holm_max=max(v["p_holm"] for v in qe),
                qe_positive=sum(v["median"] > 0 for v in qe))


# ------------------------------------------------------------------------------------------ S8: times and memory


def stage_times(run: Path, stage: str, key: str) -> dict[tuple, float]:
    """(condition, label) -> median over the processes of the median time per update (microseconds); condition is
    (C, d) for key "grid" (lambda = 8) and the dataset name for key "dataset"."""
    by: dict[tuple, dict[int, float]] = defaultdict(dict)
    for row in read_jsonl(run / f"raw_{stage}.jsonl"):
        if key == "grid":
            if row["lam"] != LAMBDA:
                continue
            condition = (int(row["C"]), int(row["d"]))
        else:
            condition = row["dataset"]
        assert row["process"] not in by[(condition, row["label"])], (stage, condition, row["label"])
        by[(condition, row["label"])][row["process"]] = statistics.median(row["times_ns"]) / 1000.0
    for item, processes in by.items():
        assert sorted(processes) == [0, 1, 2], (stage, item)
    return {item: statistics.median(processes.values()) for item, processes in by.items()}


FIG5_CONDITIONS = [(c, 32) for c in (128, 256, 512, 2048, 8192)] + [(2048, d) for d in (4, 8, 128, 512)]


def exact_cut_label(n_prototypes: int) -> str:
    k = ng_cut(LAMBDA)
    return f"Truncated NG K={k}" if k < n_prototypes else "Exact NG"


def s8_times() -> dict:
    record: dict = {}
    numba = stage_times(WARM, "n2a_warm", "grid") | stage_times(WARM, "n2a_cut_warm", "grid")
    numpy = stage_times(NUMPY_FIRST, "n1a_batch", "grid")
    numpy_cut = stage_times(NUMPY_CUT, "n1a_batch_cut", "grid")
    columns = [("cut", "Exact NG, cut"), ("Exact NG", "Exact NG, all"), ("BPM-NG tau=0.1 [cut]", r"$\tau=0.1$"),
               ("BPM-NG tau=0.25 [cut]", r"$\tau=0.25$"), ("BPM-NG tau=0.5 [cut]", r"$\tau=0.5$"),
               ("Truncated NG K=15", r"$K=15$"), ("Truncated NG K=49", r"$K=49$"), ("PDE truncated NG K=15", r"$K=15$")]
    lines = [r"\begin{tabular}{@{}rr" + "r" * len(columns) + "@{}}", r"\toprule",
             r" & & \multicolumn{2}{c}{Exact NG} & \multicolumn{3}{c}{BPM-NG} & \multicolumn{2}{c}{Truncated NG} & PDE \\",
             r"\cmidrule(l){3-4}\cmidrule(l){5-7}\cmidrule(l){8-9}\cmidrule(l){10-10}",
             r"$C$ & $d$ & Cut & All & $\tau=0.1$ & $\tau=0.25$ & $\tau=0.5$ & $K=15$ & $K=49$ & $K=15$ \\", r"\midrule"]
    record["fixed_state_numba"] = {}
    record["fixed_state_numpy"] = {}
    for engine, title in (("numba", "Numba"), ("numpy", "NumPy")):
        lines.append(r"\multicolumn{" + str(2 + len(columns)) + r"}{@{}l}{\textit{" + title + r"}} \\*")
        for c, d in [(c, 32) for c in (128, 256, 512, 2048, 8192)] + [(2048, d) for d in (4, 8, 128, 512)]:
            cells = []
            for label, _ in columns:
                actual = exact_cut_label(c) if label == "cut" else label
                if engine == "numba":
                    value = numba.get(((c, d), actual))
                else:  # exact NG with the cut and BPM-NG with the cut from the same NumPy run (night 2)
                    value = numpy_cut.get(((c, d), actual)) if (label == "cut" or "[cut]" in actual) \
                        else numpy.get(((c, d), actual))
                if label.startswith("PDE") and engine == "numpy":
                    value = None
                assert value is not None or (engine == "numpy" and label.startswith("PDE")), (engine, c, d, actual)
                record[f"fixed_state_{engine}"][f"{c},{d}/{actual if label != 'cut' else 'Exact NG [cut]'}"] = value
                cells.append("--" if value is None else significant(value, 3))
            lines.append(f"${c}$ & ${d}$ & " + " & ".join(cells) + r" \\")
        if engine == "numba":
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("times_grid", as_longtable(lines, "tab:S-times-grid"))

    # the seven problems of Table 3: Numba and NumPy
    numba_b = stage_times(WARM, "n2b_warm", "dataset") | stage_times(WARM, "n2b_cut_warm", "dataset")
    numba_sub = stage_times(SUBCUT, "n2b_subcut_warm", "dataset")
    numba_sub_grid = stage_times(SUBCUT, "n2a_subcut_warm", "grid")
    numpy_b = stage_times(NUMPY_FIRST, "n1b_batch", "dataset")
    numpy_b_cut = stage_times(NUMPY_CUT, "n1b_batch_cut", "dataset")
    numpy_sub = stage_times(SUBCUT, "n1b_batch_subcut", "dataset")
    numpy_sub_grid = stage_times(SUBCUT, "n1a_batch_subcut", "grid")
    rows = [("Truncated NG K=294", "Exact NG, cut"), ("Exact NG", "Exact NG, all ranks"),
            ("IPW-ODKM", r"IPW-ODKM ($\tau=0$)"), ("BPM-NG tau=0.1 [cut]", r"BPM-NG, $\tau=0.1$"),
            ("BPM-NG tau=0.25 [cut]", r"BPM-NG, $\tau=0.25$"),
            ("Sub-NG tau=0.1 [cut]", r"Sub-NG, $\tau=0.1$"), ("Sub-NG tau=0.25 [cut]", r"Sub-NG, $\tau=0.25$"),
            ("Scaled Sub-NG tau=0.1 [cut]", r"Scaled Sub-NG, $\tau=0.1$"),
            ("Scaled Sub-NG tau=0.25 [cut]", r"Scaled Sub-NG, $\tau=0.25$"),
            ("Truncated NG K=15", r"Truncated NG, $K=15$"), ("Truncated NG K=25", r"Truncated NG, $K=25$"),
            ("Truncated NG K=49", r"Truncated NG, $K=49$"), ("Truncated NG K=73", r"Truncated NG, $K=73$"),
            ("PDE truncated NG K=15", r"PDE + truncation, $K=15$"), ("PDE truncated NG K=49", r"PDE + truncation, $K=49$")]
    lines = [r"\begin{tabular}{@{}l" + "r" * len(LARGE_PROBLEMS) + "@{}}", r"\toprule",
             "Method & " + " & ".join(name for _, name, _ in LARGE_PROBLEMS) + r" \\", r"\midrule"]
    record["problems_numba"], record["problems_numpy"] = {}, {}

    def lookup(engine: str, problem: str, label: str) -> float | None:
        grid = problem == "synthetic-large"
        key = (2048, 32) if grid else problem
        if engine == "numba":
            if label.startswith(("Sub-NG", "Scaled Sub-NG")):
                return (numba_sub_grid if grid else numba_sub).get((key, label))
            return (numba if grid else numba_b).get((key, label))
        if label.startswith("PDE"):
            return None
        if label.startswith(("Sub-NG", "Scaled Sub-NG")):
            return (numpy_sub_grid if grid else numpy_sub).get((key, label))
        if "[cut]" in label or label == "Truncated NG K=294" or label == "IPW-ODKM":
            value = (numpy_cut if grid else numpy_b_cut).get((key, label))
            if value is not None:
                return value
        return (numpy if grid else numpy_b).get((key, label))

    for engine, title in (("numba", "Numba"), ("numpy", "NumPy")):
        lines.append(r"\multicolumn{" + str(1 + len(LARGE_PROBLEMS)) + r"}{@{}l}{\textit{" + title + r"}} \\*")
        for label, name in rows:
            if engine == "numpy" and label.startswith("PDE"):
                continue
            cells = []
            for problem, _, _ in LARGE_PROBLEMS:
                value = lookup(engine, problem, label)
                assert value is not None, (engine, problem, label)
                record[f"problems_{engine}"][f"{problem}/{label}"] = value
                cells.append(significant(value, 3))
            lines.append(f"{name} & " + " & ".join(cells) + r" \\")
        if engine == "numba":
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("times_problems", as_longtable(lines, "tab:S-times-problems"))

    # NumPy time of BPM-NG tau = 0.1 over that of exact NG with the cut at the conditions of Figure 5: the median over the
    # processes of the per-process ratio, both timed in the same stage (summary_n1a_batch_cut.csv), as in the main text
    cut_summary = pd.read_csv(NUMPY_CUT / "summary_n1a_batch_cut.csv").drop_duplicates()
    ratios = {}
    for c, d in FIG5_CONDITIONS:
        row = cut_summary[(cut_summary["C"] == c) & (cut_summary["d"] == d) & (cut_summary["lam"] == LAMBDA)
                          & (cut_summary["label"] == "BPM-NG tau=0.1 [cut]")]
        assert len(row) == 1, (c, d)
        ratios[f"{c},{d}"] = float(row["ratio_to_exact_cut"].iloc[0])
    record["numpy_bpm01_over_exact_cut"] = ratios
    record["numpy_bpm01_over_exact_cut_by_d"] = {d: ratios[f"2048,{d}"] for d in (4, 8, 32, 128, 512)}

    # agreement between timing runs: the subcut run re-timed configurations of the earlier runs (this_over_old), and
    # the spread between the three processes (process_cv); NumPy at C=2048, d=128 apart (the regime of the jump in S4)
    agreement = {}
    for stage, engine in (("n2a_subcut_warm", "numba"), ("n2b_subcut_warm", "numba"), ("n1a_batch_subcut", "numpy"),
                          ("n1b_batch_subcut", "numpy")):
        frame = pd.read_csv(SUBCUT / f"summary_{stage}.csv").drop_duplicates()
        again = frame[frame["this_over_old"].notna()]
        groups = {"all": again}
        if "C" in frame.columns:
            jump = (again["C"] == 2048) & (again["d"] == 128)
            groups = {"C2048_d128": again[jump], "others": again[~jump]}
        agreement[stage] = {name: dict(count=int(len(part)), this_over_old_min=float(part["this_over_old"].min()),
                                       this_over_old_max=float(part["this_over_old"].max()),
                                       process_cv_max=float(part["process_cv"].max()))
                            for name, part in groups.items()}
    record["timing_run_agreement"] = agreement
    # as cited: the largest relative difference 100 |this / old - 1| of the re-timed configurations
    record["timing_run_agreement_cited"] = dict(
        numba_configurations=sum(g["count"] for s in ("n2a_subcut_warm", "n2b_subcut_warm")
                                 for g in agreement[s].values()),
        numpy_configurations=sum(g["count"] for s in ("n1a_batch_subcut", "n1b_batch_subcut")
                                 for g in agreement[s].values()),
        numba_max_difference_percent=100 * max(max(1 - g["this_over_old_min"], g["this_over_old_max"] - 1)
                                               for s in ("n2a_subcut_warm", "n2b_subcut_warm")
                                               for g in agreement[s].values()),
        numpy_max_difference_percent_except_C2048_d128=100 * max(
            max(1 - g["this_over_old_min"], g["this_over_old_max"] - 1)
            for g in (agreement["n1a_batch_subcut"]["others"], agreement["n1b_batch_subcut"]["all"])),
        numpy_C2048_d128_max_ratio=agreement["n1a_batch_subcut"]["C2048_d128"]["this_over_old_max"],
        numpy_C2048_d128_process_cv_max=agreement["n1a_batch_subcut"]["C2048_d128"]["process_cv_max"])

    # memory
    memory = pd.read_csv(MEMORY / "summary.csv")
    lines = [r"\begin{tabular}{@{}lrrrrrrrr@{}}", r"\toprule",
             r" & \multicolumn{4}{c}{Peak working set (MiB)} & \multicolumn{4}{c}{Allocated during learning (KiB)} \\",
             r"\cmidrule(l){2-5}\cmidrule(l){6-9}",
             r" & \multicolumn{2}{c}{Synthetic} & \multicolumn{2}{c}{Digits70k} & \multicolumn{2}{c}{Synthetic} & "
             r"\multicolumn{2}{c}{Digits70k} \\",
             r"\cmidrule(l){2-3}\cmidrule(l){4-5}\cmidrule(l){6-7}\cmidrule(l){8-9}",
             r"Method & Numba & NumPy & Numba & NumPy & Numba & NumPy & Numba & NumPy \\", r"\midrule"]
    labels = ["Exact NG [cut]", "Exact NG", "IPW-ODKM", "BPM-NG tau=0.1 [cut]", "BPM-NG tau=0.1",
              "Truncated NG K=15", "Truncated NG K=25", "Truncated NG K=49", "Truncated NG K=73",
              "PDE truncated NG K=15", "PDE truncated NG K=25", "PDE truncated NG K=49", "PDE truncated NG K=73"]
    names = {"Exact NG [cut]": "Exact NG, cut", "Exact NG": "Exact NG, all ranks",
             "BPM-NG tau=0.1 [cut]": r"BPM-NG, $\tau=0.1$, cut", "BPM-NG tau=0.1": r"BPM-NG, $\tau=0.1$, all ranks"}
    record["memory"] = {}
    for label in labels:
        peaks, extras = [], []
        for data in ("synthetic-large", "digits70k"):
            for engine in ("numba", "numpy"):
                row = memory[(memory["data"] == data) & (memory["engine"] == engine) & (memory["label"] == label)]
                if row.empty:
                    peaks.append("--")
                    continue
                row = row.iloc[0]
                record["memory"][f"{data}/{engine}/{label}"] = dict(peak=row["peak_working_set_learning_MiB"],
                                                                    extra_KiB=row["traced_learning_extra_KiB"])
                peaks.append(plain(row["peak_working_set_learning_MiB"], 1))
        for data in ("synthetic-large", "digits70k"):
            for engine in ("numba", "numpy"):
                item = record["memory"].get(f"{data}/{engine}/{label}")
                extras.append("--" if item is None else plain(item["extra_KiB"], 1))
        lines.append(f"{names.get(label, method_tex(label))} & " + " & ".join(peaks + extras) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("memory", lines)
    for data in ("synthetic-large", "digits70k"):
        for engine in ("numba", "numpy"):
            peaks = memory[(memory["data"] == data) & (memory["engine"] == engine)]["peak_working_set_learning_MiB"]
            record[f"memory_range/{data}/{engine}"] = dict(min=float(peaks.min()), max=float(peaks.max()),
                                                           spread=float(peaks.max() - peaks.min()))
    # as cited: the largest spread of the peaks, and the largest traced memory (KiB for Numba, MiB for NumPy)
    record["memory_cited"] = dict(
        spread_max_MiB=max(record[f"memory_range/{d}/{e}"]["spread"] for d in ("synthetic-large", "digits70k")
                           for e in ("numba", "numpy")),
        numba_traced_max_KiB=max(x["extra_KiB"] for k, x in record["memory"].items() if "/numba/" in k),
        numpy_traced_max_MiB=max(x["extra_KiB"] for k, x in record["memory"].items() if "/numpy/" in k) / 1024)

    # fixed-state times x updates against timed learning
    checks = json.loads(CITED.read_text(encoding="utf-8"))["learning_checks"]
    rows = [(("Exact NG", "Exact NG"), "Exact NG, all ranks"),
            (("Truncated NG K=294", "Exact NG [cut]"), "Exact NG, cut"),
            (("IPW-ODKM", "IPW-ODKM"), "IPW-ODKM")]
    rows += [((f"BPM-NG tau={t:g}",) * 2, f"BPM-NG, $\\tau={t:g}$") for t in (0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.5, 0.75, 1)]
    rows += [((f"BPM-NG tau={t:g} [cut]",) * 2, f"BPM-NG, $\\tau={t:g}$, cut") for t in (0.1, 0.25)]
    rows += [((f"{m} tau={t:g}",) * 2, method_tex(f"{m} tau={t:g}")) for m in ("Sub-NG", "Scaled Sub-NG")
             for t in (0.1, 0.25)]
    rows += [((f"Truncated NG K={k}",) * 2, method_tex(f"Truncated NG K={k}")) for k in (15, 25, 49, 73)]
    rows += [((f"PDE truncated NG K={k}",) * 2, method_tex(f"PDE truncated NG K={k}")) for k in (15, 25, 49, 73, 294)]
    used = set()
    lines = [r"\begin{tabular}{@{}lrr@{}}", r"\toprule", r"Method & Synthetic & Digits70k \\", r"\midrule"]
    for (synthetic_label, digits_label), name in rows:
        cells = []
        for problem, label in (("synthetic-large", synthetic_label), ("digits70k", digits_label)):
            value = checks[problem]["ratios"].get(label)
            used.add((problem, label))
            cells.append("--" if value is None else plain(value, 3))
        lines.append(f"{name} & " + " & ".join(cells) + r" \\")
    assert {(p, l) for p in checks for l in checks[p]["ratios"]} <= used
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("learning_check", as_longtable(lines, "tab:S-learning-check"))
    record["learning_check"] = checks

    # times to every target with the NumPy times (as Figure 7)
    curves = pd.read_csv(TIME_TO_TARGET / "curves.csv")
    fig, axes = plt.subplots(2, 4, figsize=(TEXT_WIDTH_IN, 3.45), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.03, w_pad=0.03, hspace=0.06, wspace=0.04)
    flat = axes.ravel()
    plotted = []
    for index, (ax, (problem, title, dimension)) in enumerate(zip(flat, ttt.PROBLEMS)):
        sub = curves[curves["problem"] == problem]
        for method, _, s in ttt.SERIES:
            line = sub[(sub["method"] == method) & np.isfinite(sub["numpy_s_median"])].sort_values("f")
            ax.plot(line["f"], line["numpy_s_median"], color=s["color"], linestyle=s["linestyle"], linewidth=1.15,
                    drawstyle="steps-post")
            end = line.iloc[-1]
            ax.plot([end["f"]], [end["numpy_s_median"]], color=s["color"], marker=s["marker"], markersize=4.0,
                    linestyle="none")
            plotted.append(line[["problem", "method", "f", "seeds_reached", "numpy_s_median"]])
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_xlim(0.0, 1.04)
        ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
        ax.set_title(f"{title} ($d={dimension}$)", fontsize=8.5, pad=2)
        ax.grid(which="major")
        style.clean_axes(ax)
        if index % 4 == 0:
            ax.set_ylabel("Time (s)")
        if index >= 3:
            ax.set_xlabel(r"Target fraction, $f$")
    legend_ax = flat[-1]
    legend_ax.axis("off")
    handles = [Line2D([], [], markersize=4.0, **s) for *_, s in ttt.SERIES]
    legend_ax.legend(handles, [s[1] for s in ttt.SERIES], loc="center", frameon=False, handlelength=2.2,
                     handletextpad=0.5, borderaxespad=0.0)
    save_figure(fig, "time_to_target_numpy", pd.concat(plotted, ignore_index=True))
    first = {}
    for problem, *_ in ttt.PROBLEMS:
        sub = curves[curves["problem"] == problem]
        for method in ("BPM-NG tau=0.1", "BPM-NG tau=0.25", "Truncated NG K=49"):
            both = sub[sub["method"].isin([method, "Exact NG"])].pivot(index="f", columns="method",
                                                                         values="numpy_s_median")
            both = both.dropna()
            faster = both[both[method] < both["Exact NG"]]
            first[f"{problem}/{method}"] = dict(f_max_reached=float(sub[(sub["method"] == method)
                                                                       & np.isfinite(sub["numpy_s_median"])]["f"].max()),
                                                faster_fraction=float(len(faster) / len(both)) if len(both) else None)
    record["time_to_target_numpy"] = first
    return record


def s8_whole_time() -> dict:
    """Table of the whole time of a run (E7 of the timing plan; timing/child.py, stage_e7): data preparation,
    initial prototypes, learning and final evaluation, each the median over three processes.  Exact NG and
    BPM-NG are the implementations with the precision cut, as in the main text."""
    frame = pd.read_csv(NUMPY_CUT / "summary_e7.csv")
    rows = [("synthetic-large", "numba"), ("digits70k", "numba"), ("synthetic-large", "numpy")]
    methods = [("Exact NG [cut]", "Exact NG"), ("BPM-NG tau=0.1 [cut]", r"BPM-NG, $\tau=0.1$"), ("IPW-ODKM", "IPW-ODKM")]
    names = {"synthetic-large": "Synthetic", "digits70k": "Digits70k", "numba": "compiled", "numpy": "NumPy"}
    seconds = lambda v: f"{v:.3f}" if v >= 0.01 else f"{v:.4f}"
    lines = [r"\begin{tabular}{@{}llrrrrrrr@{}}", r"\toprule",
             r"Data, implementation & Method & Preparation & Initial & Learning & Evaluation & Total & Share & Ratio \\",
             r"\midrule"]
    record = {}
    for data, engine in rows:
        sub = frame[(frame["dataset"] == data) & (frame["engine"] == engine)].set_index("label")
        exact = sub.loc["Exact NG [cut]"]
        assert int(exact["processes"]) == 3
        for index, (label, tex) in enumerate(methods):
            row = sub.loc[label]
            ratio = float(row["total_seconds"] / exact["total_seconds"])
            learn_ratio = float(row["learn_seconds"] / exact["learn_seconds"])
            head = f"{names[data]}, {names[engine]}" if index == 0 else ""
            lines.append(" & ".join([head, tex, seconds(row["prepare_seconds"]), seconds(row["initialize_seconds"]),
                                     seconds(row["learn_seconds"]), seconds(row["evaluate_seconds"]),
                                     seconds(row["total_seconds"]), f"{100 * row['learning_share']:.1f}",
                                     f"{ratio:.3f}"]) + r" \\")
            record[f"{data}/{engine}/{label}"] = dict(
                updates=int(row["updates"]), total_seconds=float(row["total_seconds"]),
                learn_seconds=float(row["learn_seconds"]), learning_share_percent=float(100 * row["learning_share"]),
                total_ratio_to_exact=ratio, learn_ratio_to_exact=learn_ratio, total_cv=float(row["total_cv"]))
        if (data, engine) != rows[-1]:
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("whole_time", lines)
    shares = [v["learning_share_percent"] for v in record.values()]
    record["cited"] = dict(share_min_percent=min(shares), share_max_percent=max(shares),
                           cv_max=max(v["total_cv"] for v in record.values() if "total_cv" in v))
    return record


# ----------------------------------------------------------------------------------- S9: all paired comparisons


S9_FAMILIES = [
    ("online", ONLINE / "paired_stats_online.csv", "J8 vs Exact NG", "J8 vs BPM-NG at the same tau", 32),
    ("uci", E2A / "paired_stats_e2a.csv", "J8 vs BPM-NG tau=1", "J8 vs BPM-NG at the same tau", 32),
    ("mixtures", E8 / "paired_stats_e8.csv", "J8 vs BPM-NG tau=1", "J8 vs BPM-NG at the same tau", 32),
    ("large", LARGE / "paired_stats_large.csv", "J8 vs Exact NG", "J8 vs BPM-NG at the same tau", 32),
    ("benchmark", E2B / "paired_stats_e2b.csv", "J8 vs Exact NG", "J8 vs BPM-NG at the same tau", 32),
    ("tuned", E3 / "paired_stats_e3_adopted.csv", "J8 vs Exact NG", "J8 vs BPM-NG at the same tau", 32),
    ("long", E10 / "paired_stats_e10.csv", "J8 vs Exact NG", "J8 vs BPM-NG at the same tau", 8),
]


def problem_order(problems) -> list[str]:
    order = ([p for p, *_ in LARGE_PROBLEMS] + [p for p, _ in UCI] + [p for p, *_ in E8_CONDITIONS]
             + ["synthetic", "digits"]
             + [f"long-C2048-d32 [{i}, {s}]" for i, _ in E10_INITS for s, _ in E10_SCHEDULES])
    present = list(dict.fromkeys(problems))
    assert all(p in order for p in present), set(present) - set(order)
    return sorted(present, key=order.index)


def method_order(methods) -> list[str]:
    def key(label: str):
        groups = ["OKM", "ODKM", "IPW-ODKM", "BPM-NG", "Exact NG", "Sub-NG", "Scaled Sub-NG", "Truncated NG"]
        base = label.split(" tau=")[0].split(" K=")[0].replace(" lambda_eff", "")
        number = re.search(r"(?:tau|K)=([0-9.]+)", label)
        rank = groups.index(base) + (0.5 if label == "Exact NG lambda_eff" else 0)
        return rank, float(number.group(1)) if number else 0.0
    return sorted(dict.fromkeys(methods), key=key)


METRIC_TITLES = {"J8": r"$\widehat J_{\mathrm{NG},8}$", "J24.6659": r"$\widehat J_{\mathrm{NG},24.67}$",
                 "qe": "Quantization error"}


def comparison_cells(row) -> list[str]:
    """median paired difference (%) with its 95% bootstrap interval, seeds below the reference, Holm-adjusted p."""
    return [signed(row["median"]) + r"\,[" + signed(row["ci_low"]) + ", " + signed(row["ci_high"]) + "]",
            f"${int(row['lower'])}$", p_text(row["p_holm"])]


def longtable_lines(columns: str, label: str, header: list[str], body: list[str]) -> list[str]:
    """A longtable that may break across pages, with the header repeated on every page; the caption is the macro
    \\SuppCaption, which the supplement defines before \\input, so that the caption text stays in the TeX."""
    n = len(re.sub(r"@\{[^}]*\}", "", columns))
    assert set(re.sub(r"@\{[^}]*\}", "", columns)) <= set("lrc"), columns
    return [r"\begin{longtable}{" + columns + "}",
            r"\caption[]{\SuppCaption}\label{" + label + r"}\\", r"\toprule", *header, r"\midrule",
            r"\endfirsthead",
            r"\multicolumn{" + str(n) + r"}{@{}l}{Table~\thetable{} (continued)}\\", r"\toprule", *header,
            r"\midrule", r"\endhead",
            r"\midrule", r"\multicolumn{" + str(n) + r"}{r@{}}{(continued on the next page)}\\", r"\endfoot",
            r"\bottomrule", r"\endlastfoot", *body, r"\end{longtable}"]


def as_longtable(lines: list[str], label: str) -> list[str]:
    """The tabular `lines` (begin, toprule, header rows, midrule, body rows, bottomrule, end) as a longtable."""
    assert lines[0].startswith(r"\begin{tabular}{") and lines[1] == r"\toprule"
    assert lines[-2:] == [r"\bottomrule", r"\end{tabular}"]
    mid = lines.index(r"\midrule")
    return longtable_lines(lines[0][len(r"\begin{tabular}{"):-1], label, lines[2:mid], lines[mid + 1:-2])


def write_longtable(name: str, groups: list[str], body: list[str]) -> None:
    """A longtable with column groups `groups` (three columns each: median [95% CI], lower, p_Holm) after a Method
    column."""
    header = [" & " + " & ".join(r"\multicolumn{3}{c}{" + g + "}" for g in groups) + r" \\",
              "".join(r"\cmidrule(l){" + f"{2 + 3 * i}-{4 + 3 * i}" + "}" for i in range(len(groups))),
              "Method & " + " & ".join([r"Median\,[95\% CI] & Lower & $p_{\mathrm{Holm}}$"] * len(groups)) + r" \\"]
    write_table(f"s9_{name}", longtable_lines("@{}l" + "rrr" * len(groups) + "@{}", f"tab:S9-{name}", header, body))


def s9_rows(frame: pd.DataFrame, metrics: list[str], n_seeds: int) -> list[str]:
    """Rows (problem blocks, method rows) of one family: the cells of every metric side by side."""
    rows = []
    problems = problem_order(frame["problem"])
    n = 1 + 3 * len(metrics)
    for index, problem in enumerate(problems):
        sub = frame[frame["problem"] == problem]
        if len(problems) > 1:
            if index:
                rows.append(r"\addlinespace")
            rows.append(r"\multicolumn{" + str(n) + r"}{@{}l}{\textit{" + problem_tex(problem) + r"}} \\*")
        for method in method_order(sub["method"]):
            cells = []
            for metric in metrics:
                row = one(sub, method=method, metric=metric)
                assert row["n"] == n_seeds
                cells += comparison_cells(row)
            rows.append(method_tex(method) + " & " + " & ".join(cells) + r" \\")
    return rows


def s9_all_comparisons() -> dict:
    """One longtable per (family, reference): problem blocks; per metric, the median paired difference (%) with its 95%
    bootstrap interval, the number of seeds below the reference and the Holm-adjusted p.  Holm's adjustment was made
    per CSV 'table' value, that is, per metric and reference within a family (checked below)."""
    record: dict = {}
    for key, path, exact_table, same_table, n_seeds in S9_FAMILIES:
        if key == "large":
            continue  # the large problem: the merged table below (and the same-tau table)
        frame = paired(path)
        for kind in ("exact", "same"):
            reference_text = (exact_table if kind == "exact" else same_table).split(" vs ", 1)[1]
            subset = frame[frame["table"].str.endswith(" vs " + reference_text)]
            metrics = [m for m in ("J8", "J24.6659", "qe") if m in set(subset["metric"])]
            assert metrics == ["J8", "qe"], (key, kind, metrics)
            for metric in metrics:  # one Holm family per metric
                assert subset[subset["metric"] == metric]["table"].nunique() == 1
            body = s9_rows(subset, metrics, n_seeds)
            write_longtable(f"{key}-{kind}", [METRIC_TITLES[m] for m in metrics], body)
            record[f"{key}/{kind}"] = dict(rows=sum(1 for r in body if not r.startswith(("\\multicolumn",
                                                                                         "\\addlinespace"))),
                                           holm_family_sizes={m: int((subset["metric"] == m).sum()) for m in metrics})
    # the large problem against BPM-NG at the same tau
    frame = paired(LARGE / "paired_stats_large.csv")
    subset = frame[frame["table"].str.endswith(" vs BPM-NG at the same tau")]
    body = s9_rows(subset, ["J8", "qe"], 32)
    write_longtable("large-same", [METRIC_TITLES[m] for m in ("J8", "qe")], body)
    record["large/same"] = dict(rows=len(body), holm_family_sizes={m: int((subset["metric"] == m).sum())
                                                                   for m in ("J8", "qe")})
    # the large problem against exact NG at lambda = 8 and at lambda_eff, on three measures: one block per measure
    against = {"8": paired(LARGE / "paired_stats_large_targets.csv"),
               "eff": paired(LARGE / "paired_stats_large_vs_lambda_eff.csv")}
    # the J8 and qe families of the first file are those of paired_stats_large.csv (the same runs and reference)
    plain_large = frame[frame["table"].str.endswith(" vs Exact NG")]
    for metric in ("J8", "qe"):
        a = against["8"][against["8"]["metric"] == metric].set_index("method")["p_holm"].sort_index()
        b = plain_large[plain_large["metric"] == metric].set_index("method")["p_holm"].sort_index()
        assert a.index.equals(b.index) and np.allclose(a.to_numpy(), b.to_numpy()), metric
    methods = method_order(list(against["8"]["method"]) + list(against["eff"]["method"]))
    names = {"Exact NG": r"Exact NG, $\lambda=8$"}
    body = []
    for index, metric in enumerate(("J8", "J24.6659", "qe")):
        if index:
            body.append(r"\addlinespace")
        body.append(r"\multicolumn{7}{@{}l}{\textit{" + METRIC_TITLES[metric] + r"}} \\*")
        for method in methods:
            cells = []
            for which in ("8", "eff"):
                rows = against[which][(against[which]["method"] == method) & (against[which]["metric"] == metric)]
                if rows.empty:
                    assert (which, method) in (("8", "Exact NG"), ("eff", "Exact NG lambda_eff")), (which, method)
                    cells += ["--", "--", "--"]
                    continue
                assert len(rows) == 1 and rows.iloc[0]["n"] == 32
                cells += comparison_cells(rows.iloc[0])
            body.append(names.get(method, method_tex(method)) + " & " + " & ".join(cells) + r" \\")
    write_longtable("large-exact", [r"Against exact NG, $\lambda=8$", r"Against exact NG, $\lambda=24.67$"], body)
    record["large/exact"] = dict(rows=3 * len(methods),
                                 holm_family_sizes={f"{w}/{m}": int((against[w]["metric"] == m).sum())
                                                    for w in against for m in ("J8", "J24.6659", "qe")})
    record["total_rows"] = sum(v["rows"] for v in record.values())
    # at tau = 1 every candidate-based method computes the exact NG update with differently ordered floating-point
    # operations: the size of these differences (percent) against references that also compute exact NG at lambda = 8
    # (the comparisons with exact NG at lambda_eff are genuine differences and are left out)
    tau_one = pd.concat([paired(path) for _, path, *_ in S9_FAMILIES] + [against["8"]])
    tau_one = tau_one[tau_one["method"].str.fullmatch(r"(BPM-NG|Sub-NG|Scaled Sub-NG) tau=1")]
    record["tau1_rows"] = int(len(tau_one))
    record["tau1_max_abs_percent"] = float(tau_one[["median", "ci_low", "ci_high"]].abs().to_numpy().max())
    # eight seeds (runs over 120,000 updates): the smallest two-sided p of the exact signed-rank test is 2 / 2^8, and
    # Holm's adjustment multiplies the smallest p of a family by the family size
    family = set(record["long/exact"]["holm_family_sizes"].values())
    assert len(family) == 1
    family = family.pop()
    record["eight_seeds"] = dict(min_p=2.0 / 2**8, long_exact_family=family, min_holm_p=min(1.0, family * 2.0 / 2**8))
    return record



# --------------------------------------------------------------------------------------- S10: candidate counts


REFERENCE_SETS = 200


def s10_candidate_counts() -> dict:
    rows = list(read_jsonl(E11 / "raw.jsonl"))
    assert len(rows) == 6
    from scipy.stats import binom

    # the total variation distance that sampling alone produces: REFERENCE_SETS sets of the same number of draws
    # from the binomial law, against its probability mass function
    reference_tv = {}
    generator = np.random.default_rng(0)
    for tau in sorted({r["tau"] for r in rows}):
        row = next(r for r in rows if r["tau"] == tau)
        n, p, draws = 2048, row["p_cand"], row["draws"]
        assert all(r["draws"] == draws for r in rows)
        pmf = binom.pmf(np.arange(n + 1), n, p)
        distances = [0.5 * np.abs(np.bincount(generator.binomial(n, p, draws), minlength=n + 1) / draws - pmf).sum()
                     for _ in range(REFERENCE_SETS)]
        reference_tv[f"{tau:g}"] = dict(median=float(np.median(distances)),
                                        q95=float(np.quantile(distances, 0.95)), sets=REFERENCE_SETS)
    lines = [r"\begin{tabular}{@{}rrlrrrrrrrr@{}}", r"\toprule",
             r" & & & \multicolumn{2}{c}{Mean} & \multicolumn{2}{c}{Standard deviation} & "
             r"\multicolumn{2}{c}{Above $m+2\sigma$ (\%)} & \multicolumn{2}{c}{TV} \\",
             r"\cmidrule(l){4-5}\cmidrule(l){6-7}\cmidrule(l){8-9}\cmidrule(l){10-11}",
             r"$\tau$ & $p^{\mathrm{cand}}$ & Sampler & Drawn & Binomial & Drawn & Binomial & Drawn & Binomial & Drawn & "
             r"Binomial \\",
             r"\midrule"]
    record: dict = {"reference_total_variation": reference_tv}
    for row in rows:
        sampler = "NumPy" if row["sampler"].startswith("numpy") else "Numba"
        sd = math.sqrt(row["variance"])
        histogram = np.zeros(2049)
        for k, v in row["histogram"].items():
            histogram[int(k)] = v
        tv = 0.5 * np.abs(histogram / row["draws"] - binom.pmf(np.arange(2049), 2048, row["p_cand"])).sum()
        assert abs(tv - row["total_variation"]) < 1e-9, (tv, row["total_variation"])  # the same distance as above
        tv_reference = reference_tv[f"{row['tau']:g}"]["median"]
        record[f"{row['tau']:g}/{sampler}"] = dict(p_cand=row["p_cand"], mean=row["mean"], sd=sd,
                                                  binomial_mean=row["binomial_mean"], binomial_sd=row["binomial_sd"],
                                                  above_2sd=row["above_2sd"], binomial_above_2sd=row["binomial_above_2sd"],
                                                  above_3sd=row["above_3sd"], binomial_above_3sd=row["binomial_above_3sd"],
                                                  total_variation=row["total_variation"], min=row["min"], max=row["max"],
                                                  draws=row["draws"])
        lines.append(f"${row['tau']:g}$ & {plain(row['p_cand'], 4)} & {sampler} & {plain(row['mean'], 1)} & "
                     f"{plain(row['binomial_mean'], 1)} & {plain(sd, 2)} & {plain(row['binomial_sd'], 2)} & "
                     f"{plain(100 * row['above_2sd'], 2)} & {plain(100 * row['binomial_above_2sd'], 2)} & "
                     f"{plain(row['total_variation'], 4)} & {plain(tv_reference, 4)}" + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_table("candidate_counts", lines)

    fig, axes = plt.subplots(1, 3, figsize=(TEXT_WIDTH_IN, 2.35), layout="constrained", sharey=False)
    fig.get_layout_engine().set(w_pad=0.04, wspace=0.05)
    plotted = []
    for ax, tau, panel in zip(axes, (0.0, 0.1, 0.25), "abc"):
        for row in rows:
            if row["tau"] != tau:
                continue
            counts = np.array(sorted((int(k), v) for k, v in row["histogram"].items()))
            x, y = counts[:, 0], counts[:, 1] / row["draws"]
            if row["sampler"].startswith("numpy"):
                ax.bar(x, y, width=1.0, color=style.BLUE, alpha=0.35, linewidth=0, label="NumPy sampler")
            else:
                ax.step(x, y, where="mid", color=style.BLUE, linewidth=0.8, label="Numba sampler")
            plotted.append(pd.DataFrame(dict(tau=tau, sampler=row["sampler"], count=x, fraction=y)))
        p, n = rows[[r["tau"] for r in rows].index(tau)]["p_cand"], 2048
        support = np.arange(int(n * p - 5 * math.sqrt(n * p * (1 - p))), int(n * p + 5 * math.sqrt(n * p * (1 - p))))
        ax.plot(support, binom.pmf(support, n, p), color=style.BLACK, linewidth=1.0, label="Binomial law")
        ax.set_xlabel(r"Candidate count, $M$")
        ax.set_title(rf"$\tau={tau:g}$, $m={n * p:.1f}$", fontsize=8.5, pad=2)
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        style.clean_axes(ax)
        style.panel_label(ax, f"({panel})", x=-0.2)
    axes[0].set_ylabel("Fraction of draws")
    handles, labels = axes[0].get_legend_handles_labels()
    order = [labels.index(name) for name in ("NumPy sampler", "Numba sampler", "Binomial law")]
    fig.legend([handles[i] for i in order], [labels[i] for i in order], loc="outside upper center", ncol=3,
               handlelength=1.6, columnspacing=1.6, frameon=False)
    save_figure(fig, "candidate_counts", pd.concat(plotted, ignore_index=True))
    return record


# ------------------------------------------------------------------------------------------------------------ main


def main() -> None:
    values = {"S1": s1_implementation(), "S2": s2_tuning(), "S3": s3_real_data(), "S4": s4_lambda_tau(),
              "S5": s5_learning_rate(), "S6": s6_long_horizon(), "S7": s7_distributions()}
    values["S3_S7_same_tau"] = same_tau_overall(values["S3"]["uci_same_tau"], values["S7"]["same_tau"])
    values["S8"] = s8_times()
    values["S8"]["whole_time"] = s8_whole_time()
    values["S9"] = s9_all_comparisons()
    values["S10"] = s10_candidate_counts()
    path = HERE / "supp_values.json"
    path.write_text(json.dumps(values, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(f"values: {path}")


if __name__ == "__main__":
    main()
