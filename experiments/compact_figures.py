"""Build four-column manuscript figures from saved experiment results."""

from __future__ import annotations

from contextlib import contextmanager

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, NullFormatter
import numpy as np
import pandas as pd

from experiments.artifacts import ROOT
from experiments.config import FIXED_C, FIXED_D, FIXED_LAMBDA
from experiments.online_learning.plot import (
    INPUT_OBJECTIVE_METHODS,
    METHOD_ORDER,
    _legend_name,
    _online_style,
)
from experiments.plotting import clean_axes, save_figure, style_for


BLUE = "#0072B2"
ORANGE = "#D55E00"
BLACK = "#111111"
BPM_OVERVIEW_ZOOM_LIMITS = {
    "synthetic": (51.1, 53.6),
    "digits": (17.15, 18.35),
}


@contextmanager
def compact_style():
    with mpl.rc_context(
        {
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 9,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "legend.fontsize": 7.4,
            "lines.linewidth": 1.35,
            "lines.markersize": 3.8,
        }
    ):
        yield


def panel_label(ax: plt.Axes, index: int) -> None:
    ax.text(
        -0.18,
        1.03,
        f"({chr(97 + index)})",
        transform=ax.transAxes,
        fontweight="bold",
    )


def main() -> None:
    plot_bpm_family_overview()
    plot_theory()
    plot_subsampling_mean_distortion()
    plot_efficiency()
    plot_online_and_ablation()
    plot_sensitivity()
    plot_mse_decomposition_appendix()


def plot_bpm_family_overview() -> None:
    trajectory_raw = pd.read_csv(
        ROOT / "online_learning/results/trajectory_raw.csv"
    )
    taus = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    bpm = trajectory_raw[
        trajectory_raw["method"].str.startswith("BPM-NG")
        & trajectory_raw["tau"].isin(taus)
    ].copy()
    summary = (
        bpm.groupby(["dataset", "method", "tau", "iteration"])
        .agg(
            median=("ng_objective", "median"),
            q25=("ng_objective", lambda x: x.quantile(0.25)),
            q75=("ng_objective", lambda x: x.quantile(0.75)),
            seed_count=("seed", "nunique"),
        )
        .reset_index()
    )
    summary["zoom_ymin"] = summary["dataset"].map(
        lambda dataset: BPM_OVERVIEW_ZOOM_LIMITS[dataset][0]
    )
    summary["zoom_ymax"] = summary["dataset"].map(
        lambda dataset: BPM_OVERVIEW_ZOOM_LIMITS[dataset][1]
    )

    cmap = mpl.colormaps["viridis"]
    colors = dict(zip(taus, cmap(np.linspace(0.05, 0.88, len(taus)))))
    styles = {
        0.0: {"marker": "s", "linestyle": ":"},
        0.25: {"marker": "o", "linestyle": "--"},
        0.5: {"marker": "^", "linestyle": "-."},
        0.75: {"marker": "D", "linestyle": (0, (5, 2))},
        1.0: {"marker": "X", "linestyle": "-"},
    }
    labels = {
        0.0: r"$\tau=0$ (IPW-ODKM)",
        0.25: r"$\tau=0.25$",
        0.5: r"$\tau=0.5$",
        0.75: r"$\tau=0.75$",
        1.0: r"$\tau=1$ (Exact NG)",
    }

    with compact_style():
        fig, axes = plt.subplots(
            1, 4, figsize=(7.0, 3.15), sharex=True, layout="constrained"
        )
        fig.set_constrained_layout_pads(w_pad=0.02, h_pad=0.02, wspace=0.05)
        handles: dict[float, object] = {}
        panels = (
            ("synthetic", "Synthetic", False),
            ("synthetic", "Synthetic (zoom)", True),
            ("digits", "Digits", False),
            ("digits", "Digits (zoom)", True),
        )
        for index, (dataset, title, zoomed) in enumerate(panels):
            ax = axes[index]
            subset = summary[summary["dataset"] == dataset]
            for tau in taus:
                values = subset[subset["tau"] == tau].sort_values(
                    "iteration"
                )
                if zoomed:
                    values = values[values["iteration"] > 0]
                color = colors[tau]
                ax.fill_between(
                    values["iteration"],
                    values["q25"],
                    values["q75"],
                    color=color,
                    alpha=0.10,
                )
                line = ax.plot(
                    values["iteration"],
                    values["median"],
                    color=color,
                    marker=styles[tau]["marker"],
                    linestyle=styles[tau]["linestyle"],
                    label=labels[tau],
                )[0]
                handles.setdefault(tau, line)
            ax.set_title(title)
            ax.set_xlim(0, 12000)
            ax.set_xticks([0, 6000, 12000])
            if zoomed:
                ax.set_ylim(*BPM_OVERVIEW_ZOOM_LIMITS[dataset])
            clean_axes(ax, "y")
            panel_label(ax, index)
        fig.supxlabel("Processed inputs")
        fig.supylabel(r"Fixed-$\lambda$ NG objective ↓")
        fig.legend(
            [handles[tau] for tau in taus],
            [labels[tau] for tau in taus],
            title="BPM-NG",
            loc="outside upper center",
            ncol=3,
            fontsize=8.0,
            handlelength=2.2,
        )
        save_figure(fig, "fig18_bpm_family_overview", summary)


