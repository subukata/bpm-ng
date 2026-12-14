"""Plot the large-scale end-to-end learning comparisons."""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments.artifacts import ROOT
from experiments.plotting import clean_axes, save_figure, style_for


TAUS = np.array(
    [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.50, 0.75, 1.0]
)
N_PROTOTYPES = 2048
NEIGHBORHOOD_SCALE = 8.0


def add_budget_and_knee_columns(
    summary: pd.DataFrame,
) -> tuple[pd.DataFrame, float]:
    """Add theoretical budgets and select a knee from the median curve."""
    summary = summary.copy().sort_values("tau")
    p_keep = -np.expm1(-1.0 / NEIGHBORHOOD_SCALE)
    p_drop = np.exp(-1.0 / NEIGHBORHOOD_SCALE)
    summary["candidate_probability"] = (
        p_keep + summary["tau"] * p_drop
    )
    summary["expected_candidates"] = (
        N_PROTOTYPES * summary["candidate_probability"]
    )
    summary["candidate_rate_percent"] = (
        100.0 * summary["candidate_probability"]
    )

    tau_zero = summary.iloc[0]
    tau_one = summary.iloc[-1]
    speed_range = (
        tau_zero["speedup_median"] - tau_one["speedup_median"]
    )
    retained_range = (
        tau_one["retained_median"] - tau_zero["retained_median"]
    )
    if speed_range <= 0.0 or retained_range <= 0.0:
        raise ValueError("Pareto endpoint medians do not define a trade-off.")
    summary["normalized_speedup"] = (
        summary["speedup_median"] - tau_one["speedup_median"]
    ) / speed_range
    summary["normalized_retained_reduction"] = (
        summary["retained_median"] - tau_zero["retained_median"]
    ) / retained_range
    summary["knee_score"] = (
        summary["normalized_speedup"]
        + summary["normalized_retained_reduction"]
        - 1.0
    ) / np.sqrt(2.0)
    interior = summary[
        (summary["tau"] > summary["tau"].min())
        & (summary["tau"] < summary["tau"].max())
    ]
    representative_tau = float(
        interior.loc[interior["knee_score"].idxmax(), "tau"]
    )
    summary["is_representative"] = np.isclose(
        summary["tau"],
        representative_tau,
    )
    return summary, representative_tau


def main() -> None:
    plot_speed_accuracy_tradeoff()
    plot_learning_rate_sensitivity()


