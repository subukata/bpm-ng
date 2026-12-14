"""Scaled Sub-NG with the precision cut against Scaled Sub-NG without it, on the E3 problems with the E3 schedules
(added 2026-12-12; experiments/PLAN.md, section 10).

The E3 runs of Scaled Sub-NG (tuning/results/20261211_204658_e3eval_full) sorted every candidate ("numba (full)"),
whereas exact NG and BPM-NG ran with the precision cut.  The cut keeps the nearest K = ceil(53 log(2) lambda)
candidates (294 at lambda = 8): the first weight left out is below 2**-53 of the first weight, the rule of exact NG
[cut] and BPM-NG [cut].  For every E3 problem, tau = 0.1 and 0.25 and the given evaluation seeds, one worker runs
Scaled Sub-NG with its E3 schedule twice, without and with the cut (the same candidate stream), and records
  - the objective J8 of both runs at every checkpoint of E3 (every 500 updates);
  - the largest relative gap of J8 between the two runs over the checkpoints, and the gap at the end;
  - the largest absolute difference of the final prototypes, over the largest absolute coordinate.
The parent then compares the run without the cut with the stored E3 trajectory (equal at every checkpoint: the rerun
repeats E3 bitwise).  Criterion (N7 of numba_equivalence.py): relative gap of the final J8 at most 1e-9.

Run from the repository root (untimed):
  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.checks.subcut_e3 [--workers 12] [--seeds 0,1]
      [--e3-run 20261211_204658_e3eval_full]
"""
from __future__ import annotations

from experiments.rev1 import runner  # noqa: I001 - first: sets the thread environment before NumPy

import argparse  # noqa: E402
import json  # noqa: E402

import numpy as np  # noqa: E402

from experiments.rev1 import engine  # noqa: E402
from experiments.rev1 import methods_numba as nb  # noqa: E402
from experiments.rev1.common import REV1, new_run_id, read_jsonl  # noqa: E402

TUNING_RESULTS = REV1 / "tuning" / "results"
RESULTS = REV1 / "checks" / "results"
METHOD = "scale_corrected_subsampled_ng"
OBJECTIVE = "J8"
CRITERION = 1e-9