def plot_theory() -> None:
    mse = pd.read_csv(ROOT / "figures/data/fig02_conditional_mse.csv")
    displayed_taus = {0.0, 0.25, 0.5, 0.75, 1.0}
    mse = mse[mse["tau"].isin(displayed_taus)].copy()
    lambda_tradeoff_raw = pd.read_csv(
        ROOT / "ablation_sensitivity/results/lambda_tradeoff_raw.csv"
    )
    lambda_ipw = (
        lambda_tradeoff_raw[lambda_tradeoff_raw["tau"] == 0.0][
            ["state", "lambda", "theoretical_mse"]
        ]
        .rename(columns={"theoretical_mse": "ipw_mse"})
    )
    lambda_tradeoff_raw = lambda_tradeoff_raw.merge(
        lambda_ipw, on=["state", "lambda"], validate="many_to_one"
    )
    lambda_tradeoff_raw["relative_mse"] = (
        lambda_tradeoff_raw["theoretical_mse"]
        / lambda_tradeoff_raw["ipw_mse"]
    )
    lambda_tradeoff = (
        lambda_tradeoff_raw[
            lambda_tradeoff_raw["tau"].isin(displayed_taus)
        ]
        .groupby(["lambda", "tau", "expected_candidates"])["relative_mse"]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
            state_count="count",
        )
        .reset_index()
    )
    with compact_style():
        fig, axes = plt.subplots(
            1, 2, figsize=(7.0, 2.8), sharey=True, layout="constrained"
        )
        fig.set_constrained_layout_pads(w_pad=0.04, h_pad=0.02, wspace=0.08)

        x = mse["expected_candidates"]
        axes[0].fill_between(
            x,
            mse["empirical_q25"],
            mse["empirical_q75"],
            color=BLUE,
            alpha=0.18,
            label="Empirical IQR",
        )
        axes[0].plot(
            x, mse["empirical"], color=BLUE, marker="o", label="Empirical"
        )
        axes[0].plot(
            x,
            mse["theory"],
            color=BLACK,
            marker="x",
            linestyle="--",
            label="Closed form",
        )
        axes[0].annotate(
            r"$\tau=0$ (IPW-ODKM)",
            xy=(x.iloc[0], mse["theory"].iloc[0]),
            xytext=(14, 0.86),
            arrowprops={"arrowstyle": "-", "linewidth": 0.7},
        )
        axes[0].annotate(
            r"$\tau=1$ (Exact NG)",
            xy=(x.iloc[-1], mse["theory"].iloc[-1]),
            xytext=(42, 0.13),
            arrowprops={"arrowstyle": "-", "linewidth": 0.7},
        )
        axes[0].set_title(r"Empirical validation ($\lambda=8$)")
        axes[0].legend(handlelength=1.6, loc="upper right")

        lambda_styles = {
            2.0: {"color": "#0072B2", "marker": "o", "linestyle": "-"},
            8.0: {"color": "#D55E00", "marker": "s", "linestyle": "--"},
            32.0: {"color": "#009E73", "marker": "^", "linestyle": "-."},
        }
        for neighborhood_scale, group in lambda_tradeoff.groupby(
            "lambda", sort=True
        ):
            group = group.sort_values("expected_candidates")
            style = lambda_styles[float(neighborhood_scale)]
            axes[1].fill_between(
                group["expected_candidates"],
                group["q25"],
                group["q75"],
                color=style["color"],
                alpha=0.12,
            )
            axes[1].plot(
                group["expected_candidates"],
                group["median"],
                label=rf"$\lambda={neighborhood_scale:g}$",
                **style,
            )
        axes[1].set_title(r"Closed form across $\lambda$")
        axes[1].legend(handlelength=1.5)

        for index, ax in enumerate(axes):
            ax.set_xlim(0, 66)
            ax.set_ylim(-0.04, 1.08)
            clean_axes(ax, "major")
            panel_label(ax, index)
        fig.supxlabel(
            r"Expected candidate count per update, $\mathbb{E}[M]$"
        )
        axes[0].set_ylabel(
            "Conditional MSE / IPW-ODKM MSE ↓"
        )
        data = pd.concat(
            [
                mse.assign(panel="a"),
                lambda_tradeoff.assign(panel="b"),
            ],
            ignore_index=True,
        )
        save_figure(fig, "fig10_theory_compact", data)


