"""Plot ablation and one-factor sensitivity results."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments.artifacts import ROOT
from experiments.plotting import clean_axes, save_figure, style_for


ABLATION_ORDER = ["ODKM", "IPW-ODKM", "BPM-NG tau=0.5", "Exact NG"]


def main() -> None:
    plot_ablation()
    plot_sensitivity()


def plot_ablation() -> None:
    raw = pd.read_csv(
        ROOT / "ablation_sensitivity/results/ablation_raw.csv"
    )
    baseline = (
        raw[raw["method"] == "IPW-ODKM"][["state", "empirical_mse"]]
        .rename(columns={"empirical_mse": "ipw_mse"})
    )
    raw = raw.merge(baseline, on="state")
    raw["normalized_mse"] = raw["empirical_mse"] / raw["ipw_mse"]
    fig, axes = plt.subplots(
        1, 2, figsize=(7.0, 2.8), layout="constrained"
    )
    fig.set_constrained_layout_pads(wspace=0.08)
    rng = np.random.default_rng(20260724)
    for position, method in enumerate(ABLATION_ORDER):
        subset = raw[raw["method"] == method]
        color = style_for(method)["color"]
        for ax, metric in zip(axes, ("relative_bias", "normalized_mse")):
            values = subset[metric].to_numpy()
            x = position + rng.uniform(-0.09, 0.09, values.size)
            ax.scatter(x, values, s=16, color=color, alpha=0.68)
            ax.plot(
                [position - 0.17, position + 0.17],
                [np.median(values)] * 2,
                color="#111111",
                linewidth=1.5,
            )
    axes[0].set_ylabel("Relative conditional bias ↓")
    axes[1].set_ylabel("MSE / IPW-ODKM MSE ↓")
    for label, ax in zip(("(a)", "(b)"), axes):
        ax.set_xticks(
            range(len(ABLATION_ORDER)),
            ["ODKM", "IPW", r"BPM $\tau=.5$", "NG"],
        )
        ax.text(
            -0.12,
            1.02,
            label,
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "y")
    save_figure(fig, "fig08_ablation", raw)


def plot_sensitivity() -> None:
    raw = pd.read_csv(
        ROOT / "ablation_sensitivity/results/sensitivity_raw.csv"
    )
    summary = (
        raw.groupby(["factor", "level"])["normalized_mse"]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
        )
        .reset_index()
    )
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.0), layout="constrained")
    axis_labels = {
        "C": "Number of prototypes, $C$",
        "d": "Dimension, $d$",
        "lambda": r"Neighborhood scale, $\lambda$",
        "tau": r"Candidate control, $\tau$",
    }
    for panel, factor, ax in zip(
        ("(a)", "(b)", "(c)", "(d)"),
        ("C", "d", "lambda", "tau"),
        axes.flat,
    ):
        values = summary[summary["factor"] == factor]
        ax.fill_between(
            values["level"],
            values["q25"],
            values["q75"],
            color="#0072B2",
            alpha=0.18,
            label="IQR across states",
        )
        ax.plot(
            values["level"],
            values["median"],
            color="#0072B2",
            marker="o",
            label="Median",
        )
        if factor in {"C", "d", "lambda"}:
            ax.set_xscale("log")
        ax.set_xlabel(axis_labels[factor])
        ax.set_ylabel("MSE / exact-direction norm² ↓")
        ax.text(
            -0.12,
            1.02,
            panel,
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "y")
    axes[0, 0].legend()
    save_figure(fig, "fig09_sensitivity", summary)


if __name__ == "__main__":
    main()
