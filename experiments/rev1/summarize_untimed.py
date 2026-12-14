"""Checks and summaries of the untimed runs (experiments/PLAN.md, section 7: checks after each stage).

  d6 <run-id>                 tuner pre-comparison: best value per tuner seed, medians, the decision by the fixed rule
  reproduce <run-id>          seeds32: seeds 0-7 against the submitted results (to the 16 digits the CSVs keep)
  overview <theme> <run-id>   final NG objective (lambda = 8) per problem and method: median, quartiles, divergences
  paired <theme> <run-id>...  final NG objective relative to exact NG, paired by seed; the runs are merged (same seeds)
Writes <run-dir>/summary_<command>.md (paired: in the last run's directory) and prints it.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -m experiments.rev1.summarize_untimed d6 <run-id>
"""
from __future__ import annotations

import argparse
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.rev1.common import REV1, read_jsonl


def _write(run_dir: Path, name: str, lines: list[str]) -> None:
    text = "\n".join(lines) + "\n"
    (run_dir / f"summary_{name}.md").write_text(text, encoding="utf-8")
    print(text)


def d6(run_id: str) -> None:
    run_dir = REV1 / "tuning" / "results" / run_id
    best = defaultdict(list)
    curves = defaultdict(list)
    for row in read_jsonl(run_dir / "raw.jsonl"):
        if row.get("kind") == "best":
            best[(row["label"], row["tuner"])].append((row["tuner_seed"], row["value"]))
        elif row.get("kind") == "trial":
            curves[(row["label"], row["tuner"], row["tuner_seed"])].append((row["index"], row["value"]))
    lines = [f"# D6 tuner pre-comparison ({run_id})", "",
             "Best validation value (mean final NG objective, lambda = 8) per tuner seed; median over seeds.", "",
             "| method | tuner | seeds | best values | median | best after 20 trials (median) |", "|---|---|---|---|---|---|"]
    medians = {}
    for (label, tuner), values in sorted(best.items()):
        values.sort()
        bests = [v for _, v in values]
        medians[(label, tuner)] = float(np.median(bests))
        at20 = [min(v for i, v in curves[(label, tuner, s)] if i < 20) for s, _ in values]
        lines.append(f"| {label} | {tuner} | {len(bests)} | {', '.join(f'{v:.4f}' for v in bests)} | "
                     f"{medians[(label, tuner)]:.4f} | {np.median(at20):.4f} |")
    labels = sorted({label for label, _ in medians})
    wins = {t: sum(medians.get((label, t), math.inf) < medians.get((label, o), math.inf) for label in labels)
            for t, o in (("optuna", "ubukit"), ("ubukit", "optuna"))}
    adopted = "ubukit" if wins["ubukit"] == len(labels) else "optuna"
    lines += ["", f"Rule (fixed before the run): a tuner is adopted if its median is lower for every method "
              f"({len(labels)}); otherwise Optuna.  Lower medians: optuna {wins['optuna']}, ubukit {wins['ubukit']}. "
              f"Adopted: **{adopted}**."]
    _write(run_dir, "d6", lines)


def reproduce(run_id: str) -> None:
    import pandas as pd

    from experiments.large_scale_learning.run import METHODS as LARGE
    from experiments.online_learning.run import METHODS as ONLINE

    run_dir = REV1 / "seeds32" / "results" / run_id
    rows = read_jsonl(run_dir / "raw.jsonl")
    experiments = REV1.parent
    online = pd.read_csv(experiments / "online_learning" / "results" / "runs_raw.csv", dtype=str)
    large = pd.read_csv(experiments / "large_scale_learning" / "results" / "runs_raw.csv", dtype=str)
    names_online = {(m, None if t is None else float(t)): label for label, m, t in ONLINE}
    names_large = {(m, None if t is None else float(t), float(s)): label for label, m, t, s in LARGE}
    compared = mismatched = 0
    lines = [f"# Reproduction of the submitted results ({run_id})", ""]
    for row in rows:
        if row["seed"] > 7:
            continue
        tau = None if row["tau"] is None else float(row["tau"])
        if row["problem"]["family"] == "online":
            label = names_online.get((row["method"], tau))
            frame = online[(online.dataset == row["problem"]["name"]) & (online.method == label)]
            pairs = (("J8", "final_ng_objective"), ("qe", "final_quantization_error"))
        else:
            label = names_large.get((row["method"], tau, float(row["lam"])))
            frame = large[large.method == label]
            pairs = (("J8", "final_ng_objective"),)
        if label is None:
            continue
        frame = frame[frame.seed == str(row["seed"])]
        for mine, column in pairs:
            compared += 1
            text = frame[column].iloc[0]
            value = row["final"][mine]
            if not (float(f"{value:.16g}") == float(text) or repr(value) == text):
                mismatched += 1
                lines.append(f"- mismatch: seed {row['seed']} {label} {column}: {value!r} vs {text}")
    lines.append(f"Compared {compared} values of seeds 0-7 with the submitted CSVs: {mismatched} mismatches.")
    _write(run_dir, "reproduce", lines)