def plot_subsampling_mean_distortion() -> None:
    distortion = pd.read_csv(
        ROOT / "efficiency/results/subsampled_target_distortion.csv"
    )
    displayed_taus = {0.0, 0.25, 0.5, 0.75, 1.0}
    distortion = distortion[distortion["tau"].isin(displayed_taus)].copy()

    cosine = np.cos(
        np.deg2rad(distortion["mean_direction_angle_degrees"])
    )
    scaled_magnitude_ratio = (
        distortion["mean_magnitude_ratio"]
        / distortion["inclusion_probability"]
    )
    distortion["scaled_relative_mean_error"] = np.sqrt(
        np.maximum(
            0.0,
            scaled_magnitude_ratio**2
            + 1.0
            - 2.0 * scaled_magnitude_ratio * cosine,
        )
    )
    summary = (
        distortion.groupby("tau")
        .agg(
            inclusion_probability=("inclusion_probability", "median"),
            expected_candidates=("expected_candidates", "median"),
            sub_error_median=("relative_mean_bias", "median"),
            sub_error_q25=(
                "relative_mean_bias",
                lambda x: x.quantile(0.25),
            ),
            sub_error_q75=(
                "relative_mean_bias",
                lambda x: x.quantile(0.75),
            ),
            scaled_error_median=(
                "scaled_relative_mean_error",
                "median",
            ),
            scaled_error_q25=(
                "scaled_relative_mean_error",
                lambda x: x.quantile(0.25),
            ),
            scaled_error_q75=(
                "scaled_relative_mean_error",
                lambda x: x.quantile(0.75),
            ),
            angle_median=("mean_direction_angle_degrees", "median"),
            angle_q25=(
                "mean_direction_angle_degrees",
                lambda x: x.quantile(0.25),
            ),
            angle_q75=(
                "mean_direction_angle_degrees",
                lambda x: x.quantile(0.75),
            ),
            effective_scale_median=("effective_scale_ratio", "median"),
            effective_scale_q25=(
                "effective_scale_ratio",
                lambda x: x.quantile(0.25),
            ),
            effective_scale_q75=(
                "effective_scale_ratio",
                lambda x: x.quantile(0.75),
            ),
            state_count=("state", "nunique"),
        )
        .reset_index()
        .sort_values("expected_candidates")
    )
    summary["C"] = FIXED_C
    summary["d"] = FIXED_D
    summary["lambda"] = FIXED_LAMBDA

    runs = pd.read_csv(ROOT / "online_learning/results/runs_raw.csv")
    tau_comparison = runs[
        runs["method"].str.startswith(
            (
                "BPM-NG",
                "Subsampled NG",
                "Scale-corrected Subsampled NG",
            )
        )
    ].copy()
    tau_comparison["family"] = np.select(
        (
            tau_comparison["method"].str.startswith("BPM-NG"),
            tau_comparison["method"].str.startswith(
                "Scale-corrected Subsampled NG"
            ),
        ),
        ("BPM-NG", "Scale-corrected Subsampled NG"),
        default="Subsampled NG",
    )
    tau_summary = (
        tau_comparison.groupby(["dataset", "family", "tau"])[
            "final_ng_objective"
        ]
        .agg(
            median="median",
            q25=lambda values: values.quantile(0.25),
            q75=lambda values: values.quantile(0.75),
            seed_count="count",
        )
        .reset_index()
    )

    bpm_style = style_for("BPM-NG")
    sub_style = style_for("Subsampled NG")
    scaled_style = style_for("Scale-corrected Subsampled NG")
    x = summary["expected_candidates"]

    with compact_style():
        fig, axes = plt.subplots(
            1,
            4,
            figsize=(7.0, 2.55),
            layout="constrained",
        )
        fig.set_constrained_layout_pads(
            w_pad=0.025, h_pad=0.025, wspace=0.045
        )
        mean_ax, angle_ax, synthetic_ax, digits_ax = axes

        for prefix, label, style in (
            ("sub_error", "Sub-NG", sub_style),
            ("scaled_error", "Scaled Sub-NG", scaled_style),
        ):
            mean_ax.fill_between(
                x,
                summary[f"{prefix}_q25"],
                summary[f"{prefix}_q75"],
                color=style["color"],
                alpha=0.13,
            )
            mean_ax.plot(
                x,
                summary[f"{prefix}_median"],
                label=label,
                **style,
            )
        mean_ax.plot(
            x,
            np.zeros(len(summary)),
            label="BPM-NG",
            clip_on=False,
            zorder=12,
            **bpm_style,
        )
        mean_ax.set_title("Conditional mean")
        mean_ax.set_xlabel(
            "Expected candidates per update,\n"
            r"$\mathbb{E}[M]$"
        )
        mean_ax.set_ylabel("Relative mean error ↓")
        mean_ax.set_ylim(-0.08, 3.05)
        mean_ax.set_yticks([0.0, 1.0, 2.0, 3.0])

        angle_ax.fill_between(
            x,
            summary["angle_q25"],
            summary["angle_q75"],
            color=sub_style["color"],
            alpha=0.13,
        )
        for label, style in (
            ("Scaled Sub-NG", scaled_style),
            ("Sub-NG", sub_style),
        ):
            angle_ax.plot(
                x,
                summary["angle_median"],
                label=label,
                **style,
            )
        angle_ax.plot(
            x,
            np.zeros(len(summary)),
            label="BPM-NG",
            clip_on=False,
            zorder=12,
            **bpm_style,
        )
        angle_ax.set_title("Direction")
        angle_ax.set_xlabel(
            "Expected candidates per update,\n"
            r"$\mathbb{E}[M]$"
        )
        angle_ax.set_ylabel(
            "Angle to NG (degrees) ↓"
        )
        angle_ax.set_ylim(-1.8, 58.5)
        angle_ax.set_yticks([0.0, 20.0, 40.0, 60.0])

        for ax in (mean_ax, angle_ax):
            ax.set_xlim(0.0, 66.0)
            ax.set_xticks([0.0, 32.0, 64.0])
            clean_axes(ax, "major")

        family_order = (
            "BPM-NG",
            "Scale-corrected Subsampled NG",
            "Subsampled NG",
        )
        family_labels = ("BPM-NG", "Scaled Sub-NG", "Sub-NG")
        family_handles: dict[str, object] = {}
        for ax, dataset in zip(
            (synthetic_ax, digits_ax),
            ("synthetic", "digits"),
        ):
            subset = tau_summary[tau_summary["dataset"] == dataset]
            for family in family_order:
                values = subset[subset["family"] == family].sort_values(
                    "tau"
                )
                style = style_for(family)
                ax.fill_between(
                    values["tau"],
                    values["q25"],
                    values["q75"],
                    color=style["color"],
                    alpha=0.12,
                )
                line = ax.plot(
                    values["tau"],
                    values["median"],
                    color=style["color"],
                    marker=style["marker"],
                    linestyle=style["linestyle"],
                )[0]
                family_handles.setdefault(family, line)
            ax.set_xticks([0.0, 0.5, 1.0])
            ax.set_xlabel(r"Candidate control, $\tau$")
            ax.set_title("Synthetic" if dataset == "synthetic" else "Digits")
            ax.set_ylabel("Final NG objective ↓")
            clean_axes(ax, "y")

        fig.legend(
            [family_handles[family] for family in family_order],
            family_labels,
            loc="outside upper center",
            ncol=3,
            fontsize=8.0,
            handlelength=1.7,
        )

        for index, ax in enumerate(axes):
            panel_label(ax, index)
        save_figure(
            fig,
            "fig19_subsampling_mean_distortion",
            pd.concat(
                [
                    summary.assign(record_type="conditional_mean"),
                    tau_summary.assign(record_type="final_objective"),
                ],
                ignore_index=True,
            ),
        )


