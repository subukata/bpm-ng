"""Figures 1-3 of the revision: the submitted figures redrawn at column width, with unchanged content.

The figures are drawn to be readable at journal column width.  The data, aggregation, uncertainty and
styles are those of the submitted figures (experiments/compact_figures.py: plot_theory, plot_bpm_family_overview;
experiments/prototype_layout/plot.py), which stay frozen; only the layout changes (column width, 2 x 2 or stacked
panels, text of at least 8 pt in print).

  Figure 1 (fig_theory_mse): normalized conditional MSE against the expected candidate count; 16 fixed states,
      median and interquartile range (figures/data/fig02_conditional_mse.csv,
      ablation_sensitivity/results/lambda_tradeoff_raw.csv).
  Figure 2 (fig_bpm_trajectories): BPM-NG trajectories at tau in {0, 0.25, 0.5, 0.75, 1}, eight seeds, median and
      interquartile range (online_learning/results/trajectory_raw.csv).
  Figure 3 (fig_prototype_layout): prototype layouts of seed 0 after 100,000 updates and the matched distance to
      exact NG over eight seeds (prototype_layout/results/prototypes_raw.csv).

Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.figures.fig_submitted_rerender
"""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import Voronoi, voronoi_plot_2d

from experiments.rev1.figures import style

SUBMITTED = style.PAPER / "experiments"
BPM_OVERVIEW_ZOOM_LIMITS = {"synthetic": (51.1, 53.6), "digits": (17.15, 18.35)}  # the submitted limits


# ---------------------------------------------------------------------------------------------------- Figure 1


def theory_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    displayed = {0.0, 0.25, 0.5, 0.75, 1.0}
    mse = pd.read_csv(SUBMITTED / "figures" / "data" / "fig02_conditional_mse.csv")
    mse = mse[mse["tau"].isin(displayed)].copy()
    raw = pd.read_csv(SUBMITTED / "ablation_sensitivity" / "results" / "lambda_tradeoff_raw.csv")
    ipw = raw[raw["tau"] == 0.0][["state", "lambda", "theoretical_mse"]].rename(columns={"theoretical_mse": "ipw_mse"})
    raw = raw.merge(ipw, on=["state", "lambda"], validate="many_to_one")
    raw["relative_mse"] = raw["theoretical_mse"] / raw["ipw_mse"]
    tradeoff = (raw[raw["tau"].isin(displayed)].groupby(["lambda", "tau", "expected_candidates"])["relative_mse"]
                .agg(median="median", q25=lambda x: x.quantile(0.25), q75=lambda x: x.quantile(0.75),
                     state_count="count").reset_index())
    return mse, tradeoff


def figure1() -> None:
    mse, tradeoff = theory_data()
    fig, axes = plt.subplots(1, 2, figsize=(style.COLUMN_WIDTH_IN, 2.25), sharey=True, layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, wspace=0.04)
    x = mse["expected_candidates"]
    ax = axes[0]
    ax.fill_between(x, mse["empirical_q25"], mse["empirical_q75"], color=style.BLUE, alpha=0.18, linewidth=0,
                    label="Empirical IQR")
    ax.plot(x, mse["empirical"], color=style.BLUE, marker="o", markersize=4.0, label="Empirical")
    ax.plot(x, mse["theory"], color=style.BLACK, marker="x", markersize=4.0, linestyle="--", label="Closed form")
    # The leader starts at the top-left corner of the label so that it passes left of the legend.
    ax.annotate(r"$\tau=0$" + "\n(IPW-ODKM)", xy=(x.iloc[0], mse["theory"].iloc[0]), xytext=(19, 0.5),
                fontsize=8, arrowprops={"arrowstyle": "-", "linewidth": 0.7, "relpos": (0.0, 1.0)})
    ax.annotate(r"$\tau=1$" + "\n(Exact NG)", xy=(x.iloc[-1], mse["theory"].iloc[-1]), xytext=(38, 0.22),
                fontsize=8, arrowprops={"arrowstyle": "-", "linewidth": 0.7})
    ax.set_title(r"Empirical, $\lambda=8$", fontsize=8.5, pad=2)
    ax.legend(handlelength=1.5, loc="upper right", fontsize=8, borderaxespad=0.1, labelspacing=0.3)

    lambda_styles = {2.0: {"color": "#0072B2", "marker": "o", "linestyle": "-"},
                     8.0: {"color": "#D55E00", "marker": "s", "linestyle": "--"},
                     32.0: {"color": "#009E73", "marker": "^", "linestyle": "-."}}
    ax = axes[1]
    for scale, group in tradeoff.groupby("lambda", sort=True):
        group = group.sort_values("expected_candidates")
        s = lambda_styles[float(scale)]
        ax.fill_between(group["expected_candidates"], group["q25"], group["q75"], color=s["color"], alpha=0.12,
                        linewidth=0)
        ax.plot(group["expected_candidates"], group["median"], markersize=4.0, label=rf"$\lambda={scale:g}$", **s)
    ax.set_title(r"Closed form", fontsize=8.5, pad=2)
    ax.legend(handlelength=1.6, fontsize=8, loc="upper right", borderaxespad=0.1, labelspacing=0.3)
    for index, ax in enumerate(axes):
        ax.set_xlim(0, 66)
        ax.set_xticks([0, 32, 64])
        ax.set_ylim(-0.04, 1.08)
        ax.grid(which="major")
        style.clean_axes(ax)
        style.panel_label(ax, f"({'ab'[index]})", x=-0.30 if index == 0 else -0.10, y=1.02)
    fig.supxlabel(r"Expected candidates per update, $\mathbb{E}[M]$", fontsize=9)
    axes[0].set_ylabel(r"MSE / IPW-ODKM MSE $\downarrow$")
    data = pd.concat([mse.assign(panel="a"), tradeoff.assign(panel="b")], ignore_index=True)
    style.save(fig, "fig_theory_mse", data)


