"""Plot BPM-NG conditional MSE and Rao-Blackwell decomposition."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from experiments.artifacts import ROOT
from experiments.plotting import clean_axes, save_figure


FIGURE_ID = "fig02_conditional_mse"


def main() -> None:
    raw = pd.read_csv(ROOT / "conditional_mse/results/raw.csv")
    state = (
        raw.groupby(["state", "tau", "expected_candidates"])
        .agg(
            empirical_mse=("mse", "mean"),
            theoretical_mse=("theoretical_mse", "first"),
            ipw_mse=("theoretical_ipw_mse", "first"),
            removed_mse=("removed_mse", "mean"),
        )
        .reset_index()
    )
    for column in ("empirical_mse", "theoretical_mse", "removed_mse"):
        state[f"normalized_{column}"] = state[column] / state["ipw_mse"]
    summary = (
        state.groupby(["tau", "expected_candidates"])
        .agg(
            empirical=("normalized_empirical_mse", "median"),
            empirical_q25=(
                "normalized_empirical_mse",
                lambda x: x.quantile(0.25),
            ),
            empirical_q75=(
                "normalized_empirical_mse",
                lambda x: x.quantile(0.75),
            ),
            theory=("normalized_theoretical_mse", "median"),
            removed=("normalized_removed_mse", "median"),
        )
        .reset_index()
    )
    fig, axes = plt.subplots(
        1, 2, figsize=(7.0, 2.7), layout="constrained", sharex=True
    )
    x = summary["expected_candidates"]
    axes[0].fill_between(
        x,
        summary["empirical_q25"],
        summary["empirical_q75"],
        color="#0072B2",
        alpha=0.18,
        label="Empirical IQR",
    )
    axes[0].plot(
        x,
        summary["empirical"],
        color="#0072B2",
        marker="o",
        label="Empirical",
    )
    axes[0].plot(
        x,
        summary["theory"],
        color="#111111",
        linestyle="--",
        marker="x",
        label="Closed form",
    )
    axes[0].set_ylabel("MSE / IPW-ODKM MSE ↓")
    axes[0].legend()

    axes[1].plot(
        x,
        summary["empirical"],
        color="#0072B2",
        marker="o",
        label="Residual BPM-NG MSE",
    )
    axes[1].plot(
        x,
        summary["removed"],
        color="#D55E00",
        marker="s",
        linestyle="--",
        label="MSE removed by averaging",
    )
    axes[1].axhline(1.0, color="#111111", linestyle=":", linewidth=1.0)
    axes[1].legend()
    for label, ax in zip(("(a)", "(b)"), axes):
        ax.text(
            -0.12,
            1.02,
            label,
            transform=ax.transAxes,
            fontweight="bold",
        )
        ax.set_xlabel(
            r"Expected candidate count per update, $\mathbb{E}[M]$"
        )
        ax.set_ylim(-0.04, 1.08)
        clean_axes(ax, "y")
    save_figure(fig, FIGURE_ID, summary)


if __name__ == "__main__":
    main()