def plot_efficiency() -> None:
    timing = pd.read_csv(
        ROOT / "efficiency/results/tau_scaling_timing_raw.csv"
    )
    taus = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    cmap = mpl.colormaps["viridis"]
    norm = mpl.colors.Normalize(0.0, 1.0)
    markers = dict(zip(taus, ("o", "s", "^", "D", "X")))

    exact_timing = timing[timing["method"] == "Exact NG"][
        ["factor", "level", "repetition", "total_ns"]
    ].rename(columns={"total_ns": "exact_total_ns"})
    paired_ratios = timing[timing["method"] == "BPM-NG"].merge(
        exact_timing,
        on=["factor", "level", "repetition"],
        validate="many_to_one",
    )
    paired_ratios["relative_time"] = (
        paired_ratios["total_ns"] / paired_ratios["exact_total_ns"]
    )
    ratio_summary = (
        paired_ratios.groupby(["factor", "level", "tau"])[
            "relative_time"
        ]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
            repetition_count="count",
        )
        .reset_index()
    )

    with compact_style():
        fig, axes = plt.subplots(
            1,
            2,
            figsize=(7.0, 2.75),
            sharey=True,
            layout="constrained",
        )
        fig.set_constrained_layout_pads(
            w_pad=0.03, h_pad=0.02, wspace=0.08
        )
        for index, factor in enumerate(("C", "d")):
            ax = axes[index]
            subset = ratio_summary[ratio_summary["factor"] == factor]
            for tau in taus:
                values = subset[subset["tau"] == tau].sort_values("level")
                color = cmap(norm(tau))
                ax.fill_between(
                    values["level"],
                    values["q25"],
                    values["q75"],
                    color=color,
                    alpha=0.10,
                )
                ax.plot(
                    values["level"],
                    values["median"],
                    color=color,
                    marker=markers[tau],
                )
            ax.axhline(
                1.0,
                color=BLACK,
                linestyle="--",
                linewidth=1.0,
                zorder=2,
            )
            ax.set_xscale("log")
            levels = subset["level"].drop_duplicates().sort_values()
            ax.set_xticks(levels, [f"{level:g}" for level in levels])
            ax.xaxis.set_minor_formatter(NullFormatter())
            ax.set_xlabel("$C$" if factor == "C" else "$d$")
            ax.set_title(
                "Prototype scaling"
                if factor == "C"
                else "Dimension scaling"
            )
            ax.set_ylim(0.0, 1.36)
            clean_axes(ax, "major")
            panel_label(ax, index)
        axes[0].set_ylabel(
            r"Relative time, $T_{\mathrm{BPM}}/T_{\mathrm{Exact}}$ ↓"
        )
        colorbar = fig.colorbar(
            mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
            ax=axes,
            location="top",
            orientation="horizontal",
            shrink=0.50,
            aspect=35,
            pad=0.02,
            ticks=taus,
        )
        colorbar.set_label(r"Candidate control, $\tau$")
        save_figure(
            fig,
            "fig11_efficiency_compact",
            ratio_summary.assign(
                panel=ratio_summary["factor"].map({"C": "a", "d": "b"})
            ),
        )

    timing_summary = (
        timing[timing["method"] == "BPM-NG"]
        .groupby(["factor", "level", "tau"])["total_ns"]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
        )
        .reset_index()
    )
    baseline_timing_summary = (
        timing[timing["method"].isin(("IPW-ODKM", "Exact NG"))]
        .groupby(["factor", "level", "method"])["total_ns"]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
        )
        .reset_index()
    )
    baseline_styles = {
        "IPW-ODKM": {"color": "#333333", "linestyle": "--"},
        "Exact NG": {"color": "#111111", "linestyle": ":"},
    }

    with compact_style():
        fig, axes = plt.subplots(
            1, 2, figsize=(7.0, 2.75), layout="constrained"
        )
        fig.set_constrained_layout_pads(w_pad=0.03, h_pad=0.02, wspace=0.08)

        for index, factor in enumerate(("C", "d")):
            ax = axes[index]
            subset = timing_summary[timing_summary["factor"] == factor]
            for tau in taus:
                values = subset[subset["tau"] == tau].sort_values("level")
                color = cmap(norm(tau))
                ax.fill_between(
                    values["level"],
                    values["q25"] / 1000,
                    values["q75"] / 1000,
                    color=color,
                    alpha=0.08,
                )
                ax.plot(
                    values["level"],
                    values["median"] / 1000,
                    color=color,
                    marker=markers[tau],
                    label="_nolegend_",
                )
            baseline_subset = baseline_timing_summary[
                baseline_timing_summary["factor"] == factor
            ]
            for method, style in baseline_styles.items():
                values = baseline_subset[
                    baseline_subset["method"] == method
                ].sort_values("level")
                ax.fill_between(
                    values["level"],
                    values["q25"] / 1000,
                    values["q75"] / 1000,
                    color=style["color"],
                    alpha=0.035,
                )
                ax.plot(
                    values["level"],
                    values["median"] / 1000,
                    **style,
                    linewidth=1.05,
                    zorder=7,
                    label=method if index == 1 else "_nolegend_",
                )
            ax.set(xscale="log", yscale="log")
            levels = subset["level"].drop_duplicates().sort_values()
            ax.set_xticks(levels, [f"{level:g}" for level in levels])
            ax.xaxis.set_minor_formatter(NullFormatter())
            ax.set_xlabel("$C$" if factor == "C" else "$d$")
            ax.set_title(
                "Prototype scaling"
                if factor == "C"
                else "Dimension scaling"
            )
            clean_axes(ax, "log")
        axes[0].set_ylabel("Time per update (µs) ↓")

        for index, ax in enumerate(axes):
            panel_label(ax, index)

        colorbar = fig.colorbar(
            mpl.cm.ScalarMappable(norm=norm, cmap=cmap),
            ax=axes,
            location="top",
            orientation="horizontal",
            shrink=0.50,
            aspect=35,
            pad=0.02,
            ticks=taus,
        )
        colorbar.set_label(r"Candidate control, $\tau$")
        axes[1].legend(
            title="Direct baselines",
            loc="upper left",
            handlelength=2.3,
        )
        save_figure(
            fig,
            "fig20_efficiency_absolute_appendix",
            pd.concat(
                [
                    timing_summary.assign(
                        panel=timing_summary["factor"].map(
                            {"C": "a", "d": "b"}
                        ),
                        metric="update_time_ns",
                    ),
                    baseline_timing_summary.assign(
                        panel=baseline_timing_summary["factor"].map(
                            {"C": "a", "d": "b"}
                        ),
                        metric="direct_baseline_update_time_ns",
                    ),
                ],
                ignore_index=True,
            ),
        )


