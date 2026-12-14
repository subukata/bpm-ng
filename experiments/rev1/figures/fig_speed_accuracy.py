"""Figure 6 of the revision (RQ5): speed and retained objective reduction at C=2048, d=32, lambda=8.

Objective values: the 32-seed runs of the large-scale problem (seeds32/results/20261211_164229_large_full; seeds 0-7
are the submitted runs).  Speed: the controlled Numba timing of night 2 (timing/results/20261212_115745_night2_full,
stages n2a_warm and n2a_cut_warm at C=2048, d=32), per-update times from a fixed state; the reference is exact NG
with the precision cut (Truncated NG K=294) of the same process.  BPM-NG runs with its precision cut (K'), except
tau=0, which has no cut version (the update of tau=0 drops no rank).

S = T_exact / T_method (median over three processes; error bars: range), R = 100 (J_init - J) / (J_init - J_exact)
per seed (median over 32 seeds; error bars: interquartile range).  The representative setting is chosen by the
submitted rule (Appendix: endpoints tau=0 and exact NG, signed perpendicular distance after normalization).
Panels (b), (c): median and interquartile range over 32 seeds of the objective at the checkpoints; in (c) the time
of a checkpoint is the number of processed inputs times the median per-update time of the method.

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.figures.fig_speed_accuracy
"""
from __future__ import annotations

import json
import math
import statistics
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, NullFormatter, NullLocator

from experiments.rev1.figures import style

LEARNING = style.REV1 / "seeds32" / "results" / "20261211_164229_large_full" / "raw.jsonl"
TIMING = style.REV1 / "timing" / "results" / "20261212_115745_night2_full"
CONDITION = (2048, 32, 8.0)
REFERENCE = "Truncated NG K=294"  # exact NG with the precision cut at C=2048, lambda=8
TAUS = ["0", "0.05", "0.1", "0.15", "0.2", "0.25", "0.5", "0.75"]
TRUNCATION_K = [15, 25, 49, 73]
REPRESENTATIVE = "0.1"


def timing_label(label: str) -> str:
    """Label of the timed variant: BPM-NG with its precision cut for 0 < tau."""
    return f"{label} [cut]" if label.startswith("BPM-NG") and label != "BPM-NG tau=0" else label


