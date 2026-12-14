"""Shared style, checks and output of the revised figures.

The style follows the submitted figures (experiments/plotting.py, which stays frozen): STIX text and mathtext,
one fixed colour, marker and line style per method.  The revision adds rank truncation and partial distance
elimination, and draws every figure at its final width (cas-dc: column 238.25 pt = 3.2967 in, text 494.51 pt
= 6.8425 in), so that it is placed with scale 1 and its smallest text is 8 pt in print.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.text import Text

PAPER = Path(__file__).resolve().parents[3]  # repository root
MANUSCRIPT_DIR = PAPER / "manuscript"  # the tables and figures of the manuscript are written here
FIGURE_DIR = Path(__file__).resolve().parent
PNG_DIR = FIGURE_DIR / "png"
DATA_DIR = FIGURE_DIR / "data"
REV1 = PAPER / "experiments" / "rev1"

COLUMN_WIDTH_IN = 238.25444 / 72.27
TEXT_WIDTH_IN = 494.50888 / 72.27
MIN_PT = 8.0

mpl.rcParams.update({
    "font.family": "STIXGeneral",
    "mathtext.fontset": "stix",
    "text.usetex": False,
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.35,
    "lines.markersize": 4.5,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.grid": False,
    "axes.axisbelow": True,
    "grid.linewidth": 0.45,
    "grid.alpha": 0.22,
    "grid.linestyle": "-",
    "legend.frameon": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 400,
})

BLUE = "#0072B2"
BLACK = "#111111"
TRUNCATION = "#8C510A"
PDE = "#5E3C99"

# Styles of the submitted figures (experiments/plotting.py, METHOD_STYLE; Sub-NG and Scaled Sub-NG were named
# "Subsampled NG" and "Scale-corrected Subsampled NG" there) and the additions of the revision.
METHOD_STYLE = {
    "OKM": {"color": "#6B6B6B", "marker": "v", "linestyle": ":"},
    "ODKM": {"color": "#E69F00", "marker": "s", "linestyle": "--"},
    "IPW-ODKM": {"color": "#D55E00", "marker": "D", "linestyle": "-."},
    "BPM-NG": {"color": BLUE, "marker": "o", "linestyle": "-"},
    "Exact NG": {"color": BLACK, "marker": "X", "linestyle": "-"},
    "Sub-NG": {"color": "#009E73", "marker": "P", "linestyle": ":"},
    "Scaled Sub-NG": {"color": "#CC79A7", "marker": "h", "linestyle": "--"},
    "Truncated NG": {"color": TRUNCATION, "marker": "<", "linestyle": "--"},
    "PDE truncated NG": {"color": PDE, "marker": "*", "linestyle": ":"},
}
METHOD_COLOR = {name: s["color"] for name, s in METHOD_STYLE.items()}
# BPM-NG at several tau: the markers of the submitted online figures (tau 0, 0.25, 0.5, 0.75, 1), with tau=0.1 added.
BPM_MARKER = {0.0: "s", 0.1: "p", 0.25: "o", 0.5: "^", 0.75: "D", 1.0: "X"}
BPM_SHADE = {0.1: BLUE, 0.25: "#3D8FC6", 0.5: "#7FB6DC"}
TRUNCATION_MARKER = {15: ">", 25: "d", 49: "<", 73: "8"}


def clean_axes(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def panel_label(ax: plt.Axes, text: str, x: float = -0.13, y: float = 1.02) -> None:
    ax.text(x, y, text, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left")


def drawn_texts(fig: plt.Figure) -> list[Text]:
    """Text artists that are actually drawn (tick labels outside the view limits are not)."""
    drawn, original = [], Text.draw

    def record(self, renderer):
        drawn.append(self)
        return original(self, renderer)

    Text.draw = record
    try:
        fig.canvas.draw()
    finally:
        Text.draw = original
    return [t for t in drawn if t.get_visible() and t.get_text().strip()]


def assert_min_fontsize(fig: plt.Figure, min_pt: float = MIN_PT) -> None:
    small = {(t.get_text(), t.get_fontsize()) for t in drawn_texts(fig) if t.get_fontsize() < min_pt}
    if small:
        raise AssertionError(f"text below {min_pt} pt: {sorted(small)[:5]}")


def assert_text_inside(fig: plt.Figure, pad_px: float = 1.0) -> None:
    texts = drawn_texts(fig)
    renderer, frame = fig.canvas.get_renderer(), fig.bbox.padded(pad_px)
    cut = []
    for t in texts:
        box = t.get_window_extent(renderer)
        if not (frame.contains(box.x0, box.y0) and frame.contains(box.x1, box.y1)):
            cut.append(t.get_text())
    if cut:
        raise AssertionError(f"text cut by the figure edge: {cut[:5]}")


def save(fig: plt.Figure, name: str, data: pd.DataFrame) -> dict[str, Path]:
    """Checks the text, then writes the PDF into the manuscript folder, the PNG (400 dpi) and the plotted data."""
    assert_min_fontsize(fig)
    assert_text_inside(fig)
    for directory in (MANUSCRIPT_DIR, PNG_DIR, DATA_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    paths = {"pdf": MANUSCRIPT_DIR / f"{name}.pdf", "png": PNG_DIR / f"{name}.png", "csv": DATA_DIR / f"{name}.csv"}
    fig.savefig(paths["pdf"], metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(paths["png"], dpi=400)
    data.to_csv(paths["csv"], index=False, lineterminator="\n")
    width, height = fig.get_size_inches()
    plt.close(fig)
    print(f"{name}: {width:.4f} x {height:.4f} in -> {paths['pdf']}")
    return paths
