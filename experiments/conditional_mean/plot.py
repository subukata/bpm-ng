"""Plot convergence of the IPW-ODKM conditional mean."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from experiments.artifacts import ROOT
from experiments.plotting import clean_axes, quantiles, save_figure


FIGURE_ID = "fig01_ipw_conditional_mean"


def main() -> None:
    raw = pd.read_csv(ROOT / "conditional_mean/results/raw.csv")
    summary = quantiles(raw, ["draws"], "relative_direction_bias")
    fig, ax = plt.subplots(figsize=(3.5, 2.5), layout="constrained")
    for _, state in raw.groupby("state"):
        ax.plot(
            state["draws"],
            state["relative_direction_bias"],
            color="#0072B2",
            linewidth=0.55,
            alpha=0.18,
        )
    ax.fill_between(
        summary["draws"],
        summary["q25"],
        summary["q75"],
        color="#0072B2",
        alpha=0.18,
        label="IQR across states",
    )
    ax.plot(
        summary["draws"],
        summary["median"],
        color="#0072B2",
        marker="o",
        label="Median",
    )
    ax.set(xscale="log", yscale="log")
    ax.set_xlabel("Independent IPW-ODKM draws")
    ax.set_ylabel("Relative direction bias ↓")
    clean_axes(ax, "log")
    ax.legend()
    save_figure(fig, FIGURE_ID, summary)


if __name__ == "__main__":
    main()
