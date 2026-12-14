"""New figure of the revision (RQ7): learning rates around the bound of Proposition (T1), E5.

Data: lr_stability/results/20261211_170711_e5_full (rev1/lr_stability/run.py).  eta0 = kappa * b with the bound b of
each method's convex update (p_cand(tau) for BPM-NG and Scaled Sub-NG, p_keep for IPW-ODKM, 1 for exact NG, Sub-NG and
the truncation), eta_end = eta0 / 8, 12,000 updates; problems: the C=32 synthetic and Digits protocols and the C=2048
synthetic problem; eight seeds (the submitted streams).  The proposition: every update is a convex combination for
kappa <= 1, no prototype moves away from the input for kappa <= 2, and the iterates stay bounded for kappa < 2.

Plotted: the ratio of the final to the initial NG objective (median over the seeds; error bars: interquartile range);
1 means no reduction.  Sub-NG and Scaled Sub-NG (tau=0.25) coincide at equal kappa (their bounds differ by the factor
p_cand that relates their updates, T8) and are drawn as one line.  Values above the axis are marked at its top.

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.figures.fig_lr_boundary
"""
from __future__ import annotations

import json
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from experiments.rev1.figures import style

RAW = style.REV1 / "lr_stability" / "results" / "20261211_170711_e5_full" / "raw.jsonl"
PROBLEMS = [("synthetic", r"Synthetic ($C=32$)"), ("digits", r"Digits ($C=32$)"),
            ("synthetic-large", r"Synthetic ($C=2048$)")]
KAPPAS = [0.25, 0.5, 1.0, 1.5, 1.9, 2.5, 4.0]
SERIES = [
    ("IPW-ODKM", "IPW-ODKM", dict(style.METHOD_STYLE["IPW-ODKM"])),
    ("BPM-NG tau=0.1", r"BPM-NG, $\tau=0.1$", dict(color=style.BPM_SHADE[0.1], marker=style.BPM_MARKER[0.1], linestyle="-")),
    ("BPM-NG tau=0.25", r"BPM-NG, $\tau=0.25$", dict(color=style.BPM_SHADE[0.25], marker=style.BPM_MARKER[0.25], linestyle="-")),
    ("Exact NG", "Exact NG", dict(style.METHOD_STYLE["Exact NG"])),
    ("Sub-NG tau=0.25", r"(Scaled) Sub-NG, $\tau=0.25$", dict(style.METHOD_STYLE["Sub-NG"])),
    ("Truncated NG K=15", r"Truncated NG, $K=15$", dict(color=style.TRUNCATION, marker=style.TRUNCATION_MARKER[15], linestyle="--")),
]
Y_MAX = 8.0


def summary() -> pd.DataFrame:
    ratios: dict = defaultdict(list)
    finals: dict = defaultdict(dict)
    nonfinite = 0
    with open(RAW, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            label, kappa = record["label"].rsplit(" kappa=", 1)
            values = [p["J8"] for p in record["trajectory"]]
            nonfinite += int(not np.all(np.isfinite(values)) or record["diverged"])
            key = (record["problem_name"], label, float(kappa))
            ratios[key].append(record["final"]["J8"] / record["initial"]["J8"])
            finals[key][record["seed"]] = record["final"]["J8"]
    # Sub-NG and Scaled Sub-NG at equal kappa: the same learning up to rounding
    for (problem, label, kappa), by_seed in finals.items():
        if label == "Sub-NG tau=0.25":
            other = finals[(problem, "Scaled Sub-NG tau=0.25", kappa)]
            assert max(abs(by_seed[s] / other[s] - 1) for s in by_seed) < 1e-9, (problem, kappa)
    rows = []
    for (problem, label, kappa), values in sorted(ratios.items()):
        q1, q2, q3 = np.percentile(values, [25, 50, 75])
        rows.append(dict(problem=problem, label=label, kappa=kappa, seeds=len(values), ratio_q1=q1, ratio_median=q2,
                         ratio_q3=q3, runs_above_initial=int(np.sum(np.array(values) > 1.0))))
    frame = pd.DataFrame(rows)
    frame.attrs["nonfinite_or_diverged"] = nonfinite
    return frame


def draw(frame: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(2, 2, figsize=(style.COLUMN_WIDTH_IN, 3.5), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.05, wspace=0.05)
    flat = axes.ravel()
    for index, (ax, (problem, title)) in enumerate(zip(flat, PROBLEMS)):
        ax.axvspan(KAPPAS[0] / 1.2, 2.0, color="#E8E8E8", alpha=0.6, linewidth=0, zorder=0)
        ax.axvline(1.0, color="#777777", linestyle=":", linewidth=0.9, zorder=1)
        ax.axhline(1.0, color=style.BLACK, linestyle="--", linewidth=0.8, zorder=1)
        for label, _, s in SERIES:
            sub = frame[(frame["problem"] == problem) & (frame["label"] == label)].sort_values("kappa")
            x = sub["kappa"].to_numpy()
            y = sub["ratio_median"].to_numpy()
            inside = y <= Y_MAX
            low, high = sub["ratio_q1"].to_numpy(), np.minimum(sub["ratio_q3"].to_numpy(), Y_MAX)
            ax.errorbar(x[inside], y[inside], yerr=[(y - low)[inside], (high - y)[inside]], color=s["color"],
                        marker=s["marker"], linestyle=s["linestyle"], markersize=3.8, linewidth=1.15, elinewidth=0.7,
                        capsize=0, zorder=3)
            for xo in x[~inside]:
                ax.plot([xo], [Y_MAX], marker="^", markersize=5.0, color=s["color"], clip_on=False, zorder=4)
        ax.set_xscale("log", base=2)
        ax.xaxis.set_major_locator(FixedLocator([0.25, 0.5, 1, 2, 4]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlim(KAPPAS[0] / 1.2, KAPPAS[-1] * 1.2)
        ax.set_yscale("log")
        ax.set_ylim(0.55, Y_MAX)
        ax.yaxis.set_major_locator(FixedLocator([0.6, 1, 2, 4, 8]))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set_title(title, fontsize=8.5, pad=2)
        ax.grid(axis="y", which="major")
        style.clean_axes(ax)
        if index % 2 == 0:
            ax.set_ylabel(r"Final / initial objective $\downarrow$")
        if index >= 1:
            ax.set_xlabel(r"Multiple of the bound, $\eta_0/b$")
    legend_ax = flat[-1]
    legend_ax.axis("off")
    handles = [Line2D([], [], markersize=3.8, **s) for *_, s in SERIES]
    legend_ax.legend(handles, [s[1] for s in SERIES], loc="center", frameon=False, handlelength=2.0,
                     handletextpad=0.5, borderaxespad=0.0)
    return fig


def main() -> None:
    frame = summary()
    style.save(draw(frame), "fig_lr_boundary", frame)
    print("non-finite or diverged runs:", frame.attrs["nonfinite_or_diverged"])
    above = frame[frame["runs_above_initial"] > 0]
    print(above[["problem", "label", "kappa", "runs_above_initial", "ratio_median"]].to_string(index=False))
    print("smallest kappa with a run above its initial objective:", above["kappa"].min(),
          "(every run at kappa <= 1.9 ended below its initial objective)" if above["kappa"].min() > 1.9 else "")


if __name__ == "__main__":
    main()
