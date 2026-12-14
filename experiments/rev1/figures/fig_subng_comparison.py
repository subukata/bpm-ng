"""Figure 4 of the revision (RQ3): conditional-mean distortion of Sub-NG and Scaled Sub-NG, final objectives.

Panels (a), (b): the submitted fixed-state analysis (experiments/efficiency/results/subsampled_target_distortion.csv,
16 states with C=64, d=16, lambda=8; analytic conditional means), drawn as in the submitted figure
(experiments/compact_figures.py, plot_subsampling_mean_distortion): median and interquartile range over the states.
Panels (c), (d): the final NG objective of the C=32 online protocol over 32 seeds
(seeds32/results/20261211_164000_online_full; seeds 0-7 are the submitted runs); median and interquartile range.
The three candidate-based methods share the candidate draws at each tau.

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.figures.fig_subng_comparison
"""
from __future__ import annotations

import json
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from experiments.rev1.figures import style

DISTORTION = style.PAPER / "experiments" / "efficiency" / "results" / "subsampled_target_distortion.csv"
ONLINE = style.REV1 / "seeds32" / "results" / "20261211_164000_online_full" / "raw.jsonl"
TAUS = [0.0, 0.25, 0.5, 0.75, 1.0]
FAMILIES = ["BPM-NG", "Scaled Sub-NG", "Sub-NG"]  # the order of the submitted legend


def distortion_summary() -> pd.DataFrame:
    frame = pd.read_csv(DISTORTION)
    frame = frame[frame["tau"].isin(TAUS)].copy()
    cosine = np.cos(np.deg2rad(frame["mean_direction_angle_degrees"]))
    magnitude = frame["mean_magnitude_ratio"] / frame["inclusion_probability"]
    frame["scaled_relative_mean_error"] = np.sqrt(np.maximum(0.0, magnitude**2 + 1.0 - 2.0 * magnitude * cosine))
    rows = []
    for tau, group in frame.groupby("tau"):
        row = dict(tau=tau, states=group["state"].nunique(), expected_candidates=group["expected_candidates"].median())
        for column, name in (("relative_mean_bias", "sub_error"), ("scaled_relative_mean_error", "scaled_error"),
                             ("mean_direction_angle_degrees", "angle")):
            q1, q2, q3 = np.percentile(group[column], [25, 50, 75])
            row.update({f"{name}_q1": q1, f"{name}_median": q2, f"{name}_q3": q3})
        rows.append(row)
    return pd.DataFrame(rows).sort_values("expected_candidates")


def final_objectives() -> tuple[pd.DataFrame, dict]:
    finals: dict = defaultdict(dict)
    with open(ONLINE, encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            label = record["label"]
            family = next((f for f in FAMILIES if label.startswith(f + " tau=")), None)
            if family is None:
                continue
            tau = float(label.split("=")[1])
            finals[(record["problem_name"], family, tau)][record["seed"]] = record["final"]["J8"]
    rows = []
    for (problem, family, tau), by_seed in sorted(finals.items()):
        q1, q2, q3 = np.percentile(list(by_seed.values()), [25, 50, 75])
        rows.append(dict(problem=problem, family=family, tau=tau, seeds=len(by_seed), J8_q1=q1, J8_median=q2,
                         J8_q3=q3))
    # paired comparison of the text: Scaled Sub-NG above BPM-NG at tau < 1
    pairs = higher = 0
    for problem in ("synthetic", "digits"):
        for tau in TAUS[:-1]:
            bpm, scaled = finals[(problem, "BPM-NG", tau)], finals[(problem, "Scaled Sub-NG", tau)]
            assert bpm.keys() == scaled.keys() and len(bpm) == 32
            pairs += len(bpm)
            higher += sum(scaled[s] > bpm[s] for s in bpm)
    return pd.DataFrame(rows), {"pairs": pairs, "scaled_above_bpm": higher}


def draw(summary: pd.DataFrame, objectives: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(2, 2, figsize=(style.COLUMN_WIDTH_IN, 3.75), layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.06, wspace=0.06)
    mean_ax, angle_ax, synthetic_ax, digits_ax = axes.ravel()
    x = summary["expected_candidates"].to_numpy()
    bpm, sub, scaled = (style.METHOD_STYLE[name] for name in ("BPM-NG", "Sub-NG", "Scaled Sub-NG"))

    for prefix, s in (("sub_error", sub), ("scaled_error", scaled)):
        mean_ax.fill_between(x, summary[f"{prefix}_q1"], summary[f"{prefix}_q3"], color=s["color"], alpha=0.15,
                             linewidth=0)
        mean_ax.plot(x, summary[f"{prefix}_median"], **s)
    angle_ax.fill_between(x, summary["angle_q1"], summary["angle_q3"], color=sub["color"], alpha=0.15, linewidth=0)
    angle_ax.plot(x, summary["angle_median"], **scaled)
    angle_ax.plot(x, summary["angle_median"], **sub)
    for ax in (mean_ax, angle_ax):
        ax.plot(x, np.zeros(len(x)), clip_on=False, zorder=12, **bpm)
        ax.set_xlim(0.0, 66.0)
        ax.set_xticks([0, 32, 64])
        ax.set_xlabel("Expected candidates\n" + r"per update, $\mathbb{E}[M]$")
        ax.grid(which="major")
        style.clean_axes(ax)
    mean_ax.set_ylim(-0.08, 3.05)
    mean_ax.set_yticks([0, 1, 2, 3])
    mean_ax.set_ylabel(r"Relative mean error $\downarrow$")
    angle_ax.set_ylim(-1.8, 58.5)
    angle_ax.set_yticks([0, 20, 40, 60])
    angle_ax.set_ylabel("Angle to NG (\u00b0) $\\downarrow$")

    for ax, problem, title in ((synthetic_ax, "synthetic", "Synthetic"), (digits_ax, "digits", "Digits")):
        sub_frame = objectives[objectives["problem"] == problem]
        for family in FAMILIES:
            s = style.METHOD_STYLE[family]
            values = sub_frame[sub_frame["family"] == family].sort_values("tau")
            ax.fill_between(values["tau"], values["J8_q1"], values["J8_q3"], color=s["color"], alpha=0.15,
                            linewidth=0)
            ax.plot(values["tau"], values["J8_median"], **s)
        ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
        ax.set_xlabel(r"Candidate control, $\tau$")
        ax.set_title(title, fontsize=9, pad=3)
        ax.grid(axis="y", which="major")
        style.clean_axes(ax)
    synthetic_ax.set_ylabel(r"Final NG objective $\downarrow$")
    for ax, text in zip(axes.ravel(), ("(a)", "(b)", "(c)", "(d)")):
        style.panel_label(ax, text, x=-0.36, y=1.03)

    handles = [Line2D([], [], markersize=4.5, **style.METHOD_STYLE[name]) for name in FAMILIES]
    fig.legend(handles, FAMILIES, loc="outside upper center", ncol=3, columnspacing=1.2, handlelength=2.2,
               handletextpad=0.5, borderaxespad=0.1)
    return fig


def main() -> None:
    summary = distortion_summary()
    objectives, paired = final_objectives()
    data = pd.concat([summary.assign(panel="a,b"), objectives.assign(panel="c,d")], ignore_index=True)
    style.save(draw(summary, objectives), "fig_subng_comparison", data)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summary.round(4).to_string(index=False))
        print(objectives.pivot_table(index=["problem", "tau"], columns="family", values="J8_median").round(4))
    print(f"Scaled Sub-NG above BPM-NG at tau < 1: {paired['scaled_above_bpm']} of {paired['pairs']} pairs")


if __name__ == "__main__":
    main()
