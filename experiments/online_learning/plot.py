"""Plot paired end-to-end learning results."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

from experiments.artifacts import ROOT
from experiments.plotting import clean_axes, save_figure, style_for


METHOD_ORDER = [
    "BPM-NG tau=0.25",
    "Scale-corrected Subsampled NG tau=0.25",
    "BPM-NG tau=0.5",
    "Scale-corrected Subsampled NG tau=0.5",
    "BPM-NG tau=0.75",
    "Scale-corrected Subsampled NG tau=0.75",
    "Exact NG",
]

INPUT_OBJECTIVE_METHODS = [
    "Exact NG",
    "ODKM",
    "IPW-ODKM",
    "Subsampled NG tau=0.5",
    "Scale-corrected Subsampled NG tau=0.5",
    "BPM-NG tau=0.5",
]


def main() -> None:
    plot_trajectories()
    plot_paired_final_differences()
    plot_ng_objective_vs_inputs()


def plot_trajectories() -> None:
    raw = pd.read_csv(ROOT / "online_learning/results/trajectory_raw.csv")
    summary = (
        raw.groupby(["dataset", "method", "iteration"])
        .agg(
            kernel_seconds=("kernel_seconds", "median"),
            distance_evaluations=("distance_evaluations", "median"),
            quantization_error=("quantization_error", "median"),
            quantization_q25=(
                "quantization_error",
                lambda x: x.quantile(0.25),
            ),
            quantization_q75=(
                "quantization_error",
                lambda x: x.quantile(0.75),
            ),
            ng_objective=("ng_objective", "median"),
            ng_q25=("ng_objective", lambda x: x.quantile(0.25)),
            ng_q75=("ng_objective", lambda x: x.quantile(0.75)),
        )
        .reset_index()
    )
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.1), layout="constrained")
    for column, dataset in enumerate(("synthetic", "digits")):
        subset = summary[summary["dataset"] == dataset]
        for method in METHOD_ORDER:
            group = subset[subset["method"] == method].sort_values("iteration")
            style = _online_style(method)
            axes[0, column].fill_between(
                group["kernel_seconds"],
                group["quantization_q25"],
                group["quantization_q75"],
                color=style["color"],
                alpha=0.08,
            )
            axes[0, column].plot(
                group["kernel_seconds"],
                group["quantization_error"],
                label=_legend_name(method),
                **style,
            )
            axes[1, column].fill_between(
                group["distance_evaluations"],
                group["ng_q25"],
                group["ng_q75"],
                color=style["color"],
                alpha=0.08,
            )
            axes[1, column].plot(
                group["distance_evaluations"],
                group["ng_objective"],
                **style,
            )
        axes[0, column].set_title(
            "Synthetic mixture" if dataset == "synthetic" else "Digits"
        )
        axes[0, column].set_xlabel("Measured learning-kernel time (s)")
        axes[0, column].set_ylabel("Quantization error ↓")
        axes[1, column].set_xlabel("Cumulative distance evaluations")
        axes[1, column].set_ylabel(r"Fixed-$\lambda$ NG objective ↓")
        for row in range(2):
            clean_axes(axes[row, column], "y")
    for row in range(2):
        axes[row, 0].xaxis.set_major_locator(
            MaxNLocator(nbins=5, prune="upper")
        )
        axes[row, 1].xaxis.set_major_locator(
            MaxNLocator(nbins=5, prune="lower")
        )
    for label, ax in zip(("(a)", "(b)", "(c)", "(d)"), axes.flat):
        ax.text(
            -0.12,
            1.02,
            label,
            transform=ax.transAxes,
            fontweight="bold",
        )
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="outside upper center",
        ncol=4,
        fontsize=7.5,
    )
    save_figure(fig, "fig06_online_trajectories", summary)


def plot_paired_final_differences() -> None:
    runs = pd.read_csv(ROOT / "online_learning/results/runs_raw.csv")
    columns = [
        "dataset",
        "seed",
        "tau",
        "final_quantization_error",
        "final_ng_objective",
        "mean_distance_evaluations",
    ]
    bpm = runs[runs["method"].str.startswith("BPM-NG")][columns]
    subsampled = runs[
        runs["method"].str.startswith("Subsampled NG")
    ][columns]
    paired = bpm.merge(
        subsampled,
        on=["dataset", "seed", "tau"],
        suffixes=("_bpm", "_sub"),
    )
    paired["quantization_error_increase"] = (
        paired["final_quantization_error_sub"]
        - paired["final_quantization_error_bpm"]
    )
    paired["ng_objective_increase"] = (
        paired["final_ng_objective_sub"]
        - paired["final_ng_objective_bpm"]
    )
    paired["ng_objective_increase_percent"] = 100 * (
        paired["final_ng_objective_sub"]
        / paired["final_ng_objective_bpm"]
        - 1.0
    )
    fig, axes = plt.subplots(
        1, 2, figsize=(7.0, 2.8), layout="constrained"
    )
    rng = np.random.default_rng(20260724)
    for ax, dataset, panel in zip(
        axes, ("synthetic", "digits"), ("(a)", "(b)")
    ):
        subset = paired[paired["dataset"] == dataset]
        taus = sorted(subset["tau"].unique())
        for position, tau in enumerate(taus):
            values = subset[subset["tau"] == tau][
                "ng_objective_increase_percent"
            ].to_numpy()
            x = position + rng.uniform(-0.08, 0.08, values.size)
            color = _online_style(
                f"Subsampled NG tau={tau:g}"
            )["color"]
            ax.scatter(x, values, s=15, color=color, alpha=0.65)
            ax.plot(
                [position - 0.16, position + 0.16],
                [np.median(values)] * 2,
                color="#111111",
                linewidth=1.5,
            )
        ax.axhline(0.0, color="#111111", linestyle="--", linewidth=1.0)
        ax.set_xticks(range(len(taus)), [f"{tau:g}" for tau in taus])
        ax.tick_params(axis="x", rotation=0)
        ax.set_title(
            "Synthetic mixture" if dataset == "synthetic" else "Digits"
        )
        ax.set_xlabel(r"Candidate control, $\tau$")
        ax.set_ylabel("Final NG objective increase (%) ↓")
        ax.text(
            -0.12,
            1.02,
            panel,
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "y")
    save_figure(fig, "fig07_online_paired_difference", paired)


def plot_ng_objective_vs_inputs() -> None:
    raw = pd.read_csv(ROOT / "online_learning/results/trajectory_raw.csv")
    selected = raw[raw["method"].isin(INPUT_OBJECTIVE_METHODS)].copy()
    missing_methods = set(INPUT_OBJECTIVE_METHODS) - set(selected["method"])
    if missing_methods:
        raise ValueError(f"Missing methods: {sorted(missing_methods)}")
    if set(selected["dataset"]) != {"synthetic", "digits"}:
        raise ValueError("Expected both synthetic and digits datasets.")
    seed_counts = selected.groupby(["dataset", "method"])["seed"].nunique()
    if not (seed_counts == 8).all():
        raise ValueError("Every dataset-method pair must contain eight seeds.")

    summary = (
        selected.groupby(["dataset", "method", "iteration"])["ng_objective"]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
            seed_count="count",
        )
        .reset_index()
    )
    legend_labels = {
        "Exact NG": "NG",
        "ODKM": "ODKM",
        "IPW-ODKM": "IPW-ODKM",
        "Subsampled NG tau=0.5": "Subsampled NG",
        "Scale-corrected Subsampled NG tau=0.5": "Scaled Sub-NG",
        "BPM-NG tau=0.5": "BPM-NG",
    }
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(7.0, 3.2),
        layout="constrained",
        sharex=True,
    )
    for ax, dataset, panel in zip(
        axes, ("synthetic", "digits"), ("(a)", "(b)")
    ):
        subset = summary[summary["dataset"] == dataset]
        for method in INPUT_OBJECTIVE_METHODS:
            values = subset[subset["method"] == method].sort_values(
                "iteration"
            )
            style = _online_style(method)
            ax.fill_between(
                values["iteration"],
                values["q25"],
                values["q75"],
                color=style["color"],
                alpha=0.10,
            )
            ax.plot(
                values["iteration"],
                values["median"],
                label=legend_labels[method],
                **style,
            )
        ax.set_title(
            "Synthetic mixture" if dataset == "synthetic" else "Digits"
        )
        ax.set_xlabel("Processed data points")
        ax.set_xlim(0, 12000)
        ax.set_xticks(
            [0, 4000, 8000, 12000],
            ["0", "4,000", "8,000", "12,000"],
        )
        ax.text(
            -0.12,
            1.02,
            panel,
            transform=ax.transAxes,
            fontweight="bold",
        )
        clean_axes(ax, "y")
    fig.supylabel(r"Fixed-$\lambda$ NG objective ↓")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="outside upper center",
        ncol=5,
        fontsize=8.0,
    )
    save_figure(fig, "fig14_ng_objective_vs_inputs", summary)


def _online_style(method: str) -> dict[str, object]:
    style = dict(style_for(method))
    if method.startswith("BPM-NG"):
        tau = float(method.split("=")[1])
        style.update(
            {
                0.0: {"marker": "s", "linestyle": ":"},
                0.25: {"marker": "o", "linestyle": ":"},
                0.5: {"marker": "^", "linestyle": "--"},
                0.75: {"marker": "D", "linestyle": "-"},
                1.0: {"marker": "X", "linestyle": "-"},
            }[tau]
        )
    elif method.startswith("Subsampled NG"):
        tau = float(method.split("=")[1])
        style.update(
            {
                0.0: {"marker": "P", "linestyle": ":"},
                0.25: {"marker": "s", "linestyle": ":"},
                0.5: {"marker": "v", "linestyle": "--"},
                0.75: {"marker": "P", "linestyle": "-."},
                1.0: {"marker": "X", "linestyle": "-"},
            }[tau]
        )
    elif method.startswith("Scale-corrected Subsampled NG"):
        tau = float(method.split("=")[1])
        style.update(
            {
                0.0: {"marker": "h", "linestyle": ":"},
                0.25: {"marker": "h", "linestyle": ":"},
                0.5: {"marker": "<", "linestyle": "--"},
                0.75: {"marker": ">", "linestyle": "-."},
                1.0: {"marker": "X", "linestyle": "-"},
            }[tau]
        )
    return style


def _short_name(method: str) -> str:
    tau = method.split("=")[1]
    prefix = "B" if method.startswith("BPM-NG") else "S"
    return f"{prefix}\n{tau}"


def _legend_name(method: str) -> str:
    return method.replace(
        "BPM-NG tau=", r"BPM-NG $\tau=$"
    ).replace(
        "Scale-corrected Subsampled NG tau=",
        r"Scaled Sub. $\tau=$",
    ).replace("Subsampled NG tau=", r"Sub. NG $\tau=$")


if __name__ == "__main__":
    main()
