"""Check that learning.online_step_lean gives bitwise the prototypes of learning.online_step (the submitted update).

E1  one update from fixed states (C in {128, 2048}, d in {8, 32}, lambda in {2, 8}), every method, the same draws
E2  600 learning updates on the large synthetic data (seed 0), main methods
E3  full runs through train(step_function=online_step_lean): large seed 0 (exact NG, BPM-NG tau=0.1, truncated K=49)
    and online seed 0 (synthetic and digits), against the submitted results and the submitted update

Run from the repository root:  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.checks.lean_equivalence
Writes experiments/rev1/checks/results/<run-id>/: env.json, checks.jsonl, summary.md.
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment

single_thread_environment()

import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from threadpoolctl import threadpool_limits  # noqa: E402

from experiments.config import FIXED_LAMBDA, MASTER_SEED, ONLINE_CHECKPOINTS, ONLINE_UPDATES  # noqa: E402
from experiments.estimators import make_fixed_state  # noqa: E402
from experiments.large_scale_learning.run import CHECKPOINTS, N_UPDATES, NEIGHBORHOOD_SCALE  # noqa: E402
from experiments.learning import (  # noqa: E402
    geometric_schedule,
    initialize_prototypes,
    load_experiment_dataset,
    online_step,
    online_step_lean,
    train,
)
from experiments.rev1.checks.reproduce import SUBMITTED_LARGE, SUBMITTED_ONLINE, large_setup  # noqa: E402
from experiments.rev1.common import EXPERIMENTS, JsonlWriter, environment, new_run_id, write_json  # noqa: E402

RESULTS = EXPERIMENTS / "rev1" / "checks" / "results"
METHODS = (
    ("okm", None, None), ("odkm", None, None), ("ipw_odkm", None, None),
    ("bpm", 0.0, None), ("bpm", 0.1, None), ("bpm", 0.25, None), ("bpm", 1.0, None),
    ("subsampled_ng", 0.25, None), ("scale_corrected_subsampled_ng", 0.25, None),
    ("ng", None, None), ("truncated_ng", None, 15), ("truncated_ng", None, 49), ("truncated_ng", None, 100000),
)


def main() -> None:
    run_id = new_run_id("lean_equivalence")
    output = RESULTS / run_id
    write_json(environment({"script": "rev1/checks/lean_equivalence.py", "run_id": run_id}), output / "env.json")
    started = time.perf_counter()
    lines: list[dict] = []

    with threadpool_limits(limits=1), JsonlWriter(output / "checks.jsonl") as writer:
        def record(row: dict) -> None:
            row["elapsed_seconds"] = round(time.perf_counter() - started, 2)
            writer.write(row)
            lines.append(row)
            print(row["check"], "passed" if row["passed"] else "FAILED", flush=True)

        # E1: one update from fixed states
        failures = []
        count = 0
        for c in (128, 2048):
            for d in (8, 32):
                for lam in (2.0, 8.0):
                    state = make_fixed_state(np.random.default_rng(MASTER_SEED + 4000), c, d, lam)
                    base = state.prototypes[np.random.default_rng(1).permutation(c)]
                    for method, tau, top_k in METHODS:
                        for seed in range(3):
                            a, b = base.copy(), base.copy()
                            online_step(a, state.x, 0.05, lam, method, np.random.default_rng(seed), tau=tau,
                                        top_k=top_k)
                            online_step_lean(b, state.x, 0.05, lam, method, np.random.default_rng(seed), tau=tau,
                                             top_k=top_k)
                            count += 1
                            if not np.array_equal(a, b):
                                failures.append((c, d, lam, method, tau, top_k, seed,
                                                 float(np.max(np.abs(a - b)))))
        record({"check": "E1 one update, every method, 8 states x 3 draws", "cases": count,
                "failures": failures[:10], "passed": not failures})

        # E2: 600 learning updates on the large data
        _, dataset, initial = large_setup(0)
        rates = geometric_schedule(0.08, 0.01, N_UPDATES)
        for method, tau, top_k in (("ng", None, None), ("bpm", 0.0, None), ("bpm", 0.1, None),
                                   ("scale_corrected_subsampled_ng", 0.25, None), ("truncated_ng", None, 49),
                                   ("ipw_odkm", None, None)):
            a, b = initial.copy(), initial.copy()
            rng_a, rng_b = np.random.default_rng(11), np.random.default_rng(11)
            for t in range(600):
                online_step(a, dataset.stream[t], float(rates[t]), NEIGHBORHOOD_SCALE, method, rng_a, tau=tau,
                            top_k=top_k)
                online_step_lean(b, dataset.stream[t], float(rates[t]), NEIGHBORHOOD_SCALE, method, rng_b,
                                 tau=tau, top_k=top_k)
            record({"check": f"E2 600 updates {method} tau={tau} K={top_k}",
                    "max_abs_difference": float(np.max(np.abs(a - b))), "passed": bool(np.array_equal(a, b))})

        # E3: full runs through train()
        submitted = pd.read_csv(SUBMITTED_LARGE)
        submitted = submitted[submitted.seed == 0].set_index("method")
        data_seed, dataset, initial = large_setup(0)
        for label, method, tau, top_k in (("Exact NG", "ng", None, None), ("BPM-NG tau=0.1", "bpm", 0.1, None),
                                          ("Truncated NG K=49", "truncated_ng", None, 49)):
            results = {}
            for name, function in (("submitted", online_step), ("lean", online_step_lean)):
                stream = 0 if method == "ng" else 1
                trajectory, summary = train(method, dataset, initial, rates, NEIGHBORHOOD_SCALE, CHECKPOINTS,
                                            np.random.default_rng(data_seed + 2000 + stream), tau=tau,
                                            evaluation_neighborhood_scale=NEIGHBORHOOD_SCALE, top_k=top_k,
                                            step_function=function)
                results[name] = {"final_ng_objective": trajectory[-1]["ng_objective"],
                                 "trajectory": [row["ng_objective"] for row in trajectory],
                                 "rough_runtime_seconds": summary["runtime_seconds"]}
            same = results["submitted"]["trajectory"] == results["lean"]["trajectory"]
            if label in submitted.index:
                same = same and results["lean"]["final_ng_objective"] == float(
                    submitted.loc[label, "final_ng_objective"])
            record({"check": f"E3 large seed0 {label}: lean run equals submitted run", "results": results,
                    "passed": bool(same)})
        online = pd.read_csv(SUBMITTED_ONLINE)
        online = online[online.seed == 0]
        rates_online = geometric_schedule(0.08, 0.01, ONLINE_UPDATES)
        for dataset_index, name in enumerate(("synthetic", "digits")):
            data_seed = MASTER_SEED + 10000 * dataset_index
            data = load_experiment_dataset(name, data_seed, ONLINE_UPDATES)
            start = initialize_prototypes(data, np.random.default_rng(data_seed + 1000))
            for label, method, tau, stream in (("IPW-ODKM", "ipw_odkm", None, 2), ("BPM-NG tau=0.25", "bpm", 0.25, 3),
                                               ("Exact NG", "ng", None, 18)):
                runs = {}
                for function_name, function in (("submitted", online_step), ("lean", online_step_lean)):
                    trajectory, _ = train(method, data, start, rates_online, FIXED_LAMBDA, ONLINE_CHECKPOINTS,
                                          np.random.default_rng(data_seed + 2000 + stream), tau=tau,
                                          step_function=function)
                    runs[function_name] = [(row["ng_objective"], row["quantization_error"]) for row in trajectory]
                reference = online[(online.dataset == name) & (online.method == label)].iloc[0]
                record({"check": f"E3 online {name} seed0 {label}: lean run equals submitted run",
                        "final_lean": runs["lean"][-1],
                        "final_submitted_csv": (float(reference.final_ng_objective),
                                                float(reference.final_quantization_error)),
                        "passed": runs["lean"] == runs["submitted"]})

    failed = [row["check"] for row in lines if not row["passed"]]
    summary = ["# Lean update: equivalence with the submitted update", "", f"run-id: {run_id}", "",
               "| check | passed |", "|---|---|"]
    summary += [f"| {row['check']} | {row['passed']} |" for row in lines]
    summary += ["", f"failures: {failed if failed else 'none'}", f"elapsed: {time.perf_counter() - started:.1f} s"]
    (output / "summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary[-2:]))
    print("results:", output)


if __name__ == "__main__":
    main()