def per_update_ns() -> dict[int, dict[str, float]]:
    """process -> timed label -> median time per update (ns) at C=2048, d=32, lambda=8."""
    out: dict[int, dict[str, float]] = defaultdict(dict)
    for stage in ("n2a_warm", "n2a_cut_warm"):
        with open(TIMING / f"raw_{stage}.jsonl", encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                if (record["C"], record["d"], record["lam"]) != CONDITION:
                    continue
                label = record["label"]
                if stage == "n2a_warm" and label == REFERENCE:
                    label = REFERENCE + " (uncut stage)"
                out[record["process"]][label] = statistics.median(record["times_ns"])
    return out


def learning_runs() -> dict[str, dict[int, dict]]:
    out: dict[str, dict[int, dict]] = defaultdict(dict)
    with open(LEARNING, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            out[record["label"]][record["seed"]] = record
    return out


def quartiles(values: list[float]) -> tuple[float, float, float]:
    q1, q2, q3 = np.percentile(values, [25, 50, 75])
    return float(q1), float(q2), float(q3)


def speed_retained(runs: dict, times: dict) -> pd.DataFrame:
    seeds = sorted(runs["Exact NG"])
    assert len(seeds) == 32
    rows = []
    labels = [f"BPM-NG tau={t}" for t in TAUS] + [f"Truncated NG K={k}" for k in TRUNCATION_K]
    for label in labels:
        timed = timing_label(label)
        # the reference of a stage is timed in the same process and stage
        reference = REFERENCE if timed.endswith("[cut]") else REFERENCE + " (uncut stage)"
        speeds = [times[p][reference] / times[p][timed] for p in range(3)]
        retained = []
        for seed in seeds:
            initial = runs["Exact NG"][seed]["initial"]["J8"]
            assert runs[label][seed]["initial"]["J8"] == initial
            exact = runs["Exact NG"][seed]["final"]["J8"]
            assert initial > exact
            retained.append(100.0 * (initial - runs[label][seed]["final"]["J8"]) / (initial - exact))
        r1, r2, r3 = quartiles(retained)
        family = "BPM-NG" if label.startswith("BPM-NG") else "Truncated NG"
        parameter = label.split("=")[1]
        rows.append(dict(label=label, timed=timed, family=family, parameter=parameter,
                         S_median=statistics.median(speeds), S_min=min(speeds), S_max=max(speeds),
                         R_median=r2, R_q1=r1, R_q3=r3, seeds=len(seeds), processes=3,
                         us_per_update=statistics.median(times[p][timed] for p in range(3)) / 1000))
    frame = pd.DataFrame(rows)
    # knee: the submitted rule with tau=0 and exact NG (S=1, R=100) as endpoints
    bpm = frame[frame["family"] == "BPM-NG"].set_index("parameter")
    s0, r0 = bpm.loc["0", "S_median"], bpm.loc["0", "R_median"]
    distance = ((bpm["S_median"] - 1.0) / (s0 - 1.0) + (bpm["R_median"] - r0) / (100.0 - r0) - 1.0) / math.sqrt(2)
    interior = distance.drop("0")
    knee = interior.idxmax()
    frame["knee_distance"] = frame["parameter"].map(distance.to_dict()).where(frame["family"] == "BPM-NG")
    frame["representative"] = (frame["family"] == "BPM-NG") & (frame["parameter"] == knee)
    assert knee == REPRESENTATIVE, knee
    return frame


def trajectories(runs: dict, times: dict) -> pd.DataFrame:
    rows = []
    for label, timed in (("Exact NG", REFERENCE), (f"BPM-NG tau={REPRESENTATIVE}", f"BPM-NG tau={REPRESENTATIVE} [cut]")):
        seconds_per_update = statistics.median(times[p][timed] for p in range(3)) * 1e-9
        by_t: dict[int, list[float]] = defaultdict(list)
        for record in runs[label].values():
            for point in record["trajectory"]:
                by_t[point["t"]].append(point["J8"])
        for t, values in sorted(by_t.items()):
            q1, q2, q3 = quartiles(values)
            rows.append(dict(label=label, timed=timed, t=t, seconds=t * seconds_per_update, J8_median=q2,
                             J8_q1=q1, J8_q3=q3, seeds=len(values)))
    return pd.DataFrame(rows)


def draw(sr: pd.DataFrame, traj: pd.DataFrame) -> plt.Figure:
    fig = plt.figure(figsize=(style.COLUMN_WIDTH_IN, 4.3), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.04, wspace=0.03)
    grid = fig.add_gridspec(2, 2, height_ratios=[1.55, 1.0])
    ax = fig.add_subplot(grid[0, :])
    axb = fig.add_subplot(grid[1, 0])
    axc = fig.add_subplot(grid[1, 1], sharey=axb)

    # (a) speed and retained reduction
    bpm = sr[sr["family"] == "BPM-NG"].sort_values("S_median")
    trunc = sr[sr["family"] == "Truncated NG"].sort_values("S_median")
    for frame, color, marker, linestyle in ((bpm, style.BLUE, "o", "-"),
                                            (trunc, style.TRUNCATION, style.TRUNCATION_MARKER[49], "--")):
        x, y = frame["S_median"].to_numpy(), frame["R_median"].to_numpy()
        ax.errorbar(x, y, xerr=[x - frame["S_min"].to_numpy(), frame["S_max"].to_numpy() - x],
                    yerr=[y - frame["R_q1"].to_numpy(), frame["R_q3"].to_numpy() - y], color=color, marker=marker,
                    linestyle=linestyle, markersize=4.3, elinewidth=0.8, capsize=0, zorder=3)
    knee = bpm[bpm["representative"]].iloc[0]
    ax.plot([knee["S_median"]], [knee["R_median"]], marker="o", markersize=8.0, markerfacecolor="none",
            markeredgecolor=style.BLACK, markeredgewidth=1.1, linestyle="none", zorder=4)
    ax.plot([1.0], [100.0], marker="X", color=style.BLACK, markersize=6.5, linestyle="none", zorder=5)
    ax.annotate("Exact NG", (1.0, 100.0), xytext=(0, 5), textcoords="offset points", ha="center", va="bottom",
                fontsize=8.5)
    # point labels: tau for BPM-NG (0.15 and 0.2 unlabelled, named in the caption), K for truncation
    offsets = {"0": (-4, -2, "right", "top"), "0.05": (-4, -3, "right", "top"), "0.1": (6, 3, "left", "bottom"),
               "0.25": (-4, -3, "right", "top"), "0.5": (2, -5, "left", "top"), "0.75": (-3, -5, "left", "top")}
    for _, row in bpm.iterrows():
        if row["parameter"] not in offsets:
            continue
        dx, dy, ha, va = offsets[row["parameter"]]
        text = rf"$\tau={row['parameter']}$" if row["parameter"] in ("0", "0.75") else row["parameter"]
        ax.annotate(text, (row["S_median"], row["R_median"]), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va=va, fontsize=8, color=style.BLUE)
    toffsets = {15: (6, 0, "left", "center"), 25: (5, 4, "left", "bottom"), 49: (2, 4, "left", "bottom"),
                73: (-2, 4, "right", "bottom")}
    for _, row in trunc.iterrows():
        dx, dy, ha, va = toffsets[int(row["parameter"])]
        text = rf"$K={row['parameter']}$" if int(row["parameter"]) == 15 else row["parameter"]
        ax.annotate(text, (row["S_median"], row["R_median"]), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va=va, fontsize=8, color=style.TRUNCATION)
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(FixedLocator([0.75, 1, 1.5, 2, 3, 4, 6, 8]))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlim(0.66, 9.0)
    ax.set_ylim(84.5, 102.6)
    ax.set_yticks([85, 90, 95, 100])
    ax.set_xlabel(r"Speedup over exact NG, $S$ $\uparrow$")
    ax.set_ylabel(r"Retained reduction, $R$ (%) $\uparrow$")
    ax.grid(which="major")
    style.clean_axes(ax)
    style.panel_label(ax, "(a)", x=-0.15)

    # (b), (c) objective against inputs and time at the representative setting
    for axis, column, xlabel in ((axb, "t", "Processed inputs"), (axc, "seconds", "Learning time (s)")):
        for label, color, marker in (("Exact NG", style.BLACK, "X"), (f"BPM-NG tau={REPRESENTATIVE}", style.BLUE, "o")):
            s = traj[traj["label"] == label].sort_values("t")
            axis.fill_between(s[column], s["J8_q1"], s["J8_q3"], color=color, alpha=0.18, linewidth=0)
            axis.plot(s[column], s["J8_median"], color=color, marker=marker, markersize=3.8, linewidth=1.2)
        axis.set_xlabel(xlabel)
        axis.grid(axis="y", which="major")
        style.clean_axes(axis)
    axb.set_xticks([0, 4000, 8000, 12000], ["0", "4k", "8k", "12k"])
    axc.set_xticks([0, 0.2, 0.4, 0.6], ["0", "0.2", "0.4", "0.6"])
    axb.set_ylabel(r"NG objective $\downarrow$")
    plt.setp(axc.get_yticklabels(), visible=False)
    style.panel_label(axb, "(b)", x=-0.33)
    style.panel_label(axc, "(c)", x=-0.12)

    handles = [Line2D([], [], color=style.BLUE, marker="o", markersize=4.3, label="BPM-NG"),
               Line2D([], [], color=style.TRUNCATION, marker=style.TRUNCATION_MARKER[49], linestyle="--",
                      markersize=4.3, label="Truncated NG"),
               Line2D([], [], color=style.BLACK, marker="X", markersize=5.5, label="Exact NG")]
    fig.legend(handles=handles, loc="outside upper center", ncol=3, columnspacing=1.2, handlelength=2.2,
               handletextpad=0.5, borderaxespad=0.1)
    return fig


def main() -> None:
    runs, times = learning_runs(), per_update_ns()
    sr, traj = speed_retained(runs, times), trajectories(runs, times)
    data = pd.concat([sr.assign(panel="a"), traj.assign(panel="b,c")], ignore_index=True)
    style.save(draw(sr, traj), "fig_speed_accuracy", data)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(sr[["label", "S_median", "S_min", "S_max", "R_median", "R_q1", "R_q3", "knee_distance",
                  "us_per_update"]].round(4).to_string(index=False))
        final = traj[traj["t"] == 12000]
        print(final[["label", "seconds", "J8_median", "J8_q1", "J8_q3"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
