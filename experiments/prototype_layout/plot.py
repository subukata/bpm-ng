"""Plot the pre-specified prototype layout from saved results."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial import Voronoi, voronoi_plot_2d

from experiments.artifacts import ROOT
from experiments.plotting import clean_axes, save_figure, style_for


FIGURE_ID = "fig22_prototype_layout"
DISPLAYED_SEED = 0
DISPLAYED_TAU = 0.10
METHOD_ORDER = ("Initial", "IPW-ODKM", "BPM-NG", "Exact NG")
MATCHED_BUDGETS = (0.0, 0.10, 0.25, 0.50, 0.75, 1.0)


def _method_at_budget(tau: float) -> str:
    if np.isclose(tau, 0.0):
        return "IPW-ODKM"
    if np.isclose(tau, 1.0):
        return "Exact NG"
    return "BPM-NG"


def _at_budget(values: pd.DataFrame, tau: float) -> pd.DataFrame:
    return values[np.isclose(values["tau"].to_numpy(dtype=float), tau)]


def _uniform_grid() -> np.ndarray:
    coordinates = np.arange(100, dtype=float) / 99.0
    x, y = np.meshgrid(coordinates, coordinates, indexing="ij")
    return np.column_stack((x.ravel(), y.ravel()))


def _matched_distances(raw: pd.DataFrame) -> pd.DataFrame:
    """Match each learned set to exact NG within the same paired seed."""
    rows: list[dict[str, float | int | str]] = []
    for seed in sorted(raw["seed"].unique()):
        exact = (
            raw[(raw["seed"] == seed) & (raw["method"] == "Exact NG")]
            .sort_values("prototype")[["x", "y"]]
            .to_numpy()
        )
        for tau in MATCHED_BUDGETS:
            method = _method_at_budget(tau)
            values = raw[
                (raw["seed"] == seed) & (raw["method"] == method)
            ]
            values = _at_budget(values, tau).sort_values("prototype")
            prototypes = values[["x", "y"]].to_numpy()
            squared_cost = np.sum(
                (prototypes[:, None, :] - exact[None, :, :]) ** 2,
                axis=2,
            )
            row_indices, column_indices = linear_sum_assignment(squared_cost)
            rows.append(
                {
                    "seed": int(seed),
                    "method": method,
                    "tau": float(values["tau"].iloc[0]),
                    "candidate_probability": float(
                        values["candidate_probability"].iloc[0]
                    ),
                    "matched_distance": float(
                        np.sqrt(
                            squared_cost[row_indices, column_indices].mean()
                        )
                    ),
                }
            )
    return pd.DataFrame.from_records(rows)


def main() -> None:
    raw = pd.read_csv(
        ROOT / "prototype_layout/results/prototypes_raw.csv"
    )
    summary = pd.read_csv(
        ROOT / "prototype_layout/results/summary_raw.csv"
    )
    expected_methods = set(METHOD_ORDER)
    if set(raw["method"]) != expected_methods:
        raise ValueError("Prototype-layout methods are incomplete.")
    if set(raw["seed"]) != set(range(8)):
        raise ValueError("Prototype-layout results must contain eight seeds.")
    initial_counts = raw[raw["method"] == "Initial"].groupby("seed")[
        "prototype"
    ].nunique()
    if not (initial_counts == 64).all():
        raise ValueError("Every initial layout must contain 64 prototypes.")
    for seed in range(8):
        for tau in MATCHED_BUDGETS:
            method = _method_at_budget(tau)
            values = raw[
                (raw["seed"] == seed) & (raw["method"] == method)
            ]
            values = _at_budget(values, tau)
            if values["prototype"].nunique() != 64:
                raise ValueError(
                    "Every seed-budget layout must contain 64 prototypes."
                )
    if not np.isfinite(raw[["x", "y"]].to_numpy()).all():
        raise ValueError("Prototype coordinates must be finite.")
    if not raw[["x", "y"]].to_numpy().min() >= 0.0:
        raise ValueError("Prototype coordinates fell below the unit square.")
    if not raw[["x", "y"]].to_numpy().max() <= 1.0:
        raise ValueError("Prototype coordinates exceeded the unit square.")

    displayed = raw[raw["seed"] == DISPLAYED_SEED].copy()
    matched = _matched_distances(raw)
    data = _uniform_grid()
    fig = plt.figure(
        figsize=(5.2, 3.35),
        layout="constrained",
    )
    top_figure, bottom_figure = fig.subfigures(
        2,
        1,
        height_ratios=(1.75, 1.0),
    )
    axes = top_figure.subplots(1, 4, sharex=True, sharey=True)
    title_by_method = {
        "Initial": "(a) Initial\n \n ",
        "IPW-ODKM": "(b) IPW-ODKM\n"
        + r"BPM endpoint: $\tau=0$"
        + "\n"
        + "11.8% candidates",
        "BPM-NG": "(c) BPM-NG\n"
        + r"$\tau=0.10$"
        + "\n"
        + "20.6% candidates",
        "Exact NG": "(d) Exact NG\n"
        + r"BPM endpoint: $\tau=1$"
        + "\n"
        + "100% candidates",
    }

    for ax, method in zip(axes, METHOD_ORDER):
        values = displayed[displayed["method"] == method]
        if method == "BPM-NG":
            values = _at_budget(values, DISPLAYED_TAU)
        values = values.sort_values("prototype")
        prototypes = values[["x", "y"]].to_numpy()
        voronoi_plot_2d(
            Voronoi(prototypes),
            ax=ax,
            show_points=False,
            show_vertices=False,
            line_colors="#AEB5BD",
            line_width=0.35,
            line_alpha=0.55,
        )
        ax.scatter(
            data[:, 0],
            data[:, 1],
            s=0.10,
            color="#CBD0D6",
            alpha=0.48,
            linewidths=0,
            rasterized=True,
            zorder=1,
        )
        ax.scatter(
            prototypes[:, 0],
            prototypes[:, 1],
            s=18,
            facecolors="none",
            edgecolors="#0072B2",
            linewidths=0.8,
            zorder=5,
        )
        ax.set_title(
            title_by_method[method],
            pad=2.5,
            fontsize=8.7,
            linespacing=0.88,
        )
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.0)
        ax.set_xticks((0.0, 0.5, 1.0))
        ax.set_yticks((0.0, 0.5, 1.0))
        ax.set_aspect("equal", adjustable="box")
        clean_axes(ax, "none")

    top_figure.supxlabel("Coordinate 1", fontsize=8.8)
    top_figure.supylabel("Coordinate 2", fontsize=8.8)
    x_limits = {ax.get_xlim() for ax in axes}
    y_limits = {ax.get_ylim() for ax in axes}
    if len(x_limits) != 1 or len(y_limits) != 1:
        raise AssertionError("Spatial panels do not share axis limits.")

    bottom_axes = bottom_figure.subplots(
        1,
        3,
        gridspec_kw={"width_ratios": (0.25, 3.2, 0.25)},
    )
    bottom_axes[0].axis("off")
    bottom_axes[2].axis("off")
    distance_axis = bottom_axes[1]
    wide = matched.pivot(
        index="seed",
        columns="tau",
        values="matched_distance",
    )
    candidate_fraction = (
        matched.groupby("tau")["candidate_probability"].first()
        .loc[list(MATCHED_BUDGETS)]
        * 100.0
    )
    x_positions = candidate_fraction.to_numpy()
    for _, values in wide.iterrows():
        distance_axis.plot(
            x_positions,
            [values[tau] for tau in MATCHED_BUDGETS],
            color="#8A8A8A",
            linewidth=0.65,
            alpha=0.48,
            zorder=1,
        )
        for x_position, tau in zip(x_positions, MATCHED_BUDGETS):
            style = style_for(_method_at_budget(tau))
            distance_axis.scatter(
                x_position,
                values[tau],
                s=10,
                color=style["color"],
                marker=style["marker"],
                linewidths=0.35,
                edgecolors="white",
                zorder=3,
            )

    summaries = matched.groupby("tau")["matched_distance"].agg(
        median="median",
        q25=lambda values: values.quantile(0.25),
        q75=lambda values: values.quantile(0.75),
    )
    distance_axis.plot(
        x_positions,
        summaries.loc[list(MATCHED_BUDGETS), "median"],
        color=style_for("BPM-NG")["color"],
        linewidth=1.15,
        zorder=4,
    )
    for x_position, tau in zip(x_positions, MATCHED_BUDGETS):
        style = style_for(_method_at_budget(tau))
        values = summaries.loc[tau]
        distance_axis.errorbar(
            x_position,
            values["median"],
            yerr=np.array(
                [
                    [values["median"] - values["q25"]],
                    [values["q75"] - values["median"]],
                ]
            ),
            fmt=style["marker"],
            color=style["color"],
            markersize=5.6,
            markeredgecolor="white",
            markeredgewidth=0.55,
            capsize=2.4,
            elinewidth=1.2,
            zorder=5,
        )
    distance_axis.set_title(
        "(e) Matched distance to exact NG",
        fontsize=8.7,
        pad=2.5,
    )
    distance_axis.set_xticks(
        x_positions,
        tuple(f"{value:.1f}" for value in x_positions),
    )
    distance_axis.set_xlabel(
        "Expected candidate fraction, " + r"$\mathbb{E}[M]/C$ (%)"
    )
    distance_axis.set_ylabel(r"$D_{\mathrm{match}}$ to exact NG $\downarrow$")
    distance_axis.set_xlim(7.0, 104.0)
    distance_axis.set_ylim(0.0, 1.12 * matched["matched_distance"].max())
    clean_axes(distance_axis, "y")

    spatial_data = displayed.merge(
        summary[summary["seed"] == DISPLAYED_SEED],
        on=["seed", "method", "tau", "candidate_probability"],
        how="left",
        suffixes=("", "_summary"),
    )
    spatial_data.insert(0, "panel", "spatial_layout")
    matched_data = matched.copy()
    matched_data.insert(0, "panel", "matched_distance")
    figure_data = pd.concat(
        (spatial_data, matched_data),
        ignore_index=True,
        sort=False,
    )
    save_figure(fig, FIGURE_ID, figure_data)
    print(f"prototype_layout.plot: generated {FIGURE_ID}")


if __name__ == "__main__":
    main()