# ---------------------------------------------------------------------------------------------------- Figure 2


def figure2() -> None:
    raw = pd.read_csv(SUBMITTED / "online_learning" / "results" / "trajectory_raw.csv")
    taus = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    bpm = raw[raw["method"].str.startswith("BPM-NG") & raw["tau"].isin(taus)].copy()
    summary = (bpm.groupby(["dataset", "method", "tau", "iteration"])
               .agg(median=("ng_objective", "median"), q25=("ng_objective", lambda x: x.quantile(0.25)),
                    q75=("ng_objective", lambda x: x.quantile(0.75)), seed_count=("seed", "nunique"))
               .reset_index())
    assert set(summary["seed_count"]) == {8}
    colors = dict(zip(taus, mpl.colormaps["viridis"](np.linspace(0.05, 0.88, len(taus)))))
    styles = {0.0: {"marker": "s", "linestyle": ":"}, 0.25: {"marker": "o", "linestyle": "--"},
              0.5: {"marker": "^", "linestyle": "-."}, 0.75: {"marker": "D", "linestyle": (0, (5, 2))},
              1.0: {"marker": "X", "linestyle": "-"}}
    labels = {0.0: r"$\tau=0$ (IPW-ODKM)", 0.25: r"$\tau=0.25$", 0.5: r"$\tau=0.5$", 0.75: r"$\tau=0.75$",
              1.0: r"$\tau=1$ (Exact NG)"}
    fig, axes = plt.subplots(2, 2, figsize=(style.COLUMN_WIDTH_IN, 3.75), sharex=True, layout="constrained")
    fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.05, wspace=0.05)
    panels = (("synthetic", "Synthetic", False), ("synthetic", "Synthetic (zoom)", True),
              ("digits", "Digits", False), ("digits", "Digits (zoom)", True))
    handles: dict[float, object] = {}
    for index, (ax, (dataset, title, zoomed)) in enumerate(zip(axes.ravel(), panels)):
        subset = summary[summary["dataset"] == dataset]
        for tau in taus:
            values = subset[subset["tau"] == tau].sort_values("iteration")
            if zoomed:
                values = values[values["iteration"] > 0]
            ax.fill_between(values["iteration"], values["q25"], values["q75"], color=colors[tau], alpha=0.10,
                            linewidth=0)
            line = ax.plot(values["iteration"], values["median"], color=colors[tau], markersize=3.8,
                           linewidth=1.2, **styles[tau])[0]
            handles.setdefault(tau, line)
        ax.set_title(title, fontsize=8.5, pad=2)
        ax.set_xlim(0, 12000)
        ax.set_xticks([0, 6000, 12000], ["0", "6k", "12k"])
        if zoomed:
            ax.set_ylim(*BPM_OVERVIEW_ZOOM_LIMITS[dataset])
        ax.grid(axis="y", which="major")
        style.clean_axes(ax)
        style.panel_label(ax, f"({'abcd'[index]})", x=-0.27, y=1.02)
    fig.supxlabel("Processed inputs", fontsize=9)
    fig.supylabel(r"Fixed-$\lambda$ NG objective $\downarrow$", fontsize=9)
    fig.legend([handles[t] for t in taus], [labels[t] for t in taus], title="BPM-NG", title_fontsize=8.5,
               loc="outside upper center", ncol=2, fontsize=8.5, handlelength=2.2, columnspacing=1.2,
               borderaxespad=0.1, labelspacing=0.3)
    style.save(fig, "fig_bpm_trajectories", summary)


# ---------------------------------------------------------------------------------------------------- Figure 3