def pair_unit(unit: dict) -> list[dict]:
    """Scaled Sub-NG without and with the cut on one problem and seed (one tau)."""
    problem = engine.cached_problem(unit["problem"])
    lams = tuple(float(x) for x in unit["lams"])
    spec = unit["trial"]
    length = problem.n_updates if spec.get("updates") is None else int(spec["updates"])
    points = list(unit["checkpoints"]) + list(range(0, length + 1, int(unit["every"])))
    k = nb.ng_cut(float(spec["lam"]))
    cut_spec = dict(spec, method=f"{spec['method']}_topk", top_k=k, label=f"{spec['label']} [cut]")
    full, full_snapshots = engine.run_trial(problem, spec, "numba", points, lams, (length,))
    cut, cut_snapshots = engine.run_trial(problem, cut_spec, "numba", points, lams, (length,))
    out = {"problem": unit["problem"], "problem_name": problem.name, "seed": problem.seed, "label": spec["label"],
           "tau": spec["tau"], "K": k, "updates": length, "schedule": spec["schedule"],
           "implementations": [full["implementation"], cut["implementation"]],
           "candidate_seeds": [full["candidate_seed"], cut["candidate_seed"]],
           "mean_candidates": [full["mean_distance_evaluations"], cut["mean_distance_evaluations"]],
           "diverged": [full["diverged"], cut["diverged"]], "seconds": [full["seconds"], cut["seconds"]]}
    if full["diverged"] or cut["diverged"]:
        return [out]
    t = [row["t"] for row in full["trajectory"]]
    j_full = np.array([row[OBJECTIVE] for row in full["trajectory"]])
    j_cut = np.array([row[OBJECTIVE] for row in cut["trajectory"]])
    gaps = np.abs(j_cut - j_full) / np.abs(j_full)
    final_full, final_cut = full_snapshots[length], cut_snapshots[length]
    out.update({"t": t, "J_full": j_full.tolist(), "J_cut": j_cut.tolist(),
                "max_relative_gap": float(gaps.max()), "final_relative_gap": float(gaps[-1]),
                "max_prototype_difference": float(np.max(np.abs(final_cut - final_full))),
                "prototype_scale": float(np.max(np.abs(final_full))),
                "passed": bool(gaps[-1] <= CRITERION)})
    return [out]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--seeds", default="0,1")
    parser.add_argument("--e3-run", default="20261211_204658_e3eval_full")
    parser.add_argument("--run-id", default=None)
    args = parser.parse_args()
    seeds = {int(s) for s in args.seeds.split(",")}
    e3_dir = TUNING_RESULTS / args.e3_run
    configuration = json.loads((e3_dir / "config.json").read_text(encoding="utf-8"))
    units = []
    for unit in configuration["units"]:
        name, seed = unit["key"].split("/")[1], int(unit["key"].split("/")[2][1:])
        if seed not in seeds:
            continue
        for spec in unit["trials"]:
            if spec["method"] != METHOD:
                continue
            units.append({"key": f"subcut_e3/{name}/s{seed}/tau{spec['tau']:g}",
                          "function": "experiments.rev1.checks.subcut_e3:pair_unit", "engine": "numba",
                          "problem": unit["problem"], "trial": spec, "lams": unit["lams"],
                          "checkpoints": unit["checkpoints"], "every": unit["every"], "cost": unit["cost"]})
    run_id = args.run_id or new_run_id("subcut_e3")
    run_dir = RESULTS / run_id
    counts = runner.run(units, run_dir, args.workers,
                        {"script": "rev1/checks/subcut_e3.py", "run_id": run_id, "e3_run": args.e3_run,
                         "seeds": sorted(seeds), "criterion": f"relative gap of the final {OBJECTIVE} <= {CRITERION}"},
                        before_start=engine.warm_up)
    # the stored E3 trajectories (runs without the cut) against the reruns
    stored = {(row["problem_name"], row["seed"], row["label"]): row for row in read_jsonl(e3_dir / "raw.jsonl")
              if row["method"] == METHOD and row["seed"] in seeds}
    rows = [row for row in read_jsonl(run_dir / "raw.jsonl")]
    lines = [f"# Scaled Sub-NG with the precision cut against without, E3 problems ({run_id})", "",
             f"E3 run: {args.e3_run}; seeds {sorted(seeds)}; criterion: relative gap of the final {OBJECTIVE} <= "
             f"{CRITERION:g}; units done {counts['done']}, failed {counts['failed']}.", "",
             "| problem | seed | tau | K | mean candidates | max rel. gap | final rel. gap | max prototype diff. / "
             "scale | rerun = E3 | passed |", "|---|---|---|---|---|---|---|---|---|---|"]
    for row in sorted(rows, key=lambda r: (r["problem_name"], r["seed"], r["tau"])):
        if "J_full" not in row:
            lines.append(f"| {row['problem_name']} | {row['seed']} | {row['tau']:g} | {row['K']} | | diverged "
                         f"{row['diverged']} | | | | False |")
            continue
        reference = stored.get((row["problem_name"], row["seed"], row["label"]))
        same = None
        if reference is not None:
            old = {point["t"]: point.get(OBJECTIVE) for point in reference["trajectory"]}
            same = all(old.get(t) == j for t, j in zip(row["t"], row["J_full"]))
        lines.append(f"| {row['problem_name']} | {row['seed']} | {row['tau']:g} | {row['K']} | "
                     f"{row['mean_candidates'][0]:.1f} | {row['max_relative_gap']:.2e} | "
                     f"{row['final_relative_gap']:.2e} | "
                     f"{row['max_prototype_difference'] / row['prototype_scale']:.2e} | {same} | {row['passed']} |")
    failed = [row for row in rows if not row.get("passed")]
    lines += ["", f"failures: {len(failed)} of {len(rows)}"]
    text = "\n".join(lines) + "\n"
    (run_dir / "summary.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