def plot_speed_accuracy_tradeoff() -> None:
    runs = pd.read_csv(
        ROOT / "large_scale_learning/results/runs_raw.csv"
    )
    exact = runs[runs["method"] == "Exact NG"][
        ["seed", "runtime_seconds", "ng_objective_reduction"]
    ].rename(
        columns={
            "runtime_seconds": "exact_runtime_seconds",
            "ng_objective_reduction": "exact_objective_reduction",
        }
    )
    paired = runs[
        runs["method"].isin(
            [f"BPM-NG tau={tau:g}" for tau in TAUS]
        )
    ].merge(exact, on="seed", validate="many_to_one")
    paired["speedup"] = (
        paired["exact_runtime_seconds"] / paired["runtime_seconds"]
    )
    paired["retained_reduction_percent"] = (
        100.0
        * paired["ng_objective_reduction"]
        / paired["exact_objective_reduction"]
    )
    summary = (
        paired.groupby("tau")
        .agg(
            speedup_median=("speedup", "median"),
            speedup_q25=("speedup", lambda x: x.quantile(0.25)),
            speedup_q75=("speedup", lambda x: x.quantile(0.75)),
            retained_median=("retained_reduction_percent", "median"),
            retained_q25=(
                "retained_reduction_percent",
                lambda x: x.quantile(0.25),
            ),
            retained_q75=(
                "retained_reduction_percent",
                lambda x: x.quantile(0.75),
            ),
            seed_count=("seed", "nunique"),
        )
        .reset_index()
        .sort_values("tau")
    )
    summary, representative_tau = add_budget_and_knee_columns(summary)
    paired = paired.merge(
        summary[
            [
                "tau",
                "candidate_probability",
                "expected_candidates",
                "candidate_rate_percent",
                "is_representative",
            ]
        ],
        on="tau",
        validate="many_to_one",
    )

    trajectory_raw = pd.read_csv(
        ROOT / "large_scale_learning/results/trajectory_raw.csv"
    )
    representative_method = f"BPM-NG tau={representative_tau:g}"
    method_order = ("Exact NG", representative_method)
    missing = set(method_order) - set(trajectory_raw["method"])
    if missing:
        raise ValueError(f"Missing methods: {sorted(missing)}")
    trajectory_raw = trajectory_raw[
        trajectory_raw["method"].isin(method_order)
    ].copy()
    trajectory = (
        trajectory_raw.groupby(["method", "iteration"])
        .agg(
            kernel_seconds=("kernel_seconds", "median"),
            objective=("ng_objective", "median"),
            q25=("ng_objective", lambda x: x.quantile(0.25)),
            q75=("ng_objective", lambda x: x.quantile(0.75)),
            seed_count=("seed", "nunique"),
        )
        .reset_index()
    )

    cmap = mpl.colormaps["viridis"]
    norm = mpl.colors.Normalize(0.0, 1.0)
    marker_cycle = ("o", "s", "^", "D", "P", "v", "<", ">", "X")
    markers = dict(zip(TAUS, marker_cycle))
    annotation_offsets = {
        0.0: (6, 6),
        0.05: (7, -13),
        0.10: (8, -11),
        0.15: (9, 2),
        0.20: (10, 4),
        0.25: (10, 10),
        0.50: (14, -17),
        0.75: (16, 8),
        1.0: (-15, 10),
    }
    fig, axes = plt.subplots(
        1,
        3,
        figsize=(7.0, 2.65),
        gridspec_kw={"width_ratios": (1.25, 1.0, 1.0)},
        layout="constrained",
    )
    ax = axes[0]
    ax.axvline(
        1.0, color="#777777", linestyle=":", linewidth=0.9, zorder=1
    )
    ax.axhline(
        100.0, color="#777777", linestyle=":", linewidth=0.9, zorder=1
    )
    ax.plot(
        summary["speedup_median"],
        summary["retained_median"],
        color="#555555",
        linewidth=1.1,
        zorder=4,
    )
    for tau in TAUS:
        color = cmap(norm(tau))
        raw_values = paired[paired["tau"] == tau]
        median = summary[summary["tau"] == tau].iloc[0]
        ax.scatter(
            raw_values["speedup"],
            raw_values["retained_reduction_percent"],
            color=color,
            marker=markers[tau],
            s=15,
            alpha=0.23,
            linewidths=0.35,
            edgecolors="white",
            zorder=5,
        )
        ax.errorbar(
            median["speedup_median"],
            median["retained_median"],
            xerr=[
                [
                    median["speedup_median"]
                    - median["speedup_q25"]
                ],
                [
                    median["speedup_q75"]
                    - median["speedup_median"]
                ],
            ],
            yerr=[
                [
                    median["retained_median"]
                    - median["retained_q25"]
                ],
                [
                    median["retained_q75"]
                    - median["retained_median"]
                ],
            ],
            fmt=markers[tau],
            markersize=7.2,
            color=color,
            markeredgecolor="#333333",
            markeredgewidth=0.5,
            ecolor=color,
            elinewidth=1.0,
            capsize=2.2,
            zorder=8,
        )
        if bool(median["is_representative"]):
            ax.scatter(
                [median["speedup_median"]],
                [median["retained_median"]],
                facecolors="none",
                edgecolors="#111111",
                linewidths=1.0,
                marker="o",
                s=86,
                zorder=9,
            )
        ax.annotate(
            f"{median['candidate_rate_percent']:.0f}%",
            (
                median["speedup_median"],
                median["retained_median"],
            ),
            xytext=annotation_offsets[tau],
            textcoords="offset points",
            color="#333333",
            fontsize=6.8,
            arrowprops={
                "arrowstyle": "-",
                "color": color,
                "linewidth": 0.4,
                "alpha": 0.7,
                "shrinkA": 1.5,
                "shrinkB": 2.0,
            },
        )
    ax.scatter(
        [1.0],
        [100.0],
        facecolors="white",
        edgecolors="#111111",
        linewidths=1.2,
        marker="*",
        s=105,
        zorder=6,
    )
    ax.set_xlabel("Speedup vs exact NG ↑")
    ax.set_ylabel("Retained reduction (%) ↑")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1.0, 2.0, 4.0, 8.0, 16.0], ["1", "2", "4", "8", "16"])
    ax.set_xlim(0.85, max(16.8, paired["speedup"].max() * 1.04))
    ax.set_ylim(
        min(85.5, paired["retained_reduction_percent"].min() - 0.5),
        101.0,
    )
    clean_axes(ax, "major")

    labels = {
        "Exact NG": "Exact NG",
        representative_method: (
            rf"BPM-NG, $\tau={representative_tau:g}$"
        ),
    }
    for trajectory_ax, x_column in zip(
        axes[1:], ("iteration", "kernel_seconds")
    ):
        for method in method_order:
            values = trajectory[
                trajectory["method"] == method
            ].sort_values("iteration")
            style = style_for(method)
            trajectory_ax.fill_between(
                values[x_column],
                values["q25"],
                values["q75"],
                color=style["color"],
                alpha=0.10,
            )
            trajectory_ax.plot(
                values[x_column],
                values["objective"],
                label=labels[method],
                **style,
            )
        clean_axes(trajectory_ax, "y")
    axes[1].set_xlabel("Processed inputs")
    axes[1].set_xticks(
        [0, 4000, 8000, 12000],
        ["0", "4k", "8k", "12k"],
    )
    axes[2].set_xlabel("Learning-kernel time (s)")
    axes[1].set_ylabel(r"Fixed-$\lambda$ NG objective ↓")
    axes[1].sharey(axes[2])
    axes[2].tick_params(labelleft=False)
    axes[2].legend(loc="upper right", fontsize=7.2)
    for panel, panel_ax in zip(("(a)", "(b)", "(c)"), axes):
        panel_ax.text(
            -0.18,
            1.02,
            panel,
            transform=panel_ax.transAxes,
            fontweight="bold",
        )

    save_figure(
        fig,
        "fig21_large_scale_speed_accuracy",
        pd.concat(
            [
                paired.assign(record_type="pareto_seed"),
                summary.assign(record_type="pareto_summary"),
                trajectory.assign(record_type="trajectory"),
            ],
            ignore_index=True,
        ),
    )


