"""New figure of the revision (RQ6): time to reach every target, tuned learning rates (E3), all seven problems.

Data: tuning/results/20261212_160300_time_to_target/curves.csv (rev1/tuning/time_to_target.py).  A target is the
fraction f of the reduction of the NG objective (lambda = 8) that exact NG achieves on the same seed; every f on a grid
of 0.001 is shown (no target value is chosen).  A run reaches f at the first checkpoint (every 500 updates) with the
objective at or below the target; the time is the number of updates times the median per-update time of the Numba
implementation (exact NG and BPM-NG with the precision cut, Scaled Sub-NG with its cut).  Lines: median over the 32
seeds, drawn while at least 17 seeds reach f (the median is finite).  Each method runs with its own tuned learning-rate
schedule (Optuna TPE, 40 trials, adopted on validation seeds).

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.figures.fig_time_to_target
"""
from __future__ import annotations

import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

from experiments.rev1.figures import style

CURVES = style.REV1 / "tuning" / "results" / "20261212_160300_time_to_target" / "curves.csv"
# in the order of the dimension
PROBLEMS = [("digits70k", "Digits70k", 784), ("fashion70k", "Fashion70k", 784), ("worms_64", "Worms64", 64),
            ("synthetic-large", "Synthetic", 32), ("birch1", "Birch1", 2), ("birch2", "Birch2", 2), ("worms_2", "Worms2", 2)]
# (method in curves.csv, legend, style)
SERIES = [
    ("Exact NG", "Exact NG", dict(style.METHOD_STYLE["Exact NG"])),
    ("BPM-NG tau=0.1", r"BPM-NG, $\tau=0.1$", dict(color=style.BPM_SHADE[0.1], marker=style.BPM_MARKER[0.1], linestyle="-")),
    ("BPM-NG tau=0.25", r"BPM-NG, $\tau=0.25$", dict(color=style.BPM_SHADE[0.25], marker=style.BPM_MARKER[0.25], linestyle="-")),
    ("Truncated NG K=49", r"Truncated NG, $K=49$", dict(color=style.TRUNCATION, marker=style.TRUNCATION_MARKER[49], linestyle="-.")),
    ("Scaled Sub-NG tau=0.25", r"Scaled Sub-NG, $\tau=0.25$", dict(style.METHOD_STYLE["Scaled Sub-NG"])),
]


def draw(curves: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(4, 2, figsize=(style.COLUMN_WIDTH_IN, 5.1), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.05, wspace=0.05)
    flat = axes.ravel()
    for index, (ax, (problem, title, dimension)) in enumerate(zip(flat, PROBLEMS)):
        sub = curves[curves["problem"] == problem]
        for method, _, s in SERIES:
            line = sub[(sub["method"] == method) & np.isfinite(sub["numba_s_median"])].sort_values("f")
            ax.plot(line["f"], line["numba_s_median"], color=s["color"], linestyle=s["linestyle"], linewidth=1.15,
                    drawstyle="steps-post")
            end = line.iloc[-1]
            ax.plot([end["f"]], [end["numba_s_median"]], color=s["color"], marker=s["marker"], markersize=4.0,
                    linestyle="none")
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_xlim(0.0, 1.04)
        ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
        ax.set_title(f"{title} ($d={dimension}$)", fontsize=8.5, pad=2)
        ax.grid(which="major")
        style.clean_axes(ax)
        if index % 2 == 0:
            ax.set_ylabel("Time (s)")
        if index >= 5:
            ax.set_xlabel(r"Target fraction, $f$")
    legend_ax = flat[-1]
    legend_ax.axis("off")
    handles = [Line2D([], [], markersize=4.0, **s) for *_, s in SERIES]
    legend_ax.legend(handles, [s[1] for s in SERIES], loc="center", frameon=False, handlelength=2.2,
                     handletextpad=0.5, borderaxespad=0.0)
    return fig


def plotted_steps(curves: pd.DataFrame) -> pd.DataFrame:
    """The plotted step functions by their change points (the first f of each new median time, and the last f)."""
    parts = []
    for method, *_ in SERIES:
        for problem, *_ in PROBLEMS:
            line = curves[(curves["problem"] == problem) & (curves["method"] == method)
                          & np.isfinite(curves["numba_s_median"])].sort_values("f")
            change = line["numba_s_median"].ne(line["numba_s_median"].shift())
            change.iloc[-1] = True
            parts.append(line.loc[change, ["problem", "method", "f", "seeds_reached", "updates_median",
                                           "numba_s_median"]])
    return pd.concat(parts, ignore_index=True)


def main() -> None:
    curves = pd.read_csv(CURVES)
    fig = draw(curves)
    style.save(fig, "fig_time_to_target", plotted_steps(curves))


if __name__ == "__main__":
    sys.exit(main())
