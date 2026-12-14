"""Checks before the revision experiments (experiments/PLAN.md, section 7).

A  reproduction of the submitted large-scale results (seed 0) in the revision environment (one thread)
B  reproduction of the submitted online results (seed 0, synthetic and digits)
C  equivalence of implementations: truncated NG at K=C and exact NG; truncated NG at K<C and a direct reference
   (full sort, first K ranks); BPM-NG at tau=1 and exact NG; the timed updates (estimators.timed_method_update)
   and the learning updates (learning.online_step) of every method
D  floating-point mode: the learning results with subnormal numbers flushed (FTZ/DAZ, the mode of the timings)
   equal those of the default mode; in the fixed states where exact NG meets subnormal weights (C=8192 at
   lambda=8, lambda=2 at C=2048) the updates of the two modes agree, and the rough cost of the subnormal
   arithmetic is recorded (rough: not pinned, not a timing of the paper)

Run from the repository root:  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.checks.reproduce
Writes experiments/rev1/checks/results/<run-id>/: env.json, checks.jsonl (one line per check), summary.md.
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment, skill_scripts_on_path

single_thread_environment()
skill_scripts_on_path()

import argparse  # noqa: E402
import time  # noqa: E402
from dataclasses import replace  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

import fpmode  # noqa: E402

from experiments.config import FIXED_LAMBDA, MASTER_SEED, ONLINE_CHECKPOINTS, ONLINE_UPDATES  # noqa: E402
from experiments.estimators import make_fixed_state, timed_method_update  # noqa: E402
from experiments.large_scale_learning.run import (  # noqa: E402
    CHECKPOINTS,
    EFFECTIVE_NEIGHBORHOOD_SCALE,
    N_PROTOTYPES,
    N_UPDATES,
    NEIGHBORHOOD_SCALE,
    make_dataset,
)
from experiments.learning import (  # noqa: E402
    geometric_schedule,
    initialize_prototypes,
    load_experiment_dataset,
    online_step,
    train,
)
from experiments.rev1.common import EXPERIMENTS, JsonlWriter, environment, new_run_id, write_json  # noqa: E402

RESULTS = EXPERIMENTS / "rev1" / "checks" / "results"
SUBMITTED_LARGE = EXPERIMENTS / "large_scale_learning" / "results" / "runs_raw.csv"
SUBMITTED_ONLINE = EXPERIMENTS / "online_learning" / "results" / "runs_raw.csv"
TIMED_TO_LEARNING = {
    "Exact NG": "ng",
    "IPW-ODKM": "ipw_odkm",
    "BPM-NG": "bpm",
    "Sub-NG": "subsampled_ng",
    "Scaled Sub-NG": "scale_corrected_subsampled_ng",
    "Truncated NG": "truncated_ng",
}


def large_setup(seed: int):
    data_seed = MASTER_SEED + 30000 + seed
    dataset = make_dataset(data_seed)
    indices = np.random.default_rng(data_seed + 1000).choice(
        dataset.initial_pool.shape[0], size=N_PROTOTYPES, replace=False
    )
    return data_seed, dataset, dataset.initial_pool[indices].copy()


def large_run(seed: int, method: str, tau, update_scale: float, top_k=None) -> dict:
    data_seed, dataset, initial = large_setup(seed)
    stream = 0 if method == "ng" else 1
    trajectory, summary = train(
        method, dataset, initial, geometric_schedule(0.08, 0.01, N_UPDATES), update_scale, CHECKPOINTS,
        np.random.default_rng(data_seed + 2000 + stream), tau=tau,
        evaluation_neighborhood_scale=NEIGHBORHOOD_SCALE, top_k=top_k,
    )
    return {
        "initial_ng_objective": trajectory[0]["ng_objective"],
        "final_ng_objective": trajectory[-1]["ng_objective"],
        "final_quantization_error": trajectory[-1]["quantization_error"],
        "mean_distance_evaluations": summary["mean_distance_evaluations"],
        "runtime_seconds": summary["runtime_seconds"],
    }


def relative_difference(a: float, b: float) -> float:
    return abs(a - b) / max(abs(b), 1e-300)


def steps(prototypes: np.ndarray, stream: np.ndarray, method: str, rng_seed: int, *, tau=None, top_k=None,
          scale: float = NEIGHBORHOOD_SCALE) -> np.ndarray:
    rates = geometric_schedule(0.08, 0.01, N_UPDATES)
    rng = np.random.default_rng(rng_seed)
    current = prototypes.copy()
    for t in range(stream.shape[0]):
        online_step(current, stream[t], float(rates[t]), scale, method, rng, tau=tau, top_k=top_k)
    return current


def reference_truncated_steps(prototypes: np.ndarray, stream: np.ndarray, top_k: int,
                              scale: float = NEIGHBORHOOD_SCALE) -> np.ndarray:
    """Direct reference: the full order of exact NG, the first top_k ranks, NG weights exp(-k/lambda)."""
    rates = geometric_schedule(0.08, 0.01, N_UPDATES)
    current = prototypes.copy()
    index = np.arange(current.shape[0])
    for t in range(stream.shape[0]):
        differences = stream[t] - current[index]
        squared = np.einsum("ij,ij->i", differences, differences)
        order = np.lexsort((index, squared))[:top_k]
        weights = np.exp(-np.arange(top_k) / scale)
        current[index[order]] += float(rates[t]) * weights[:, None] * differences[order]
    return current


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="skip the full-length runs of D (smoke test)")
    args = parser.parse_args()
    run_id = new_run_id("checks")
    output = RESULTS / run_id
    write_json(environment({"script": "rev1/checks/reproduce.py", "run_id": run_id}), output / "env.json")
    started = time.perf_counter()
    lines: list[dict] = []
    failures: list[str] = []

    with threadpool_limits(limits=1), JsonlWriter(output / "checks.jsonl") as writer:
        def record(row: dict) -> None:
            row["elapsed_seconds"] = round(time.perf_counter() - started, 2)
            writer.write(row)
            lines.append(row)
            if not row.get("passed", True):
                failures.append(row["check"])
            print(row["check"], "passed" if row.get("passed", True) else "FAILED", flush=True)

        fpmode.check(fpmode.set_flush(False), False)

        # A: large-scale, seed 0, default floating-point mode
        submitted = pd.read_csv(SUBMITTED_LARGE)
        submitted = submitted[submitted.seed == 0].set_index("method")
        large_default: dict[str, dict] = {}
        for label, method, tau, scale in (
            ("Exact NG", "ng", None, NEIGHBORHOOD_SCALE),
            ("BPM-NG tau=0.1", "bpm", 0.1, NEIGHBORHOOD_SCALE),
            ("Scale-corrected Subsampled NG tau=0.25", "scale_corrected_subsampled_ng", 0.25, NEIGHBORHOOD_SCALE),
            ("Exact NG lambda_eff", "ng", None, EFFECTIVE_NEIGHBORHOOD_SCALE),
        ):
            result = large_run(0, method, tau, scale)
            large_default[label] = result
            reference = submitted.loc[label]
            differences = {
                key: relative_difference(result[key], float(reference[key]))
                for key in ("initial_ng_objective", "final_ng_objective", "mean_distance_evaluations")
            }
            record({"check": f"A large seed0 {label}", "result": result,
                    "submitted": {key: float(reference[key]) for key in differences},
                    "relative_differences": differences,
                    "passed": max(differences.values()) <= 1e-9})

        # B: online, seed 0
        online = pd.read_csv(SUBMITTED_ONLINE)
        online = online[online.seed == 0]
        rates = geometric_schedule(0.08, 0.01, ONLINE_UPDATES)
        for dataset_index, name in enumerate(("synthetic", "digits")):
            data_seed = MASTER_SEED + 10000 * dataset_index
            dataset = load_experiment_dataset(name, data_seed, ONLINE_UPDATES)
            initial = initialize_prototypes(dataset, np.random.default_rng(data_seed + 1000))
            for label, method, tau, stream in (
                ("IPW-ODKM", "ipw_odkm", None, 2),
                ("BPM-NG tau=0.25", "bpm", 0.25, 3),
                ("Exact NG", "ng", None, 18),
            ):
                trajectory, _ = train(method, dataset, initial, rates, FIXED_LAMBDA, ONLINE_CHECKPOINTS,
                                      np.random.default_rng(data_seed + 2000 + stream), tau=tau)
                reference = online[(online.dataset == name) & (online.method == label)].iloc[0]
                result = {"final_ng_objective": trajectory[-1]["ng_objective"],
                          "final_quantization_error": trajectory[-1]["quantization_error"]}
                differences = {key: relative_difference(result[key], float(reference[key])) for key in result}
                record({"check": f"B online {name} seed0 {label}", "result": result,
                        "submitted": {key: float(reference[key]) for key in result},
                        "relative_differences": differences, "passed": max(differences.values()) <= 1e-9})

        # C: equivalence of implementations (large data, seed 0, first 500 updates)
        data_seed, dataset, initial = large_setup(0)
        stream = dataset.stream[:500]
        exact = steps(initial, stream, "ng", 1)
        full_k = steps(initial, stream, "truncated_ng", 1, top_k=N_PROTOTYPES)
        record({"check": "C1 truncated K=C equals exact NG (bitwise)",
                "max_abs_difference": float(np.max(np.abs(full_k - exact))),
                "passed": bool(np.array_equal(full_k, exact))})
        for k in (15, 25, 49, 73):
            ours = steps(initial, stream, "truncated_ng", 1, top_k=k)
            reference = reference_truncated_steps(initial, stream, k)
            record({"check": f"C2 truncated K={k} equals the direct reference",
                    "max_abs_difference": float(np.max(np.abs(ours - reference))),
                    "differs_from_exact": float(np.max(np.abs(ours - exact))),
                    "passed": bool(np.allclose(ours, reference, rtol=0, atol=1e-12))})
        bpm_one = steps(initial, stream, "bpm", 1, tau=1.0)
        record({"check": "C3 BPM-NG tau=1 equals exact NG (rounding)",
                "max_abs_difference": float(np.max(np.abs(bpm_one - exact))),
                "passed": bool(np.allclose(bpm_one, exact, rtol=0, atol=1e-10))})
        for c, lam in ((2048, 8.0), (128, 8.0), (2048, 2.0)):
            base = make_fixed_state(np.random.default_rng(MASTER_SEED + 4000), c, 32, lam)
            for timed, tau, top_k in (
                ("Exact NG", 0.5, None), ("IPW-ODKM", 0.5, None), ("BPM-NG", 0.0, None), ("BPM-NG", 0.1, None),
                ("BPM-NG", 1.0, None), ("Sub-NG", 0.25, None), ("Scaled Sub-NG", 0.25, None),
                ("Truncated NG", 0.5, 15), ("Truncated NG", 0.5, 49), ("Truncated NG", 0.5, c),
            ):
                state = replace(base, prototypes=base.prototypes.copy())
                timed_method_update(state, timed, np.random.default_rng(7), tau=tau, learning_rate=0.01, top_k=top_k)
                learned = base.prototypes.copy()
                online_step(learned, base.x, 0.01, lam, TIMED_TO_LEARNING[timed], np.random.default_rng(7),
                            tau=tau, top_k=top_k)
                difference = float(np.max(np.abs(state.prototypes - learned)))
                record({"check": f"C4 timed update equals learning update: {timed} tau={tau} K={top_k} C={c} "
                                 f"lambda={lam:g}", "max_abs_difference": difference,
                        "passed": difference <= 1e-12})

        # D: floating-point mode
        if not args.quick:
            for label, method, tau, top_k in (
                ("Exact NG", "ng", None, None),
                ("BPM-NG tau=0.1", "bpm", 0.1, None),
                ("Truncated NG K=15", "truncated_ng", None, 15),
            ):
                fpmode.check(fpmode.set_flush(False), False)
                default = large_default.get(label) or large_run(0, method, tau, NEIGHBORHOOD_SCALE, top_k)
                fpmode.check(fpmode.set_flush(True), True)
                flushed = large_run(0, method, tau, NEIGHBORHOOD_SCALE, top_k)
                fpmode.check(fpmode.set_flush(False), False)
                differences = {key: relative_difference(flushed[key], default[key])
                               for key in ("final_ng_objective", "final_quantization_error")}
                record({"check": f"D1 large seed0 {label}: flushed equals default", "default": default,
                        "flushed": flushed, "relative_differences": differences,
                        "passed": max(differences.values()) <= 1e-12})
        for c, lam in ((8192, 8.0), (2048, 2.0), (2048, 8.0)):
            base = make_fixed_state(np.random.default_rng(MASTER_SEED + 4000), c, 32, lam)
            weights = np.exp(-np.arange(c) / lam)
            subnormal_ranks = int(np.count_nonzero((weights > 0) & (weights < np.finfo(float).tiny)))
            result = {}
            for on in (False, True):
                fpmode.check(fpmode.set_flush(on), on)
                state = replace(base, prototypes=base.prototypes.copy())
                rng = np.random.default_rng(3)
                times = [timed_method_update(state, "Exact NG", rng, tau=0.5)["total_ns"] for _ in range(60)]
                result["flushed" if on else "default"] = {"prototypes": state.prototypes,
                                                          "median_us": float(np.median(times[10:]) / 1e3)}
            fpmode.check(fpmode.set_flush(False), False)
            difference = float(np.max(np.abs(result["flushed"]["prototypes"] - result["default"]["prototypes"])))
            record({"check": f"D2 exact NG fixed state C={c} lambda={lam:g}: modes agree",
                    "subnormal_weight_ranks": subnormal_ranks, "max_abs_difference": difference,
                    "rough_median_us_default": result["default"]["median_us"],
                    "rough_median_us_flushed": result["flushed"]["median_us"],
                    "passed": difference <= 1e-280})

    summary = ["# Checks before the revision experiments", "", f"run-id: {run_id}", "",
               "| check | passed | detail |", "|---|---|---|"]
    for row in lines:
        detail = {key: value for key, value in row.items()
                  if key in ("relative_differences", "max_abs_difference", "differs_from_exact",
                             "rough_median_us_default", "rough_median_us_flushed", "subnormal_weight_ranks")}
        summary.append(f"| {row['check']} | {row.get('passed', True)} | {detail} |")
    summary += ["", f"failures: {failures if failures else 'none'}",
                f"elapsed: {time.perf_counter() - started:.1f} s"]
    (output / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary[-2:]))
    print("results:", output)


if __name__ == "__main__":
    main()