def plot_learning_rate_sensitivity() -> None:
    raw = pd.read_csv(
        ROOT
        / "large_scale_learning/results/learning_rate_runs_raw.csv"
    )
    expected_methods = {
        "Exact NG",
        "BPM-NG tau=0.25",
        "Scale-corrected Subsampled NG tau=0.25",
    }
    if set(raw["method"]) != expected_methods:
        raise ValueError("Unexpected learning-rate sensitivity methods.")
    if set(raw["learning_rate_multiplier"]) != {
        0.5,
        1.0,
        2.0,
        4.0,
        8.0,
        16.0,
    }:
        raise ValueError(
            "Expected learning-rate multipliers 0.5, 1, 2, 4, 8, and 16."
        )
    summary = (
        raw.groupby(
            ["method", "learning_rate_multiplier"]
        )
        .agg(
            objective=("final_ng_objective", "median"),
            q25=("final_ng_objective", lambda x: x.quantile(0.25)),
            q75=("final_ng_objective", lambda x: x.quantile(0.75)),
            seed_count=("seed", "nunique"),
        )
        .reset_index()
    )
    method_order = (
        "Exact NG",
        "BPM-NG tau=0.25",
        "Scale-corrected Subsampled NG tau=0.25",
    )
    method_labels = {
        "Exact NG": "NG",
        "BPM-NG tau=0.25": "BPM-NG",
        "Scale-corrected Subsampled NG tau=0.25": "Scaled Sub-NG",
    }
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(7.0, 2.8),
        layout="constrained",
    )
    for panel_index, (ax, maximum_multiplier) in enumerate(
        zip(axes, (16.0, 8.0))
    ):
        for method in method_order:
            values = summary[
                (summary["method"] == method)
                & (
                    summary["learning_rate_multiplier"]
                    <= maximum_multiplier
                )
            ].sort_values("learning_rate_multiplier")
            style = style_for(method)
            ax.fill_between(
                values["learning_rate_multiplier"],
                values["q25"],
                values["q75"],
                color=style["color"],
                alpha=0.10,
            )
            ax.plot(
                values["learning_rate_multiplier"],
                values["objective"],
                label=method_labels[method],
                **style,
            )
        ax.set_xscale("log", base=2)
        ticks = [0.5, 1, 2, 4, 8]
        if maximum_multiplier == 16.0:
            ticks.append(16)
        ax.set_xticks(
            ticks,
            [f"{value:g}" for value in ticks],
        )
        ax.set_xlabel(r"Learning-rate multiplier for $\eta_t$")
        ax.set_title(
            "Full range" if maximum_multiplier == 16.0 else "Zoom to $8\\eta_t$"
        )
        ax.text(
            -0.12,
            1.02,
            f"({chr(ord('a') + panel_index)})",
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "y")
    axes[0].set_ylim(bottom=45.5)
    axes[1].set_ylim(45.5, 52.0)
    axes[0].set_ylabel(r"Fixed-$\lambda$ NG objective ↓")
    axes[1].set_ylabel(r"Fixed-$\lambda$ NG objective ↓")
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        legend_labels,
        loc="outside upper center",
        ncol=3,
        fontsize=8.0,
    )
    save_figure(
        fig,
        "fig16_large_scale_learning_rate_sensitivity",
        summary,
    )


if __name__ == "__main__":
    main()