def plot_online_and_ablation() -> None:
    trajectory_raw = pd.read_csv(
        ROOT / "online_learning/results/trajectory_raw.csv"
    )
    trajectory = (
        trajectory_raw.groupby(["dataset", "method", "iteration"])
        .agg(
            distance_evaluations=("distance_evaluations", "median"),
            ng_objective=("ng_objective", "median"),
            ng_q25=("ng_objective", lambda x: x.quantile(0.25)),
            ng_q75=("ng_objective", lambda x: x.quantile(0.75)),
            seed_count=("seed", "nunique"),
        )
        .reset_index()
    )
    with compact_style():
        fig, axes = plt.subplots(
            2, 2, figsize=(7.0, 4.35), layout="constrained"
        )
        fig.set_constrained_layout_pads(w_pad=0.04, h_pad=0.03, wspace=0.08)

        legend_labels = {
            "Exact NG": "NG",
            "ODKM": "ODKM",
            "IPW-ODKM": "IPW-ODKM",
            "Subsampled NG tau=0.5": "Sub-NG",
            "Scale-corrected Subsampled NG tau=0.5": "Scaled Sub-NG",
            "BPM-NG tau=0.5": "BPM-NG",
        }
        input_handles: dict[str, object] = {}
        for column, dataset in enumerate(("synthetic", "digits")):
            ax = axes[0, column]
            subset = trajectory[trajectory["dataset"] == dataset]
            for method in INPUT_OBJECTIVE_METHODS:
                group = subset[subset["method"] == method].sort_values(
                    "iteration"
                )
                style = _online_style(method)
                ax.fill_between(
                    group["iteration"],
                    group["ng_q25"],
                    group["ng_q75"],
                    color=style["color"],
                    alpha=0.07,
                )
                line = ax.plot(
                    group["iteration"],
                    group["ng_objective"],
                    **style,
                )[0]
                input_handles.setdefault(method, line)
            ax.set_xlabel("Processed inputs")
            ax.set_title(
                "Synthetic: inputs"
                if dataset == "synthetic"
                else "Digits: inputs"
            )
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
            clean_axes(ax, "y")
            panel_label(ax, column)
        axes[0, 0].set_ylabel("NG objective ↓")
        fig.legend(
            [input_handles[method] for method in INPUT_OBJECTIVE_METHODS],
            [
                legend_labels.get(method, _legend_name(method))
                for method in INPUT_OBJECTIVE_METHODS
            ],
            loc="outside upper center",
            ncol=3,
            fontsize=8.0,
            handlelength=1.5,
        )

        distance_handles: dict[str, object] = {}
        for column, dataset in enumerate(("synthetic", "digits")):
            ax = axes[1, column]
            subset = trajectory[trajectory["dataset"] == dataset]
            for method in METHOD_ORDER:
                group = subset[subset["method"] == method].sort_values(
                    "iteration"
                )
                style = _online_style(method)
                ax.fill_between(
                    group["distance_evaluations"],
                    group["ng_q25"],
                    group["ng_q75"],
                    color=style["color"],
                    alpha=0.07,
                )
                line = ax.plot(
                    group["distance_evaluations"],
                    group["ng_objective"],
                    **style,
                )[0]
                distance_handles.setdefault(method, line)
            ax.set_xlabel("Distance evaluations")
            ax.set_title(
                "Synthetic: evaluations"
                if dataset == "synthetic"
                else "Digits: evaluations"
            )
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
            clean_axes(ax, "y")
            panel_label(ax, 2 + column)
        axes[1, 0].set_ylabel("NG objective ↓")
        axes[1, 0].legend(
            [distance_handles[method] for method in METHOD_ORDER],
            [_legend_name(method) for method in METHOD_ORDER],
            ncol=2,
            fontsize=7.0,
            handlelength=1.5,
            loc="upper right",
        )

        data = pd.concat(
            [
                trajectory[
                    trajectory["method"].isin(INPUT_OBJECTIVE_METHODS)
                ].assign(
                    panel=lambda frame: frame["dataset"].map(
                        {"synthetic": "a", "digits": "b"}
                    )
                ),
                trajectory[
                    trajectory["method"].isin(METHOD_ORDER)
                ].assign(
                    panel=lambda frame: frame["dataset"].map(
                        {"synthetic": "c", "digits": "d"}
                    )
                ),
            ],
            ignore_index=True,
        )
        save_figure(fig, "fig12_online_compact", data)