def figure3() -> None:
    from experiments.prototype_layout import plot as submitted

    raw = pd.read_csv(SUBMITTED / "prototype_layout" / "results" / "prototypes_raw.csv")
    assert set(raw["seed"]) == set(range(8)) and set(raw["method"]) == set(submitted.METHOD_ORDER)
    displayed = raw[raw["seed"] == submitted.DISPLAYED_SEED].copy()
    matched = submitted._matched_distances(raw)
    grid = submitted._uniform_grid()

    fig = plt.figure(figsize=(style.COLUMN_WIDTH_IN, 4.55), layout="constrained")
    top, bottom = fig.subfigures(2, 1, height_ratios=(2.85, 1.25))
    axes = top.subplots(2, 2, sharex=True, sharey=True)
    titles = {"Initial": "(a) Initial\n ",
              "IPW-ODKM": "(b) IPW-ODKM, " + r"$\tau=0$" + "\n11.8% candidates",
              "BPM-NG": "(c) BPM-NG, " + r"$\tau=0.10$" + "\n20.6% candidates",
              "Exact NG": "(d) Exact NG, " + r"$\tau=1$" + "\n100% candidates"}
    for ax, method in zip(axes.ravel(), submitted.METHOD_ORDER):
        values = displayed[displayed["method"] == method]
        if method == "BPM-NG":
            values = submitted._at_budget(values, submitted.DISPLAYED_TAU)
        prototypes = values.sort_values("prototype")[["x", "y"]].to_numpy()
        voronoi_plot_2d(Voronoi(prototypes), ax=ax, show_points=False, show_vertices=False, line_colors="#AEB5BD",
                        line_width=0.35, line_alpha=0.55)
        ax.scatter(grid[:, 0], grid[:, 1], s=0.10, color="#CBD0D6", alpha=0.48, linewidths=0, rasterized=True,
                   zorder=1)
        ax.scatter(prototypes[:, 0], prototypes[:, 1], s=14, facecolors="none", edgecolors=style.BLUE,
                   linewidths=0.8, zorder=5)
        ax.set_title(titles[method], pad=2.5, fontsize=8.5, linespacing=0.95, loc="left")
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.0)
        ax.set_xticks((0.0, 0.5, 1.0), ("0", "0.5", "1"))
        ax.set_yticks((0.0, 0.5, 1.0), ("0", "0.5", "1"))
        ax.set_aspect("equal", adjustable="box")
        style.clean_axes(ax)
    assert len({ax.get_xlim() for ax in axes.ravel()}) == 1 and len({ax.get_ylim() for ax in axes.ravel()}) == 1
    top.supxlabel("Coordinate 1", fontsize=9)
    top.supylabel("Coordinate 2", fontsize=9)

    ax = bottom.subplots(1, 1)
    budgets = list(submitted.MATCHED_BUDGETS)
    wide = matched.pivot(index="seed", columns="tau", values="matched_distance")
    fraction = matched.groupby("tau")["candidate_probability"].first().loc[budgets].to_numpy() * 100.0
    method_style = {"IPW-ODKM": style.METHOD_STYLE["IPW-ODKM"], "BPM-NG": style.METHOD_STYLE["BPM-NG"],
                    "Exact NG": style.METHOD_STYLE["Exact NG"]}
    for _, values in wide.iterrows():
        ax.plot(fraction, [values[t] for t in budgets], color="#8A8A8A", linewidth=0.6, alpha=0.48, zorder=1)
        for xo, tau in zip(fraction, budgets):
            s = method_style[submitted._method_at_budget(tau)]
            ax.scatter(xo, values[tau], s=8, color=s["color"], marker=s["marker"], linewidths=0.35,
                       edgecolors="white", zorder=3)
    stats = matched.groupby("tau")["matched_distance"].agg(median="median", q25=lambda v: v.quantile(0.25),
                                                            q75=lambda v: v.quantile(0.75))
    ax.plot(fraction, stats.loc[budgets, "median"], color=style.BLUE, linewidth=1.15, zorder=4)
    for xo, tau in zip(fraction, budgets):
        s = method_style[submitted._method_at_budget(tau)]
        v = stats.loc[tau]
        ax.errorbar(xo, v["median"], yerr=np.array([[v["median"] - v["q25"]], [v["q75"] - v["median"]]]),
                    fmt=s["marker"], color=s["color"], markersize=5.0, markeredgecolor="white",
                    markeredgewidth=0.5, capsize=2.2, elinewidth=1.1, zorder=5)
    ax.set_title("(e) Matched distance to exact NG", fontsize=8.5, pad=2.5, loc="left")
    ax.set_xticks(fraction, [f"{v:.1f}" for v in fraction])
    ax.set_xlabel(r"Expected candidate fraction, $\mathbb{E}[M]/C$ (%)")
    ax.set_ylabel(r"$D_{\mathrm{match}}$ $\downarrow$")
    ax.set_xlim(7.0, 104.0)
    ax.set_ylim(0.0, 1.12 * matched["matched_distance"].max())
    ax.grid(axis="y", which="major")
    style.clean_axes(ax)
    data = pd.concat([displayed.assign(panel="spatial_layout"), matched.assign(panel="matched_distance")],
                     ignore_index=True, sort=False)
    style.save(fig, "fig_prototype_layout", data)


def main() -> None:
    figure1()
    figure2()
    figure3()


if __name__ == "__main__":
    main()
