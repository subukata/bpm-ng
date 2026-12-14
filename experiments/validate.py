"""Validate numerical identities, experiment coverage, and figure artifacts."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from experiments.artifacts import ROOT
from experiments.config import (
    EFFICIENCY_STATES,
    FIXED_C,
    FIXED_D,
    FIXED_LAMBDA,
    MASTER_SEED,
)
from experiments.estimators import (
    candidate_probability,
    make_fixed_state,
    subsampled_ng_bias_variance,
)

LARGE_SCALE_TAUS = {
    0.0,
    0.05,
    0.10,
    0.15,
    0.20,
    0.25,
    0.50,
    0.75,
    1.0,
}


def main() -> None:
    mean = pd.read_csv(ROOT / "conditional_mean/results/raw.csv")
    assert mean.groupby("state").size().eq(7).all()
    assert mean["state"].nunique() == 20

    mse = pd.read_csv(ROOT / "conditional_mse/results/raw.csv")
    grouped = (
        mse.groupby(["state", "tau"])
        .agg(
            empirical=("mse", "mean"),
            theory=("theoretical_mse", "first"),
            raw=("raw_mse", "mean"),
            removed=("removed_mse", "mean"),
        )
        .reset_index()
    )
    nonzero = grouped["theory"] > 1e-12
    relative = np.abs(
        grouped.loc[nonzero, "empirical"]
        / grouped.loc[nonzero, "theory"]
        - 1.0
    )
    decomposition = np.abs(
        grouped["raw"] - grouped["empirical"] - grouped["removed"]
    ) / grouped["raw"].clip(lower=1e-12)
    assert relative.max() < 0.08
    assert decomposition.max() < 0.03
    assert grouped.loc[grouped["tau"] == 1.0, "empirical"].max() < 1e-20

    tradeoff = pd.read_csv(ROOT / "efficiency/results/tradeoff_raw.csv")
    observed_sub = (
        tradeoff[tradeoff["method"] == "Subsampled NG"]
        .groupby(["state", "tau"])["mse"]
        .mean()
    )
    theoretical_sub: list[float] = []
    for state_id in range(EFFICIENCY_STATES):
        rng = np.random.default_rng(MASTER_SEED + 3000 + state_id)
        state = make_fixed_state(rng, FIXED_C, FIXED_D, FIXED_LAMBDA)
        for tau in sorted(tradeoff["tau"].dropna().unique()):
            q = candidate_probability(FIXED_LAMBDA, float(tau))
            bias, variance = subsampled_ng_bias_variance(state, q)
            theoretical_sub.append(bias + variance)
    sub_theory = np.asarray(theoretical_sub)
    sub_observed = observed_sub.to_numpy()
    positive = sub_theory > 1e-12
    sub_error = np.abs(
        sub_observed[positive] / sub_theory[positive] - 1.0
    )
    assert sub_error.max() < 0.08
    distortion = pd.read_csv(
        ROOT / "efficiency/results/subsampled_target_distortion.csv"
    )
    assert len(distortion) == EFFICIENCY_STATES * 7
    assert distortion.groupby("state")["tau"].nunique().eq(7).all()
    assert np.isfinite(
        distortion.drop(columns=["state"]).to_numpy()
    ).all()
    assert distortion["relative_mean_bias"].between(0.0, 1.0).all()
    assert distortion["scale_adjusted_direction_error"].between(
        0.0, 1.0
    ).all()
    assert distortion["mean_direction_angle_degrees"].between(
        0.0, 90.0
    ).all()
    distortion_medians = distortion.groupby("tau").median(numeric_only=True)
    for metric in (
        "relative_mean_bias",
        "mean_direction_angle_degrees",
        "scale_adjusted_direction_error",
        "effective_scale_ratio",
    ):
        assert (distortion_medians[metric].diff().dropna() <= 1e-12).all()
    assert np.isclose(
        distortion_medians.loc[1.0, "effective_scale_ratio"], 1.0
    )

    timing = pd.read_csv(ROOT / "efficiency/results/timing_raw.csv")
    required_timing_columns = {
        "factor",
        "level",
        "method",
        "repetition",
        "candidate_count",
        "total_ns",
    }
    assert required_timing_columns.issubset(timing.columns)
    assert set(timing["method"]) == {"IPW-ODKM", "BPM-NG", "Exact NG"}
    assert (
        timing.groupby(["factor", "level", "method"])
        .size()
        .eq(80)
        .all()
    )
    assert np.isfinite(timing["total_ns"]).all()
    assert (timing["total_ns"] > 0).all()
    assert timing["candidate_count"].between(0, timing["C"]).all()
    timing_medians = (
        timing.groupby(["factor", "level", "method"])["total_ns"]
        .median()
        .unstack("method")
    )
    tau_zero = timing_medians.loc[("tau", 0.0)]
    tau_one = timing_medians.loc[("tau", 1.0)]
    assert 0.5 < tau_zero["BPM-NG"] / tau_zero["IPW-ODKM"] < 2.0
    assert 0.5 < tau_one["BPM-NG"] / tau_one["Exact NG"] < 2.0
    tau_scaling = pd.read_csv(
        ROOT / "efficiency/results/tau_scaling_timing_raw.csv"
    )
    assert set(tau_scaling["factor"]) == {"C", "d"}
    assert set(tau_scaling["method"]) == {
        "BPM-NG",
        "IPW-ODKM",
        "Exact NG",
    }
    bpm_scaling = tau_scaling[tau_scaling["method"] == "BPM-NG"]
    assert set(bpm_scaling["tau"]) == {0.0, 0.25, 0.5, 0.75, 1.0}
    assert (
        bpm_scaling.groupby(["factor", "level", "tau"])
        .size()
        .eq(80)
        .all()
    )
    baseline_scaling = tau_scaling[
        tau_scaling["method"].isin({"IPW-ODKM", "Exact NG"})
    ]
    assert baseline_scaling["tau"].isna().all()
    assert (
        baseline_scaling.groupby(["factor", "level", "method"])
        .size()
        .eq(80)
        .all()
    )
    assert np.isfinite(tau_scaling["total_ns"]).all()
    assert (tau_scaling["total_ns"] > 0).all()
    assert tau_scaling["candidate_count"].between(
        0, tau_scaling["C"]
    ).all()

    online = pd.read_csv(ROOT / "online_learning/results/runs_raw.csv")
    assert len(online) == 2 * 8 * 19
    assert online.groupby(["dataset", "seed"])["method"].nunique().eq(19).all()
    numeric = online.select_dtypes(include=[np.number]).drop(columns=["tau"])
    assert np.isfinite(numeric).all().all()
    method_tau = {
        "IPW-ODKM": 0.0,
        "BPM-NG tau=0.25": 0.25,
        "BPM-NG tau=0.5": 0.5,
        "BPM-NG tau=0.75": 0.75,
        "Exact NG": 1.0,
    }
    family = online[online["method"].isin(method_tau)].copy()
    family["tau_plot"] = family["method"].map(method_tau)
    exact = (
        online[online["method"] == "Exact NG"][
            ["dataset", "seed", "ng_objective_reduction"]
        ]
        .rename(
            columns={
                "ng_objective_reduction": "exact_ng_objective_reduction"
            }
        )
    )
    family = family.merge(exact, on=["dataset", "seed"])
    family["ng_reduction_gap_percent"] = 100 * (
        1
        - family["ng_objective_reduction"]
        / family["exact_ng_objective_reduction"]
    )
    assert set(family["tau_plot"]) == {0.0, 0.25, 0.5, 0.75, 1.0}
    gap_medians = (
        family.groupby(["dataset", "tau_plot"])[
            "ng_reduction_gap_percent"
        ]
        .median()
        .unstack("tau_plot")
    )
    assert np.allclose(gap_medians[1.0], 0.0)
    assert (gap_medians.diff(axis=1).iloc[:, 1:] <= 0).all().all()
    bpm = online[online["method"].str.startswith("BPM-NG")]
    subsampled = online[
        online["method"].str.startswith("Subsampled NG")
    ]
    paired = bpm.merge(
        subsampled,
        on=["dataset", "seed", "tau"],
        suffixes=("_bpm", "_sub"),
    )
    assert len(paired) == 2 * 8 * 5
    assert np.allclose(
        paired["mean_distance_evaluations_bpm"],
        paired["mean_distance_evaluations_sub"],
    )
    interior = paired["tau"] < 1.0
    assert (
        paired.loc[interior, "final_ng_objective_sub"]
        > paired.loc[interior, "final_ng_objective_bpm"]
    ).all()
    assert np.allclose(
        paired.loc[~interior, "final_ng_objective_sub"],
        paired.loc[~interior, "final_ng_objective_bpm"],
    )
    scaled = online[
        online["method"].str.startswith("Scale-corrected Subsampled NG")
    ]
    paired_scaled = bpm.merge(
        scaled,
        on=["dataset", "seed", "tau"],
        suffixes=("_bpm", "_scaled"),
    )
    assert len(paired_scaled) == 2 * 8 * 5
    assert np.allclose(
        paired_scaled["mean_distance_evaluations_bpm"],
        paired_scaled["mean_distance_evaluations_scaled"],
    )
    scaled_interior = paired_scaled["tau"] < 1.0
    assert (
        paired_scaled.loc[
            scaled_interior, "final_ng_objective_scaled"
        ]
        > paired_scaled.loc[
            scaled_interior, "final_ng_objective_bpm"
        ]
    ).all()
    assert np.allclose(
        paired_scaled.loc[
            ~scaled_interior, "final_ng_objective_scaled"
        ],
        paired_scaled.loc[
            ~scaled_interior, "final_ng_objective_bpm"
        ],
    )

    sensitivity = pd.read_csv(
        ROOT / "ablation_sensitivity/results/sensitivity_raw.csv"
    )
    nonzero = sensitivity["theoretical_mse"] > 1e-12
    sensitivity_error = np.abs(
        sensitivity.loc[nonzero, "empirical_mse"]
        / sensitivity.loc[nonzero, "theoretical_mse"]
        - 1.0
    )
    assert sensitivity_error.max() < 0.08
    lambda_tradeoff = pd.read_csv(
        ROOT / "ablation_sensitivity/results/lambda_tradeoff_raw.csv"
    )
    assert len(lambda_tradeoff) == 16 * 3 * 7
    assert set(lambda_tradeoff["lambda"]) == {2.0, 8.0, 32.0}
    assert lambda_tradeoff.groupby(
        ["state", "lambda"]
    )["tau"].nunique().eq(7).all()
    assert np.isfinite(
        lambda_tradeoff.drop(columns=["state"]).to_numpy()
    ).all()
    assert (lambda_tradeoff["theoretical_mse"] >= 0.0).all()
    assert (lambda_tradeoff["normalized_mse"] >= 0.0).all()
    assert (
        lambda_tradeoff[lambda_tradeoff["tau"] == 1.0][
            "theoretical_mse"
        ]
        == 0.0
    ).all()
    lambda_sorted = lambda_tradeoff.sort_values(
        ["state", "lambda", "expected_candidates"]
    )
    assert (
        lambda_sorted.groupby(["state", "lambda"])[
            "normalized_mse"
        ]
        .diff()
        .dropna()
        <= 1e-12
    ).all()

    large = pd.read_csv(
        ROOT / "large_scale_learning/results/runs_raw.csv"
    )
    large_trajectory = pd.read_csv(
        ROOT / "large_scale_learning/results/trajectory_raw.csv"
    )
    large_methods = {
        "Exact NG",
        *(f"BPM-NG tau={tau:g}" for tau in LARGE_SCALE_TAUS),
        "Subsampled NG tau=0.25",
        "Scale-corrected Subsampled NG tau=0.25",
        "Exact NG lambda_eff",
    }
    assert len(large) == 8 * len(large_methods)
    assert len(large_trajectory) == 8 * len(large_methods) * 7
    assert set(large["method"]) == large_methods
    assert large.groupby("seed")["method"].nunique().eq(
        len(large_methods)
    ).all()
    assert set(large["objective_neighborhood_scale"]) == {8.0}
    effective_exact = large[large["method"] == "Exact NG lambda_eff"]
    assert np.allclose(
        effective_exact["update_neighborhood_scale"],
        24.66587997319207,
    )
    assert set(
        large.loc[large["method"].str.startswith("BPM-NG"), "tau"]
    ) == LARGE_SCALE_TAUS
    large_candidates = (
        large[
            large["method"].isin(
                {
                    "BPM-NG tau=0.25",
                    "Subsampled NG tau=0.25",
                    "Scale-corrected Subsampled NG tau=0.25",
                }
            )
        ]
        .pivot(
            index="seed",
            columns="method",
            values="mean_distance_evaluations",
        )
    )
    assert np.allclose(
        large_candidates.to_numpy(),
        large_candidates.iloc[:, [0]].to_numpy(),
    )
    large_exact = large[large["method"] == "Exact NG"][
        ["seed", "runtime_seconds", "ng_objective_reduction"]
    ].rename(
        columns={
            "runtime_seconds": "exact_runtime",
            "ng_objective_reduction": "exact_reduction",
        }
    )
    large_bpm = large[large["method"] == "BPM-NG tau=0.25"].merge(
        large_exact, on="seed"
    )
    assert np.median(
        large_bpm["runtime_seconds"] / large_bpm["exact_runtime"]
    ) < 0.6
    large_bpm["unrecovered_percent"] = 100 * (
        1
        - large_bpm["ng_objective_reduction"]
        / large_bpm["exact_reduction"]
    )
    assert large_bpm["unrecovered_percent"].median() < 2.0
    large_endpoint_bpm = large_trajectory[
        large_trajectory["method"] == "BPM-NG tau=1"
    ].sort_values(["seed", "iteration"])
    large_endpoint_exact = large_trajectory[
        large_trajectory["method"] == "Exact NG"
    ].sort_values(["seed", "iteration"])
    assert np.allclose(
        large_endpoint_bpm["ng_objective"],
        large_endpoint_exact["ng_objective"],
        rtol=0.0,
        atol=1e-12,
    )
    assert np.allclose(
        large[large["method"] == "BPM-NG tau=1"][
            "mean_distance_evaluations"
        ],
        2048.0,
    )
    single_thread = pd.read_csv(
        ROOT
        / "large_scale_learning/results/single_thread_runtime_raw.csv"
    )
    assert len(single_thread) == 8 * 2
    assert set(single_thread["method"]) == {"Exact NG", "BPM-NG tau=0.1"}
    assert set(single_thread["threads"]) == {1}
    assert set(single_thread["warmup_updates"]) == {256}
    assert not single_thread["gc_enabled_during_timing"].any()
    single_exact = single_thread[single_thread["method"] == "Exact NG"][
        ["seed", "runtime_seconds"]
    ].rename(columns={"runtime_seconds": "exact_runtime"})
    single_bpm = single_thread[
        single_thread["method"] == "BPM-NG tau=0.1"
    ].merge(single_exact, on="seed")
    single_ratios = (
        single_bpm["runtime_seconds"] / single_bpm["exact_runtime"]
    )
    assert round(100 * single_ratios.median(), 1) == 24.4
    assert round(100 * single_ratios.quantile(0.25), 1) == 19.5
    assert round(100 * single_ratios.quantile(0.75), 1) == 31.1
    matched_single_objectives = single_thread.merge(
        large[["seed", "method", "final_ng_objective"]],
        on=["seed", "method"],
        suffixes=("_single", "_main"),
    )
    assert np.array_equal(
        matched_single_objectives["final_ng_objective_single"],
        matched_single_objectives["final_ng_objective_main"],
    )
    with (
        ROOT
        / "large_scale_learning/results/single_thread_runtime_metadata.json"
    ).open(encoding="utf-8") as metadata_file:
        single_metadata = json.load(metadata_file)
    assert set(
        single_metadata["configuration"]["thread_control"].values()
    ) == {"1"}
    assert {
        pool["num_threads"]
        for pool in single_metadata["environment"]["threadpools"]
    } == {1}
    assert single_metadata["git"]["commit"]
    learning_rate_runs = pd.read_csv(
        ROOT
        / "large_scale_learning/results/learning_rate_runs_raw.csv"
    )
    learning_rate_trajectory = pd.read_csv(
        ROOT
        / "large_scale_learning/results/learning_rate_trajectory_raw.csv"
    )
    sensitivity_methods = {
        "Exact NG",
        "BPM-NG tau=0.25",
        "Scale-corrected Subsampled NG tau=0.25",
    }
    assert len(learning_rate_runs) == 8 * 3 * 6
    assert len(learning_rate_trajectory) == 8 * 3 * 6 * 7
    assert set(learning_rate_runs["method"]) == sensitivity_methods
    assert set(learning_rate_runs["learning_rate_multiplier"]) == {
        0.5,
        1.0,
        2.0,
        4.0,
        8.0,
        16.0,
    }
    assert np.isfinite(
        learning_rate_runs.select_dtypes(include=[np.number])
        .drop(columns=["tau"])
        .to_numpy()
    ).all()
    assert (
        learning_rate_runs.groupby(
            ["seed", "learning_rate_multiplier"]
        )["method"]
        .nunique()
        .eq(3)
        .all()
    )
    assert (
        learning_rate_runs.groupby("seed")["initial_ng_objective"]
        .apply(lambda values: np.ptp(values.to_numpy()))
        .lt(1e-12)
        .all()
    )
    sensitivity_candidates = (
        learning_rate_runs[
            learning_rate_runs["method"] != "Exact NG"
        ]
        .pivot(
            index=["seed", "learning_rate_multiplier"],
            columns="method",
            values="mean_distance_evaluations",
        )
    )
    assert np.allclose(
        sensitivity_candidates.iloc[:, 0],
        sensitivity_candidates.iloc[:, 1],
    )
    baseline_sensitivity = learning_rate_runs[
        learning_rate_runs["learning_rate_multiplier"] == 1.0
    ]
    baseline_match = large[
        large["method"].isin(sensitivity_methods)
    ].merge(
        baseline_sensitivity,
        on=["dataset", "seed", "method"],
        suffixes=("_large", "_sensitivity"),
    )
    assert len(baseline_match) == 8 * 3
    assert np.allclose(
        baseline_match["final_ng_objective_large"],
        baseline_match["final_ng_objective_sensitivity"],
    )

    input_objective = pd.read_csv(
        ROOT / "figures/data/fig14_ng_objective_vs_inputs.csv"
    )
    assert len(input_objective) == 2 * 6 * 7
    assert set(input_objective["dataset"]) == {"synthetic", "digits"}
    assert set(input_objective["method"]) == {
        "Exact NG",
        "ODKM",
        "IPW-ODKM",
        "Subsampled NG tau=0.5",
        "Scale-corrected Subsampled NG tau=0.5",
        "BPM-NG tau=0.5",
    }
    assert set(input_objective["seed_count"]) == {8}
    assert (
        input_objective["q25"]
        <= input_objective["median"]
    ).all()
    assert (
        input_objective["median"]
        <= input_objective["q75"]
    ).all()

    speed_accuracy = pd.read_csv(
        ROOT / "figures/data/fig21_large_scale_speed_accuracy.csv"
    )
    speed_seed = speed_accuracy[
        speed_accuracy["record_type"] == "pareto_seed"
    ]
    speed_summary = speed_accuracy[
        speed_accuracy["record_type"] == "pareto_summary"
    ]
    large_trajectory = speed_accuracy[
        speed_accuracy["record_type"] == "trajectory"
    ]
    assert len(speed_seed) == 8 * len(LARGE_SCALE_TAUS)
    assert len(speed_summary) == len(LARGE_SCALE_TAUS)
    assert len(large_trajectory) == 2 * 7
    assert set(speed_seed["tau"]) == LARGE_SCALE_TAUS
    assert set(speed_summary["tau"]) == LARGE_SCALE_TAUS
    assert set(speed_summary["seed_count"]) == {8}
    assert set(large_trajectory["seed_count"]) == {8}
    representative = speed_summary[speed_summary["is_representative"]]
    assert len(representative) == 1
    representative_tau = representative["tau"].iloc[0]
    assert 0.0 < representative_tau < 1.0
    assert np.isclose(
        representative["knee_score"].iloc[0],
        speed_summary.loc[
            (speed_summary["tau"] > 0.0)
            & (speed_summary["tau"] < 1.0),
            "knee_score",
        ].max(),
    )
    assert set(large_trajectory["method"]) == {
        "Exact NG",
        f"BPM-NG tau={representative_tau:g}",
    }
    assert np.allclose(
        speed_summary["candidate_probability"],
        [
            candidate_probability(8.0, tau)
            for tau in speed_summary["tau"]
        ],
    )
    assert (
        speed_summary["expected_candidates"].diff().dropna() > 0.0
    ).all()
    assert (
        large_trajectory["q25"]
        <= large_trajectory["objective"]
    ).all()
    assert (
        large_trajectory["objective"]
        <= large_trajectory["q75"]
    ).all()
    for prefix in ("speedup", "retained"):
        assert (
            speed_summary[f"{prefix}_q25"]
            <= speed_summary[f"{prefix}_median"]
        ).all()
        assert (
            speed_summary[f"{prefix}_median"]
            <= speed_summary[f"{prefix}_q75"]
        ).all()
    assert np.isclose(
        speed_summary.loc[
            speed_summary["tau"] == 1.0, "retained_median"
        ].iloc[0],
        100.0,
    )
    learning_rate_plot = pd.read_csv(
        ROOT
        / "figures/data/fig16_large_scale_learning_rate_sensitivity.csv"
    )
    assert len(learning_rate_plot) == 3 * 6
    assert set(learning_rate_plot["seed_count"]) == {8}
    theory_plot = pd.read_csv(
        ROOT / "figures/data/fig10_theory_compact.csv"
    )
    empirical_budget = theory_plot[theory_plot["panel"] == "a"]
    assert len(empirical_budget) == 5
    assert set(empirical_budget["tau"]) == {0.0, 0.25, 0.5, 0.75, 1.0}
    assert (
        empirical_budget["expected_candidates"].diff().dropna() > 0
    ).all()
    assert (
        empirical_budget["empirical_q25"]
        <= empirical_budget["empirical"]
    ).all()
    assert (
        empirical_budget["empirical"]
        <= empirical_budget["empirical_q75"]
    ).all()
    assert np.isclose(empirical_budget.iloc[0]["theory"], 1.0)
    assert np.isclose(empirical_budget.iloc[-1]["theory"], 0.0)
    theoretical_budget = theory_plot[theory_plot["panel"] == "b"]
    assert len(theoretical_budget) == 3 * 5
    assert set(theoretical_budget["lambda"]) == {2.0, 8.0, 32.0}
    assert set(theoretical_budget["tau"]) == {
        0.0,
        0.25,
        0.5,
        0.75,
        1.0,
    }
    assert (
        theoretical_budget["q25"] <= theoretical_budget["median"]
    ).all()
    assert (
        theoretical_budget["median"] <= theoretical_budget["q75"]
    ).all()
    for _, budget_curve in theoretical_budget.groupby("lambda"):
        budget_curve = budget_curve.sort_values("expected_candidates")
        assert np.isclose(budget_curve.iloc[0]["median"], 1.0)
        assert np.isclose(budget_curve.iloc[-1]["median"], 0.0)
        assert (budget_curve["median"].diff().dropna() <= 0.0).all()
    decomposition_plot = pd.read_csv(
        ROOT / "figures/data/fig17_mse_decomposition_appendix.csv"
    )
    assert len(decomposition_plot) == 7
    relative_runtime = pd.read_csv(
        ROOT / "figures/data/fig11_efficiency_compact.csv"
    )
    assert len(relative_runtime) == 2 * 4 * 5
    assert set(relative_runtime["factor"]) == {"C", "d"}
    assert set(relative_runtime["tau"]) == {
        0.0,
        0.25,
        0.5,
        0.75,
        1.0,
    }
    assert set(relative_runtime["repetition_count"]) == {80}
    assert (relative_runtime["q25"] <= relative_runtime["median"]).all()
    assert (relative_runtime["median"] <= relative_runtime["q75"]).all()
    overview_plot = pd.read_csv(
        ROOT / "figures/data/fig18_bpm_family_overview.csv"
    )
    assert len(overview_plot) == 2 * 5 * 7
    assert set(overview_plot["dataset"]) == {"synthetic", "digits"}
    assert set(overview_plot["tau"]) == {0.0, 0.25, 0.5, 0.75, 1.0}
    assert set(overview_plot["seed_count"]) == {8}
    assert (overview_plot["q25"] <= overview_plot["median"]).all()
    assert (overview_plot["median"] <= overview_plot["q75"]).all()
    assert set(
        overview_plot.loc[
            overview_plot["dataset"] == "synthetic", "zoom_ymin"
        ]
    ) == {51.1}
    assert set(
        overview_plot.loc[
            overview_plot["dataset"] == "synthetic", "zoom_ymax"
        ]
    ) == {53.6}
    assert set(
        overview_plot.loc[
            overview_plot["dataset"] == "digits", "zoom_ymin"
        ]
    ) == {17.15}
    assert set(
        overview_plot.loc[
            overview_plot["dataset"] == "digits", "zoom_ymax"
        ]
    ) == {18.35}
    zoomed_interior = overview_plot[
        (overview_plot["tau"] >= 0.25)
        & (overview_plot["iteration"] > 0)
    ]
    assert (
        zoomed_interior["q25"] >= zoomed_interior["zoom_ymin"]
    ).all()
    assert (
        zoomed_interior["q75"] <= zoomed_interior["zoom_ymax"]
    ).all()
    zoomed_initial = overview_plot[overview_plot["iteration"] == 0]
    assert (
        zoomed_initial["q25"] > zoomed_initial["zoom_ymax"]
    ).all()
    overview_medians = overview_plot.pivot(
        index=["dataset", "iteration"],
        columns="tau",
        values="median",
    )
    assert (
        overview_medians.diff(axis=1).iloc[:, 1:] <= 1e-12
    ).all().all()
    online_trajectory = pd.read_csv(
        ROOT / "online_learning/results/trajectory_raw.csv"
    )
    endpoint_bpm = online_trajectory[
        online_trajectory["method"] == "BPM-NG tau=1"
    ].sort_values(["dataset", "seed", "iteration"])
    endpoint_exact = online_trajectory[
        online_trajectory["method"] == "Exact NG"
    ].sort_values(["dataset", "seed", "iteration"])
    assert np.allclose(
        endpoint_bpm["ng_objective"],
        endpoint_exact["ng_objective"],
        rtol=0.0,
        atol=1e-12,
    )

    distortion_plot = pd.read_csv(
        ROOT / "figures/data/fig19_subsampling_mean_distortion.csv"
    )
    distortion_mean = distortion_plot[
        distortion_plot["record_type"] == "conditional_mean"
    ].copy()
    distortion_final = distortion_plot[
        distortion_plot["record_type"] == "final_objective"
    ].copy()
    assert len(distortion_mean) == 5
    assert len(distortion_final) == 2 * 3 * 5
    assert set(distortion_mean["tau"]) == {
        0.0,
        0.25,
        0.5,
        0.75,
        1.0,
    }
    assert set(distortion_final["tau"]) == {
        0.0,
        0.25,
        0.5,
        0.75,
        1.0,
    }
    assert set(distortion_final["dataset"]) == {"synthetic", "digits"}
    assert set(distortion_final["family"]) == {
        "BPM-NG",
        "Subsampled NG",
        "Scale-corrected Subsampled NG",
    }
    assert set(distortion_final["seed_count"]) == {8}
    assert (distortion_final["q25"] <= distortion_final["median"]).all()
    assert (distortion_final["median"] <= distortion_final["q75"]).all()
    assert set(distortion_mean["state_count"]) == {EFFICIENCY_STATES}
    assert set(distortion_mean["C"]) == {FIXED_C}
    assert set(distortion_mean["d"]) == {FIXED_D}
    assert set(distortion_mean["lambda"]) == {FIXED_LAMBDA}
    assert (
        distortion_mean["expected_candidates"].diff().dropna() > 0.0
    ).all()
    for prefix in ("sub_error", "scaled_error", "angle"):
        assert (
            distortion_mean[f"{prefix}_q25"]
            <= distortion_mean[f"{prefix}_median"]
        ).all()
        assert (
            distortion_mean[f"{prefix}_median"]
            <= distortion_mean[f"{prefix}_q75"]
        ).all()
        assert (
            distortion_mean[f"{prefix}_median"].diff().dropna() <= 1e-12
        ).all()
    assert np.isclose(
        distortion_mean.iloc[-1]["sub_error_median"], 0.0
    )
    assert np.isclose(
        distortion_mean.iloc[-1]["scaled_error_median"], 0.0
    )
    assert np.isclose(distortion_mean.iloc[-1]["angle_median"], 0.0)
    assert np.isclose(
        distortion_mean.iloc[-1]["effective_scale_median"], 1.0
    )
    assert (
        distortion_mean["effective_scale_median"].diff().dropna()
        <= 1e-12
    ).all()
    online_runs = pd.read_csv(ROOT / "online_learning/results/runs_raw.csv")
    bpm_online = online_runs[
        online_runs["method"].str.startswith("BPM-NG tau=")
        & (online_runs["tau"] < 1.0)
    ][["dataset", "seed", "tau", "final_ng_objective"]].rename(
        columns={"final_ng_objective": "bpm_objective"}
    )
    scaled_online = online_runs[
        online_runs["method"].str.startswith(
            "Scale-corrected Subsampled NG tau="
        )
        & (online_runs["tau"] < 1.0)
    ][["dataset", "seed", "tau", "final_ng_objective"]].rename(
        columns={"final_ng_objective": "scaled_objective"}
    )
    paired_online = bpm_online.merge(
        scaled_online, on=["dataset", "seed", "tau"], validate="one_to_one"
    )
    assert len(paired_online) == 64
    assert (
        paired_online["scaled_objective"]
        > paired_online["bpm_objective"]
    ).all()

    prototype_layout = pd.read_csv(
        ROOT / "prototype_layout/results/prototypes_raw.csv"
    )
    prototype_summary = pd.read_csv(
        ROOT / "prototype_layout/results/summary_raw.csv"
    )
    layout_methods = {"Initial", "IPW-ODKM", "BPM-NG", "Exact NG"}
    layout_taus = {0.0, 0.10, 0.25, 0.50, 0.75, 1.0}
    assert len(prototype_layout) == 8 * 7 * 64
    assert len(prototype_summary) == 8 * 7
    assert set(prototype_layout["seed"]) == set(range(8))
    assert set(prototype_layout["method"]) == layout_methods
    assert (
        prototype_layout.groupby(
            ["seed", "method", "tau"], dropna=False
        )["prototype"]
        .nunique()
        .eq(64)
        .all()
    )
    assert np.isfinite(prototype_layout[["x", "y"]]).all().all()
    assert prototype_layout[["x", "y"]].ge(0.0).all().all()
    assert prototype_layout[["x", "y"]].le(1.0).all().all()
    initial_layouts = prototype_layout[
        prototype_layout["method"] == "Initial"
    ]
    assert (
        initial_layouts.groupby("seed")
        .apply(lambda frame: len(frame[["x", "y"]].drop_duplicates()))
        .eq(64)
        .all()
    )
    expected_layout_candidates = {
        ("IPW-ODKM", 0.0): candidate_probability(8.0, 0.0),
        ("BPM-NG", 0.10): candidate_probability(8.0, 0.10),
        ("BPM-NG", 0.25): candidate_probability(8.0, 0.25),
        ("BPM-NG", 0.50): candidate_probability(8.0, 0.50),
        ("BPM-NG", 0.75): candidate_probability(8.0, 0.75),
        ("Exact NG", 1.0): candidate_probability(8.0, 1.0),
    }
    for (method, tau), probability in expected_layout_candidates.items():
        method_summary = prototype_summary[
            (prototype_summary["method"] == method)
            & np.isclose(prototype_summary["tau"], tau)
        ]
        assert len(method_summary) == 8
        assert np.allclose(
            method_summary["candidate_probability"],
            probability,
        )
        assert np.allclose(
            method_summary["mean_candidate_count"].mean(),
            64 * probability,
            atol=0.03,
        )
    layout_figure_data = pd.read_csv(
        ROOT / "figures/data/fig22_prototype_layout.csv"
    )
    spatial_layout_data = layout_figure_data[
        layout_figure_data["panel"] == "spatial_layout"
    ]
    matched_layout_data = layout_figure_data[
        layout_figure_data["panel"] == "matched_distance"
    ]
    assert len(spatial_layout_data) == 7 * 64
    assert set(spatial_layout_data["seed"]) == {0}
    assert set(spatial_layout_data["method"]) == layout_methods
    assert len(matched_layout_data) == 8 * 6
    assert set(matched_layout_data["seed"]) == set(range(8))
    assert set(matched_layout_data["tau"]) == layout_taus
    matched_medians = (
        matched_layout_data.groupby("tau")["matched_distance"].median()
    )
    assert np.allclose(
        matched_medians.loc[[0.0, 0.10, 0.25, 0.50, 0.75]],
        [0.04525, 0.04151, 0.03821, 0.03630, 0.03564],
        atol=5e-6,
    )
    paired_layout = matched_layout_data.pivot(
        index="seed", columns="tau", values="matched_distance"
    )
    assert (paired_layout[0.10] < paired_layout[0.0]).all()
    nonincreasing = (
        np.diff(
            paired_layout[[0.0, 0.10, 0.25, 0.50, 0.75, 1.0]],
            axis=1,
        )
        <= 0.0
    ).all(axis=1)
    assert int(nonincreasing.sum()) == 2

    figure_index = pd.read_csv(ROOT / "figures/figure_index.csv")
    assert len(figure_index) == 21
    for figure_id in figure_index["figure_id"]:
        pdf = ROOT / f"figures/pdf/{figure_id}.pdf"
        png = ROOT / f"figures/png/{figure_id}.png"
        data = ROOT / f"figures/data/{figure_id}.csv"
        assert pdf.stat().st_size > 1000
        assert data.stat().st_size > 20
        with Image.open(png) as image:
            assert image.width >= 1400
            assert image.height >= 700
    print(
        "validation passed:",
        f"max MSE error={relative.max():.2%},",
        f"max subsampled-NG MSE error={sub_error.max():.2%},",
        f"max decomposition error={decomposition.max():.2%},",
        f"max sensitivity error={sensitivity_error.max():.2%}",
    )


if __name__ == "__main__":
    main()
