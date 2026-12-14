"""Plot error-cost, direct update timing, and candidate-generation results."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments.artifacts import ROOT
from experiments.plotting import (
    clean_axes,
    save_figure,
    style_for,
)


def main() -> None:
    plot_tradeoff()
    plot_method_scaling()
    plot_candidate_generation()


def plot_tradeoff() -> None:
    raw = pd.read_csv(ROOT / "efficiency/results/tradeoff_raw.csv")
    distortion = pd.read_csv(
        ROOT / "efficiency/results/subsampled_target_distortion.csv"
    )
    state = (
        raw.groupby(["state", "method", "configuration"], dropna=False)
        .agg(
            mse=("mse", "mean"),
            candidates=("candidate_count", "mean"),
            effective_updates=("effective_updates", "mean"),
            squared_bias=("theoretical_squared_bias", "first"),
            tau=("tau", "first"),
        )
        .reset_index()
    )
    baseline = (
        state[
            (state["method"] == "BPM-NG")
            & (state["configuration"] == "tau=0")
        ][["state", "mse"]]
        .rename(columns={"mse": "ipw_mse"})
    )
    state = state.merge(baseline, on="state")
    state["normalized_mse"] = state["mse"] / state["ipw_mse"]
    state["normalized_squared_bias"] = (
        state["squared_bias"] / state["ipw_mse"]
    )
    state["normalized_variance"] = (
        state["normalized_mse"] - state["normalized_squared_bias"]
    )
    state["order"] = state.apply(_configuration_order, axis=1)
    summary = (
        state.groupby(
            ["method", "configuration", "order"], dropna=False
        )
        .agg(
            candidates=("candidates", "median"),
            normalized_mse=("normalized_mse", "median"),
            q25=("normalized_mse", lambda x: x.quantile(0.25)),
            q75=("normalized_mse", lambda x: x.quantile(0.75)),
            normalized_squared_bias=("normalized_squared_bias", "median"),
            normalized_variance=("normalized_variance", "median"),
            effective_updates=("effective_updates", "median"),
        )
        .reset_index()
        .sort_values(["method", "order"])
    )
    unbiased_state = state[state["method"] != "Subsampled NG"]
    unbiased_summary = summary[
        summary["method"] != "Subsampled NG"
    ]
    fig, axes = plt.subplots(
        1, 2, figsize=(7.0, 2.7), layout="constrained"
    )
    for method, group in unbiased_state.groupby("method"):
        axes[0].scatter(
            group["candidates"],
            group["normalized_mse"],
            s=8,
            color=style_for(method)["color"],
            alpha=0.08,
        )
    for method, group in unbiased_summary.groupby(
        "method", sort=False
    ):
        group = group.sort_values("order")
        style = (
            {
                "color": "#111111",
                "marker": "*",
                "linestyle": "None",
                "markersize": 8.0,
                "markeredgewidth": 0.5,
                "zorder": 12,
            }
            if method == "Exact NG"
            else style_for(method)
        )
        axes[0].plot(
            group["candidates"],
            group["normalized_mse"],
            label=method,
            **style,
        )
    axes[0].set_xlabel("Mean distance evaluations")
    axes[0].set_ylabel("MSE / IPW-ODKM MSE ↓")
    axes[0].set_yscale("symlog", linthresh=0.01)
    axes[0].set_title("Unbiased estimators")
    clean_axes(axes[0], "major")
    axes[0].legend(fontsize=7.2)

    distortion_summary = (
        distortion.groupby("tau")
        .agg(
            candidates=("expected_candidates", "median"),
            relative_bias=("relative_mean_bias", "median"),
            bias_q25=(
                "relative_mean_bias",
                lambda x: x.quantile(0.25),
            ),
            bias_q75=(
                "relative_mean_bias",
                lambda x: x.quantile(0.75),
            ),
            direction_error=(
                "scale_adjusted_direction_error",
                "median",
            ),
            direction_q25=(
                "scale_adjusted_direction_error",
                lambda x: x.quantile(0.25),
            ),
            direction_q75=(
                "scale_adjusted_direction_error",
                lambda x: x.quantile(0.75),
            ),
        )
        .reset_index()
    )
    for metric, q25, q75, label, style in (
        (
            "relative_bias",
            "bias_q25",
            "bias_q75",
            "Relative mean bias",
            {"color": "#D55E00", "marker": "o"},
        ),
        (
            "direction_error",
            "direction_q25",
            "direction_q75",
            "Error after rescaling",
            {
                "color": "#0072B2",
                "marker": "s",
                "linestyle": "--",
            },
        ),
    ):
        axes[1].fill_between(
            distortion_summary["candidates"],
            distortion_summary[q25],
            distortion_summary[q75],
            color=style["color"],
            alpha=0.14,
        )
        axes[1].plot(
            distortion_summary["candidates"],
            distortion_summary[metric],
            label=label,
            **style,
        )
    axes[1].set_xlabel("Mean distance evaluations")
    axes[1].set_ylabel("Relative direction error ↓")
    axes[1].set_ylim(-0.03, 1.0)
    axes[1].set_title("Subsampled NG distortion")
    clean_axes(axes[1], "y")
    axes[1].legend(fontsize=7.2)
    for panel, ax in zip(("(a)", "(b)"), axes):
        ax.text(
            -0.12,
            1.02,
            panel,
            transform=ax.transAxes,
            fontweight="bold",
        )
    save_figure(
        fig,
        "fig03_error_cost_tradeoff",
        pd.concat(
            [
                unbiased_summary.assign(panel="a"),
                distortion.assign(panel="b"),
            ],
            ignore_index=True,
        ),
    )


def plot_method_scaling() -> None:
    raw = pd.read_csv(ROOT / "efficiency/results/timing_raw.csv")
    summary = (
        raw.groupby(["factor", "level", "method"])
        .agg(
            median=("total_ns", "median"),
            q25=("total_ns", lambda x: x.quantile(0.25)),
            q75=("total_ns", lambda x: x.quantile(0.75)),
            candidates=("candidate_count", "median"),
        )
        .reset_index()
    )
    for method in ("IPW-ODKM", "Exact NG"):
        reference = summary[
            (summary["factor"] == "tau")
            & (summary["level"] == 0.5)
            & (summary["method"] == method)
        ].iloc[0]
        mask = (summary["factor"] == "tau") & (
            summary["method"] == method
        )
        summary.loc[
            mask, ["median", "q25", "q75", "candidates"]
        ] = reference[["median", "q25", "q75", "candidates"]].to_numpy()
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 4.8), layout="constrained")
    for label, factor, ax in zip(
        ("(a)", "(b)", "(c)", "(d)"),
        ("C", "d", "lambda", "tau"),
        axes.flat,
    ):
        subset = summary[summary["factor"] == factor]
        for method in ("IPW-ODKM", "BPM-NG", "Exact NG"):
            values = subset[subset["method"] == method].sort_values("level")
            style = style_for(method)
            ax.fill_between(
                values["level"],
                values["q25"] / 1000,
                values["q75"] / 1000,
                color=style["color"],
                alpha=0.12,
            )
            ax.plot(
                values["level"],
                values["median"] / 1000,
                label=method,
                **style,
            )
        if factor in {"C", "d", "lambda"}:
            ax.set_xscale("log")
        ax.set_xlabel(
            {
                "C": "Number of prototypes, $C$",
                "d": "Dimension, $d$",
                "lambda": r"Neighborhood scale, $\lambda$",
                "tau": r"Candidate control, $\tau$",
            }[factor]
        )
        ax.set_ylabel("Time per update (µs) ↓")
        ax.set_yscale("log")
        ax.text(
            -0.12,
            1.02,
            label,
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "log")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="outside upper center",
        ncol=3,
    )
    save_figure(fig, "fig04_phase_scaling", summary)


def plot_candidate_generation() -> None:
    raw = pd.read_csv(
        ROOT / "efficiency/results/candidate_generation_raw.csv"
    )
    raw = raw[raw["probability"].isin([0.0001, 0.01])]
    summary = (
        raw.groupby(["probability", "size", "candidate_mode"])[
            "candidate_ns"
        ]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
        )
        .reset_index()
    )
    fig, axes = plt.subplots(
        1, 2, figsize=(7.0, 2.7), layout="constrained", sharey=True
    )
    styles = {
        "bernoulli": {
            "label": "Bernoulli scan",
            "color": "#D55E00",
            "marker": "s",
            "linestyle": "--",
        },
        "geometric": {
            "label": "Geometric skips",
            "color": "#0072B2",
            "marker": "o",
            "linestyle": "-",
        },
    }
    for label, probability, ax in zip(
        ("(a)", "(b)"), (0.0001, 0.01), axes
    ):
        subset = summary[summary["probability"] == probability]
        for mode, group in subset.groupby("candidate_mode"):
            style = styles[mode]
            ax.fill_between(
                group["size"],
                group["q25"] / 1000,
                group["q75"] / 1000,
                color=style["color"],
                alpha=0.14,
            )
            ax.plot(
                group["size"],
                group["median"] / 1000,
                **style,
            )
        ax.set(xscale="log", yscale="log")
        ax.set_xlabel("Number of prototypes, $C$")
        ax.set_title(f"Inclusion probability = {probability:g}")
        ax.text(
            -0.12,
            1.02,
            label,
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "log")
    axes[0].set_ylabel("Candidate-generation time (µs) ↓")
    axes[0].legend()
    save_figure(fig, "fig05_candidate_generation", summary)


def _configuration_order(row: pd.Series) -> float:
    if row["method"] in {"BPM-NG", "Subsampled NG"}:
        return float(str(row["configuration"]).split("=")[1])
    if row["method"] == "Averaged IPW-ODKM":
        return float(str(row["configuration"]).split("=")[1])
    return np.inf


if __name__ == "__main__":
    main()
