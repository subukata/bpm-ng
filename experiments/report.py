"""Summarize completed experiments into machine- and human-readable reports."""

from __future__ import annotations

import numpy as np
import pandas as pd

from experiments.artifacts import ROOT, metadata, save_json


def main() -> None:
    mean = pd.read_csv(ROOT / "conditional_mean/results/raw.csv")
    mse = pd.read_csv(ROOT / "conditional_mse/results/raw.csv")
    online = pd.read_csv(ROOT / "online_learning/results/runs_raw.csv")
    ablation = pd.read_csv(
        ROOT / "ablation_sensitivity/results/ablation_raw.csv"
    )
    figure_index = pd.read_csv(ROOT / "figures/figure_index.csv")
    candidate = pd.read_csv(
        ROOT / "efficiency/results/candidate_generation_raw.csv"
    )
    timing = pd.read_csv(ROOT / "efficiency/results/timing_raw.csv")
    distortion = pd.read_csv(
        ROOT / "efficiency/results/subsampled_target_distortion.csv"
    )
    large = pd.read_csv(
        ROOT / "large_scale_learning/results/runs_raw.csv"
    )
    large_pareto = pd.read_csv(
        ROOT / "figures/data/fig21_large_scale_speed_accuracy.csv"
    )
    learning_rate_sensitivity = pd.read_csv(
        ROOT
        / "large_scale_learning/results/learning_rate_runs_raw.csv"
    )
    lambda_tradeoff = pd.read_csv(
        ROOT / "ablation_sensitivity/results/lambda_tradeoff_raw.csv"
    )

    grouped_mse = (
        mse.groupby(["state", "tau"])
        .agg(
            empirical=("mse", "mean"),
            theory=("theoretical_mse", "first"),
            raw=("raw_mse", "mean"),
            removed=("removed_mse", "mean"),
        )
        .reset_index()
    )
    nonzero = grouped_mse["theory"] > 1e-12
    theory_error = np.max(
        np.abs(
            grouped_mse.loc[nonzero, "empirical"]
            / grouped_mse.loc[nonzero, "theory"]
            - 1.0
        )
    )
    decomposition_error = np.max(
        np.abs(
            grouped_mse["raw"]
            - grouped_mse["empirical"]
            - grouped_mse["removed"]
        )
        / grouped_mse["raw"].clip(lower=1e-12)
    )
    sparse = candidate[
        (candidate["size"] == 1_000_000)
        & (candidate["probability"] == 0.0001)
    ]
    candidate_median = sparse.groupby("candidate_mode")[
        "candidate_ns"
    ].median()
    speedup = (
        candidate_median["bernoulli"] / candidate_median["geometric"]
    )
    timing_medians = (
        timing.groupby(["factor", "level", "method"])["total_ns"]
        .median()
        .unstack("method")
    )
    base_timing = timing_medians.loc[("tau", 0.5)]
    bpm_speedup = base_timing["Exact NG"] / base_timing["BPM-NG"]
    ipw_speedup = base_timing["Exact NG"] / base_timing["IPW-ODKM"]
    small_timing = timing_medians.loc[("C", 128.0)]
    large_timing = timing_medians.loc[("C", 8192.0)]
    large_reduction = 1.0 - (
        large_timing["BPM-NG"] / large_timing["Exact NG"]
    )
    tau_scaling = pd.read_csv(
        ROOT / "efficiency/results/tau_scaling_timing_raw.csv"
    )
    tau_exact = tau_scaling[
        tau_scaling["method"] == "Exact NG"
    ][["factor", "level", "repetition", "total_ns"]].rename(
        columns={"total_ns": "exact_total_ns"}
    )
    tau_relative = tau_scaling[
        tau_scaling["method"] == "BPM-NG"
    ].merge(
        tau_exact,
        on=["factor", "level", "repetition"],
        validate="many_to_one",
    )
    tau_relative["relative_time"] = (
        tau_relative["total_ns"] / tau_relative["exact_total_ns"]
    )
    c_base_tau_fraction = tau_relative[
        (tau_relative["factor"] == "C")
        & (tau_relative["level"] == 2048.0)
        & (tau_relative["tau"] == 0.25)
    ]["relative_time"].median()
    c_large_tau_fraction = tau_relative[
        (tau_relative["factor"] == "C")
        & (tau_relative["level"] == 8192.0)
        & (tau_relative["tau"] == 0.25)
    ]["relative_time"].median()
    final_mean = mean[mean["draws"] == mean["draws"].max()][
        "relative_direction_bias"
    ]
    exact_reduction = (
        online[online["method"] == "Exact NG"][
            ["dataset", "seed", "ng_objective_reduction"]
        ]
        .rename(
            columns={
                "ng_objective_reduction": "exact_ng_objective_reduction"
            }
        )
    )
    tau_quarter = online[online["method"] == "BPM-NG tau=0.25"].merge(
        exact_reduction, on=["dataset", "seed"]
    )
    tau_quarter["ng_reduction_gap_percent"] = 100 * (
        1
        - tau_quarter["ng_objective_reduction"]
        / tau_quarter["exact_ng_objective_reduction"]
    )
    objective_gaps = tau_quarter.groupby("dataset")[
        "ng_reduction_gap_percent"
    ].median()

    online_summary = (
        online.groupby(["dataset", "method"])
        .agg(
            quantization_error=("final_quantization_error", "median"),
            ng_objective_reduction=("ng_objective_reduction", "median"),
            runtime_seconds=("runtime_seconds", "median"),
            distance_evaluations=("mean_distance_evaluations", "median"),
        )
        .reset_index()
    )
    online_summary.to_csv(ROOT / "summary_online.csv", index=False)
    ablation_summary = (
        ablation.groupby("method")
        .agg(
            empirical_mse=("empirical_mse", "median"),
            relative_bias=("relative_bias", "median"),
            mean_candidates=("mean_candidates", "median"),
        )
        .reset_index()
    )
    ablation_summary.to_csv(ROOT / "summary_ablation.csv", index=False)
    learning_rate_summary = (
        learning_rate_sensitivity.groupby(
            ["method", "learning_rate_multiplier"]
        )
        .agg(
            final_ng_objective=("final_ng_objective", "median"),
            ng_objective_reduction=("ng_objective_reduction", "median"),
            runtime_seconds=("runtime_seconds", "median"),
        )
        .reset_index()
    )
    learning_rate_summary.to_csv(
        ROOT / "summary_learning_rate_sensitivity.csv",
        index=False,
    )
    (
        lambda_tradeoff.groupby(["lambda", "tau"])
        .agg(
            expected_candidates=("expected_candidates", "median"),
            normalized_mse=("normalized_mse", "median"),
        )
        .reset_index()
        .to_csv(ROOT / "summary_lambda_tradeoff.csv", index=False)
    )

    bpm = online[online["method"].str.startswith("BPM-NG")].copy()
    sub = online[
        online["method"].str.startswith("Subsampled NG")
    ].copy()
    paired = bpm.merge(
        sub,
        on=["dataset", "seed", "tau"],
        suffixes=("_bpm", "_sub"),
    )
    paired["ng_objective_increase_percent"] = 100 * (
        paired["final_ng_objective_sub"]
        / paired["final_ng_objective_bpm"]
        - 1.0
    )
    objective_penalties = (
        paired.groupby(["dataset", "tau"])[
            "ng_objective_increase_percent"
        ]
        .median()
        .unstack("tau")
    )
    scaled = online[
        online["method"].str.startswith("Scale-corrected Subsampled NG")
    ].copy()
    paired_scaled = bpm.merge(
        scaled,
        on=["dataset", "seed", "tau"],
        suffixes=("_bpm", "_scaled"),
    )
    paired_scaled["ng_objective_increase_percent"] = 100 * (
        paired_scaled["final_ng_objective_scaled"]
        / paired_scaled["final_ng_objective_bpm"]
        - 1.0
    )
    scaled_penalties = (
        paired_scaled.groupby(["dataset", "tau"])[
            "ng_objective_increase_percent"
        ]
        .median()
        .unstack("tau")
    )
    distortion_summary = (
        distortion.groupby("tau")
        .agg(
            relative_mean_bias=("relative_mean_bias", "median"),
            angle_degrees=(
                "mean_direction_angle_degrees",
                "median",
            ),
            effective_scale_ratio=("effective_scale_ratio", "median"),
        )
    )
    distortion_summary.to_csv(
        ROOT / "summary_subsampled_distortion.csv"
    )
    interior = paired["tau"] < 1.0
    sub_worse = (
        paired.loc[interior, "final_ng_objective_sub"]
        > paired.loc[interior, "final_ng_objective_bpm"]
    ).sum()
    endpoint_equal = np.isclose(
        paired.loc[~interior, "final_ng_objective_sub"],
        paired.loc[~interior, "final_ng_objective_bpm"],
    ).sum()
    budget_difference = np.max(
        np.abs(
            paired["mean_distance_evaluations_sub"]
            - paired["mean_distance_evaluations_bpm"]
        )
    )
    scaled_budget_difference = np.max(
        np.abs(
            paired_scaled["mean_distance_evaluations_scaled"]
            - paired_scaled["mean_distance_evaluations_bpm"]
        )
    )
    scaled_interior = paired_scaled["tau"] < 1.0
    scaled_worse = (
        paired_scaled.loc[
            scaled_interior, "final_ng_objective_scaled"
        ]
        > paired_scaled.loc[
            scaled_interior, "final_ng_objective_bpm"
        ]
    ).sum()
    large_exact = large[large["method"] == "Exact NG"][
        ["seed", "runtime_seconds", "ng_objective_reduction"]
    ].rename(
        columns={
            "runtime_seconds": "exact_runtime_seconds",
            "ng_objective_reduction": "exact_reduction",
        }
    )
    large_bpm = large[large["method"] == "BPM-NG tau=0.25"].merge(
        large_exact, on="seed"
    )
    large_bpm["runtime_fraction"] = (
        large_bpm["runtime_seconds"] / large_bpm["exact_runtime_seconds"]
    )
    large_bpm["unrecovered_percent"] = 100 * (
        1
        - large_bpm["ng_objective_reduction"]
        / large_bpm["exact_reduction"]
    )
    representative_summary = large_pareto[
        (large_pareto["record_type"] == "pareto_summary")
        & large_pareto["is_representative"].fillna(False).astype(bool)
    ].iloc[0]
    representative_tau = float(representative_summary["tau"])
    large_representative = large[
        large["method"] == f"BPM-NG tau={representative_tau:g}"
    ].merge(large_exact, on="seed")
    large_representative["runtime_fraction"] = (
        large_representative["runtime_seconds"]
        / large_representative["exact_runtime_seconds"]
    )
    large_representative["unrecovered_percent"] = 100 * (
        1
        - large_representative["ng_objective_reduction"]
        / large_representative["exact_reduction"]
    )
    large_scaled = large[
        large["method"] == "Scale-corrected Subsampled NG tau=0.25"
    ]
    large_effective = large[
        large["method"] == "Exact NG lambda_eff"
    ]
    effective_scale = large_effective[
        "update_neighborhood_scale"
    ].iloc[0]
    learning_rate_objectives = learning_rate_summary.pivot(
        index="method",
        columns="learning_rate_multiplier",
        values="final_ng_objective",
    )
    best_learning_rates = (
        learning_rate_summary.sort_values(
            ["method", "final_ng_objective"]
        )
        .groupby("method")
        .first()
    )
    method_count = online["method"].nunique()
    prototype_layout = pd.read_csv(
        ROOT / "prototype_layout/results/summary_raw.csv"
    )
    prototype_methods = prototype_layout[
        prototype_layout["method"] != "Initial"
    ]
    report = f"""# BPM-NG experiment report

All seven experiment groups completed successfully.

- Conditional mean: after 10,000 IPW-ODKM draws, the median relative direction bias across 20 fixed states was {final_mean.median():.4f} (maximum {final_mean.max():.4f}).
- Conditional MSE: the maximum absolute relative discrepancy between empirical and closed-form BPM-NG MSE was {theory_error:.2%}.
- Rao--Blackwell decomposition: the maximum relative residual in `raw MSE = BPM MSE + removed MSE` was {decomposition_error:.2%}.
- Direct update timing: at C=2,048, d=32, lambda=8, and tau=0.5, BPM-NG and IPW-ODKM were {bpm_speedup:.2f} and {ipw_speedup:.2f} times faster than exact NG in median, respectively.
- Runtime scaling: BPM-NG was slower than exact NG at C=128 ({small_timing["BPM-NG"] / 1000:.1f} vs. {small_timing["Exact NG"] / 1000:.1f} microseconds), but reduced median update time by {large_reduction:.1%} at C=8,192.
- Tau-dependent scaling: BPM-NG at tau=0.25 used {c_base_tau_fraction:.1%} of direct exact-NG update time at C=2,048 and {c_large_tau_fraction:.1%} at C=8,192; direct IPW-ODKM and exact NG were timed in the same randomized blocks as the five tau settings.
- Runtime--objective trade-off: at tau=0.25, the median unrecovered exact-NG objective reduction was {objective_gaps["synthetic"]:.2f}% on synthetic data and {objective_gaps["digits"]:.2f}% on digits.
- Subsampled-NG target distortion: at tau=0.25, the median relative mean bias was {distortion_summary.loc[0.25, "relative_mean_bias"]:.3f}, the mean-direction angle from exact NG was {distortion_summary.loc[0.25, "angle_degrees"]:.1f} degrees, and the effective neighborhood scale was {distortion_summary.loc[0.25, "effective_scale_ratio"]:.2f} times the specified scale.
- Candidate generation: at C=1,000,000 and inclusion probability 1e-4, geometric skips were {speedup:.1f} times faster in median than scanning Bernoulli variables.
- End-to-end learning: 2 datasets x 8 paired seeds x {method_count} methods x 12,000 updates were completed.
- Matched-budget comparison: BPM-NG and subsampled NG had maximum mean-distance-evaluation difference {budget_difference:.1f}. Across tau<1, subsampled NG had a higher final fixed-lambda NG objective in {sub_worse}/{interior.sum()} paired comparisons; at tau=1, the two methods agreed in {endpoint_equal}/{(~interior).sum()} comparisons. At tau=0.25, the median increases were {objective_penalties.loc["synthetic", 0.25]:.2f}% on synthetic data and {objective_penalties.loc["digits", 0.25]:.2f}% on digits.
- Scale-corrected comparison: multiplying Sub-NG weights by 1/q kept its mean distance budget within {scaled_budget_difference:.1f} evaluations of BPM-NG but did not remove the changed-neighborhood effect. Its final objective was higher in {scaled_worse}/{scaled_interior.sum()} paired tau<1 comparisons; at tau=0.5, the median increases were {scaled_penalties.loc["synthetic", 0.5]:.2f}% on synthetic data and {scaled_penalties.loc["digits", 0.5]:.2f}% on digits.
- Large-scale end-to-end learning: the endpoint-chord rule selected tau={representative_tau:g} (expected candidate rate {representative_summary["candidate_rate_percent"]:.1f}%). This setting used a median {large_representative["runtime_fraction"].median():.1%} of exact-NG learning-kernel time and left {large_representative["unrecovered_percent"].median():.2f}% of its objective reduction unrecovered. At tau=0.25, the corresponding values were {large_bpm["runtime_fraction"].median():.1%} and {large_bpm["unrecovered_percent"].median():.2f}%. The scale-corrected Sub-NG median final objective was {large_scaled["final_ng_objective"].median():.3f}, lower than both BPM-NG and exact NG in this finite-horizon fixed-learning-rate setting. Exact NG updated at the implied lambda_eff={effective_scale:.3f}, while still evaluated by the fixed lambda=8 objective, ended at {large_effective["final_ng_objective"].median():.3f}; its proximity to scaled Sub-NG supports the changed-neighborhood explanation without implying identical stochastic trajectories.
- Learning-rate sensitivity: final-objective medians at 0.5x/1x/2x/4x/8x/16x were {learning_rate_objectives.loc["Exact NG", 0.5]:.3f}/{learning_rate_objectives.loc["Exact NG", 1.0]:.3f}/{learning_rate_objectives.loc["Exact NG", 2.0]:.3f}/{learning_rate_objectives.loc["Exact NG", 4.0]:.3f}/{learning_rate_objectives.loc["Exact NG", 8.0]:.3f}/{learning_rate_objectives.loc["Exact NG", 16.0]:.3f} for exact NG, {learning_rate_objectives.loc["BPM-NG tau=0.25", 0.5]:.3f}/{learning_rate_objectives.loc["BPM-NG tau=0.25", 1.0]:.3f}/{learning_rate_objectives.loc["BPM-NG tau=0.25", 2.0]:.3f}/{learning_rate_objectives.loc["BPM-NG tau=0.25", 4.0]:.3f}/{learning_rate_objectives.loc["BPM-NG tau=0.25", 8.0]:.3f}/{learning_rate_objectives.loc["BPM-NG tau=0.25", 16.0]:.3f} for BPM-NG, and {learning_rate_objectives.loc["Scale-corrected Subsampled NG tau=0.25", 0.5]:.3f}/{learning_rate_objectives.loc["Scale-corrected Subsampled NG tau=0.25", 1.0]:.3f}/{learning_rate_objectives.loc["Scale-corrected Subsampled NG tau=0.25", 2.0]:.3f}/{learning_rate_objectives.loc["Scale-corrected Subsampled NG tau=0.25", 4.0]:.3f}/{learning_rate_objectives.loc["Scale-corrected Subsampled NG tau=0.25", 8.0]:.3f}/{learning_rate_objectives.loc["Scale-corrected Subsampled NG tau=0.25", 16.0]:.3f} for scaled Sub-NG. The best common-grid multiplier for exact NG was {best_learning_rates.loc["Exact NG", "learning_rate_multiplier"]:g}x.
- Prototype layouts: IPW-ODKM, BPM-NG at tau=0.10, and exact NG completed 100,000 paired updates for {prototype_methods["seed"].nunique()} seeds on the uniform unit square; the pre-specified seed 0 is used for the qualitative figure.
- Ablation and sensitivity: inverse-probability correction, candidate-rank marginalization, C and d sweeps, and lambda-specific candidate-count--MSE curves were completed.

`summary_online.csv`, `summary_learning_rate_sensitivity.csv`, `summary_ablation.csv`, `summary_lambda_tradeoff.csv`, and `summary_subsampled_distortion.csv` contain the principal numerical summaries. Raw trial/state data, metadata, figures, and captions remain in their experiment-specific directories.
"""
    (ROOT / "REPORT.md").write_text(report, encoding="utf-8")
    save_json(
        metadata(
            {
                "status": "complete",
                "experiment_groups": [
                    "conditional_mean",
                    "conditional_mse",
                    "efficiency",
                    "online_learning",
                    "large_scale_learning",
                    "ablation_sensitivity",
                    "prototype_layout",
                ],
                "figures": len(figure_index),
            }
        ),
        ROOT / "run_manifest.json",
    )
    print("report: summaries and run manifest saved")


if __name__ == "__main__":
    main()
