"""Shared publication plotting style and output helpers."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd

from experiments.artifacts import ROOT


mpl.rcParams.update(
    {
        "font.family": "STIXGeneral",
        "mathtext.fontset": "stix",
        "text.usetex": False,
        "font.size": 9,
        "axes.labelsize": 9,
        "axes.titlesize": 9.5,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.0,
        "axes.linewidth": 0.8,
        "lines.linewidth": 1.45,
        "lines.markersize": 4.5,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.grid": False,
        "axes.axisbelow": True,
        "grid.linewidth": 0.45,
        "grid.alpha": 0.22,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)

FIGURE_ROOT = ROOT / "figures"
PDF_DIR = FIGURE_ROOT / "pdf"
PNG_DIR = FIGURE_ROOT / "png"
DATA_DIR = FIGURE_ROOT / "data"

METHOD_STYLE = {
    "OKM": {"color": "#6B6B6B", "marker": "v", "linestyle": ":"},
    "ODKM": {"color": "#E69F00", "marker": "s", "linestyle": "--"},
    "IPW-ODKM": {"color": "#D55E00", "marker": "D", "linestyle": "-."},
    "BPM-NG": {"color": "#0072B2", "marker": "o", "linestyle": "-"},
    "Exact NG": {"color": "#111111", "marker": "X", "linestyle": "-"},
    "Averaged IPW-ODKM": {
        "color": "#CC79A7",
        "marker": "^",
        "linestyle": "--",
    },
    "Subsampled NG": {
        "color": "#009E73",
        "marker": "P",
        "linestyle": ":",
    },
    "Scale-corrected Subsampled NG": {
        "color": "#CC79A7",
        "marker": "h",
        "linestyle": "--",
    },
}


def style_for(method: str) -> dict[str, object]:
    if method.startswith("BPM-NG"):
        return METHOD_STYLE["BPM-NG"]
    if method.startswith("Subsampled NG"):
        return METHOD_STYLE["Subsampled NG"]
    if method.startswith("Scale-corrected Subsampled NG"):
        return METHOD_STYLE["Scale-corrected Subsampled NG"]
    return METHOD_STYLE[method]


def clean_axes(ax: plt.Axes, grid: str = "none") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid == "x":
        ax.grid(axis="x", which="major")
    elif grid == "y":
        ax.grid(axis="y", which="major")
    elif grid == "major":
        ax.grid(which="major")
    elif grid == "log":
        ax.grid(which="major", alpha=0.25, linewidth=0.5)
        ax.grid(which="minor", alpha=0.08, linewidth=0.3)


def save_figure(
    fig: plt.Figure,
    figure_id: str,
    figure_data: pd.DataFrame,
) -> None:
    for directory in (PDF_DIR, PNG_DIR, DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    fig.savefig(PDF_DIR / f"{figure_id}.pdf")
    fig.savefig(PNG_DIR / f"{figure_id}.png", dpi=400)
    figure_data.to_csv(DATA_DIR / f"{figure_id}.csv", index=False)
    plt.close(fig)


def quantiles(
    frame: pd.DataFrame,
    groups: list[str],
    value: str,
) -> pd.DataFrame:
    return (
        frame.groupby(groups)[value]
        .agg(
            median="median",
            q25=lambda x: x.quantile(0.25),
            q75=lambda x: x.quantile(0.75),
        )
        .reset_index()
    )