def plot_sensitivity() -> None:
    summary = pd.read_csv(ROOT / "figures/data/fig09_sensitivity.csv")
    summary = summary[summary["factor"].isin(("C", "d"))].copy()
    with compact_style():
        fig, axes = plt.subplots(
            1, 2, figsize=(7.0, 2.7), layout="constrained"
        )
        fig.set_constrained_layout_pads(w_pad=0.04, h_pad=0.02, wspace=0.08)
        labels = {
            "C": ("$C$", "Prototypes"),
            "d": ("$d$", "Dimension"),
        }
        for index, (factor, ax) in enumerate(
            zip(("C", "d"), axes)
        ):
            values = summary[summary["factor"] == factor]
            ax.fill_between(
                values["level"],
                values["q25"],
                values["q75"],
                color=BLUE,
                alpha=0.18,
            )
            ax.plot(
                values["level"],
                values["median"],
                color=BLUE,
                marker="o",
            )
            ax.set_xscale("log")
            levels = values["level"].drop_duplicates().sort_values()
            ax.set_xticks(levels, [f"{level:g}" for level in levels])
            ax.xaxis.set_minor_formatter(NullFormatter())
            ax.set_xlabel(labels[factor][0])
            ax.set_title(labels[factor][1])
            clean_axes(ax, "y")
            panel_label(ax, index)
        axes[0].set_ylabel("MSE / exact-direction norm² ↓")
        save_figure(fig, "fig13_sensitivity_compact", summary)


def plot_mse_decomposition_appendix() -> None:
    mse = pd.read_csv(ROOT / "figures/data/fig02_conditional_mse.csv")
    with compact_style():
        fig, ax = plt.subplots(
            figsize=(3.5, 2.5), layout="constrained"
        )
        x = mse["expected_candidates"]
        ax.plot(
            x,
            mse["empirical"],
            color=BLUE,
            marker="o",
            label="Residual BPM-NG MSE",
        )
        ax.plot(
            x,
            mse["removed"],
            color=ORANGE,
            marker="s",
            linestyle="--",
            label="MSE removed",
        )
        ax.axhline(1, color=BLACK, linestyle=":", linewidth=0.9)
        ax.set_xlabel("Expected distance evaluations")
        ax.set_ylabel("MSE / IPW-ODKM MSE ↓")
        ax.set_ylim(-0.04, 1.08)
        ax.legend(handlelength=1.7)
        clean_axes(ax, "y")
        save_figure(
            fig,
            "fig17_mse_decomposition_appendix",
            mse.assign(panel="appendix"),
        )


if __name__ == "__main__":
    main()
