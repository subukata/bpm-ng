"""Figure 5 of the revision (RQ4): time per update relative to exact NG, both with the precision cut (Numba).

Data: the controlled Numba timing of night 2 (timing/results/20261212_115745_night2_full), stages n2a_warm
(uncut methods, truncation, PDE) and n2a_cut_warm (BPM-NG with the precision cut).  Every process timed 30 batches
of 256 updates from a fixed state after 64 untimed updates; the unit is the process (three, one after another,
pinned to one logical processor).  Within a stage and a process, each time is divided by the time of exact NG with
the precision cut of the same process (Truncated NG K = ng_cut(lambda) = 294 when C > 294, otherwise exact NG,
which then drops no rank).  Markers: median of the three per-process ratios; error bars: their range.

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.figures.fig_runtime_scaling
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

from experiments.rev1.figures import style
from experiments.rev1.methods_numba import ng_cut

RUN = style.REV1 / "timing" / "results" / "20261212_115745_night2_full"
LAMBDA = 8.0
C_SWEEP = [(c, 32) for c in (128, 256, 512, 2048, 8192)]
D_SWEEP = [(2048, d) for d in (4, 8, 32, 128, 512)]

# (stage, label in the timing records, legend text, colour, marker, line style)
SERIES = [
    ("n2a_cut_warm", "BPM-NG tau=0.1 [cut]", r"BPM-NG, $\tau=0.1$", style.BPM_SHADE[0.1], style.BPM_MARKER[0.1], "-"),
    ("n2a_cut_warm", "BPM-NG tau=0.25 [cut]", r"BPM-NG, $\tau=0.25$", style.BPM_SHADE[0.25], style.BPM_MARKER[0.25], "-"),
    ("n2a_cut_warm", "BPM-NG tau=0.5 [cut]", r"BPM-NG, $\tau=0.5$", style.BPM_SHADE[0.5], style.BPM_MARKER[0.5], "-"),
    ("n2a_warm", "Truncated NG K=15", r"Truncated NG, $K=15$", style.TRUNCATION, style.TRUNCATION_MARKER[15], "--"),
    ("n2a_warm", "Truncated NG K=49", r"Truncated NG, $K=49$", style.TRUNCATION, style.TRUNCATION_MARKER[49], "-."),
    ("n2a_warm", "PDE truncated NG K=15", r"PDE + truncation, $K=15$", style.PDE, "*", ":"),
]


def process_medians() -> dict[tuple, dict[str, float]]:
    """(stage, process, C, d) -> label -> median time per update in ns over the 30 batches, at lambda = 8."""
    out: dict[tuple, dict[str, float]] = defaultdict(dict)
    for stage in ("n2a_warm", "n2a_cut_warm"):
        with open(RUN / f"raw_{stage}.jsonl", encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                if record["lam"] != LAMBDA:
                    continue
                assert record["impl"] == "numba" and len(record["times_ns"]) == 30, record["label"]
                key = (stage, record["process"], record["C"], record["d"])
                out[key][record["label"]] = statistics.median(record["times_ns"])
    return out


def reference_label(n_prototypes: int) -> str:
    k = ng_cut(LAMBDA)
    return f"Truncated NG K={k}" if k < n_prototypes else "Exact NG"


def ratios(medians: dict) -> pd.DataFrame:
    rows = []
    for panel, conditions in (("a", C_SWEEP), ("b", D_SWEEP)):
        for n_prototypes, dimension in conditions:
            for stage, label, legend, *_ in SERIES:
                ref = reference_label(n_prototypes)
                per_process, method_ns, ref_ns = [], [], []
                for process in range(3):
                    times = medians[(stage, process, n_prototypes, dimension)]
                    per_process.append(times[label] / times[ref])
                    method_ns.append(times[label])
                    ref_ns.append(times[ref])
                rows.append(dict(panel=panel, C=n_prototypes, d=dimension, lam=LAMBDA, stage=stage, label=label,
                                 legend=legend, reference=ref, processes=len(per_process),
                                 ratio_median=statistics.median(per_process), ratio_min=min(per_process),
                                 ratio_max=max(per_process), method_us_median=statistics.median(method_ns) / 1000,
                                 reference_us_median=statistics.median(ref_ns) / 1000))
    return pd.DataFrame(rows)


def draw(frame: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(2, 1, figsize=(style.COLUMN_WIDTH_IN, 3.55), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.06)
    for ax, panel, variable, xlabel in ((axes[0], "a", "C", r"Number of prototypes, $C$ ($d=32$)"),
                                        (axes[1], "b", "d", r"Dimension, $d$ ($C=2048$)")):
        sub = frame[frame["panel"] == panel]
        ax.axhline(1.0, color=style.BLACK, linestyle="--", linewidth=0.9, zorder=1)
        for _, label, legend, color, marker, linestyle in SERIES:
            s = sub[sub["label"] == label].sort_values(variable)
            x, y = s[variable].to_numpy(), s["ratio_median"].to_numpy()
            ax.errorbar(x, y, yerr=[y - s["ratio_min"].to_numpy(), s["ratio_max"].to_numpy() - y], color=color,
                        marker=marker, linestyle=linestyle, markersize=5.2 if marker == "*" else 4.5,
                        markerfacecolor=color, markeredgecolor=color, elinewidth=0.8, capsize=0, label=legend,
                        zorder=3)
        levels = sorted(sub[variable].unique())
        ax.set_xscale("log", base=2)
        ax.set_xticks(levels, [f"{v:g}" for v in levels])
        ax.minorticks_off()
        ax.set_xlim(levels[0] / 1.25, levels[-1] * 1.25)
        ax.set_ylim(0.0, 1.38)
        ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0, 1.25], ["0", "0.25", "0.5", "0.75", "1", "1.25"])
        ax.set_xlabel(xlabel)
        ax.grid(axis="y", which="major")
        style.clean_axes(ax)
        style.panel_label(ax, f"({panel})", x=-0.16)
    axes[0].text(axes[0].get_xlim()[0] * 1.06, 1.03, "Exact NG", fontsize=8.5, va="bottom", ha="left")
    fig.supylabel(r"Time per update / exact NG $\downarrow$", fontsize=9)
    handles = [Line2D([], [], color=color, marker=marker, linestyle=linestyle, markersize=5.2 if marker == "*" else 4.5)
               for *_, color, marker, linestyle in SERIES]
    fig.legend(handles, [s[2] for s in SERIES], loc="outside upper center", ncol=2, columnspacing=1.2,
               handlelength=2.4, handletextpad=0.5, borderaxespad=0.1)
    return fig


def main() -> None:
    frame = ratios(process_medians())
    fig = draw(frame)
    style.save(fig, "fig_runtime_scaling", frame)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(frame.pivot_table(index="label", columns=["panel", "C", "d"], values="ratio_median").round(3))
        spread = (frame["ratio_max"] - frame["ratio_min"]) / frame["ratio_median"]
        print(f"largest process range / median: {spread.max():.4f}")


if __name__ == "__main__":
    main()