def overview(theme: str, run_id: str) -> None:
    run_dir = REV1 / theme / "results" / run_id
    groups = defaultdict(list)
    diverged = defaultdict(int)
    for row in read_jsonl(run_dir / "raw.jsonl"):
        if row.get("kind") in ("trial", "best") or "final" not in row:
            continue
        name = row.get("problem_name", "?")
        key = (name, row["label"])
        if row["final"] is None:
            diverged[key] += 1
            continue
        groups[key].append(row["final"].get("J8", math.nan))
    lines = [f"# Overview: {theme} {run_id}", "", "| problem | method | runs | diverged | median J(lambda=8) | q1 | q3 |",
             "|---|---|---|---|---|---|---|"]
    for key in sorted(set(groups) | set(diverged)):
        values = np.array(groups.get(key, []), dtype=float)
        if values.size:
            q1, median, q3 = np.quantile(values, [0.25, 0.5, 0.75])
        else:
            q1 = median = q3 = math.nan
        lines.append(f"| {key[0]} | {key[1]} | {values.size} | {diverged.get(key, 0)} | {median:.6g} | {q1:.6g} | "
                     f"{q3:.6g} |")
    _write(run_dir, f"overview", lines)


def paired(theme: str, run_ids: list[str], reference: str = "Exact NG") -> None:
    values = defaultdict(dict)
    for run_id in run_ids:
        for row in read_jsonl(REV1 / theme / "results" / run_id / "raw.jsonl"):
            if row.get("kind") in ("trial", "best") or not row.get("final"):
                continue
            values[(row.get("problem_name", "?"), row["label"])][row["seed"]] = row["final"]["J8"]
    problems = sorted({problem for problem, _ in values})
    labels = sorted({label for _, label in values}, key=lambda label: (label != reference, label))
    lines = [f"# Paired comparison: {theme} {', '.join(run_ids)}", "",
             f"Median over seeds of (J(lambda=8) / J(lambda=8) of {reference} - 1) x 100, paired by seed; in brackets "
             f"the seeds with a lower value than {reference} / the seeds paired.  Row {reference}: its median.", "",
             "| method | " + " | ".join(problems) + " |", "|---" * (len(problems) + 1) + "|"]
    for label in labels:
        cells = []
        for problem in problems:
            mine, ref = values.get((problem, label)), values.get((problem, reference))
            if not mine or not ref:
                cells.append("")
            elif label == reference:
                cells.append(f"{np.median(list(ref.values())):.6g}")
            else:
                seeds = sorted(set(mine) & set(ref))
                relative = [(mine[s] / ref[s] - 1) * 100 for s in seeds]
                lower = sum(mine[s] < ref[s] for s in seeds)
                cells.append(f"{np.median(relative):+.2f} ({lower}/{len(seeds)})")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    _write(REV1 / theme / "results" / run_ids[-1], "paired", lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("d6", "reproduce", "overview", "paired"))
    parser.add_argument("args", nargs="+")
    args = parser.parse_args()
    if args.command == "d6":
        d6(args.args[0])
    elif args.command == "reproduce":
        reproduce(args.args[0])
    elif args.command == "paired":
        paired(args.args[0], args.args[1:])
    else:
        overview(args.args[0], args.args[1])


if __name__ == "__main__":
    main()
