"""Paired intervals and tests of the final values (experiments/PLAN.md, E6).

For each problem and method, the per-seed relative difference to a reference method on the same seed,
d_s = (value_s / reference_s - 1) x 100, of the final NG objective (J8; J<lambda> at another recorded lambda, such as
J24.6659 at lambda_eff in the large-scale run) or the quantization error (qe):
  median     the median of d_s over the paired seeds
  95% CI     the percentile bootstrap interval of that median (10,000 resamples of the seeds, generator seed 0)
  lower      the seeds with a lower value than the reference / the seeds paired
  p          the two-sided Wilcoxon signed-rank test of d_s (scipy.stats.wilcoxon; exact when there are no ties and
             no zeros, otherwise the normal approximation; all-zero differences give p = 1)
  p_holm     p adjusted by Holm's method over all rows of one table (one metric, one reference rule)
References: --reference LABEL (default "Exact NG"), and with --same-tau each Sub-NG and Scaled Sub-NG row is also
compared with BPM-NG at the same tau (a separate table).  Runs are read as in summarize_untimed.paired (a later run
replaces an earlier one for the same problem, method and seed); with --adopted (compare_wide.py's adopted.json) a
method listed there comes from its adopted run only.  When a run holds several initializations or learning-rate
schedules (E10), they are part of the problem.  Uses only saved results.

Run from the repository root:
  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.paired_stats <theme> <run_id> [<run_id> ...]
      [--reference LABEL] [--same-tau] [--adopted PATH] [--name NAME] [--metrics J8 qe ...]
Writes paired_stats_<name>.csv and summary_paired_stats_<name>.md into the last run's directory.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

from experiments.rev1.common import REV1, read_jsonl

METRICS = ("J8", "qe")  # the default; --metrics adds others recorded in "final"
RESAMPLES = 10_000
TAU = re.compile(r"tau=([0-9.]+)")


def problem_key(row: dict, varied: bool) -> str:
    if not varied:
        return row.get("problem_name", "?")
    schedule = row.get("schedule") or {}
    return f"{row.get('problem_name', '?')} [{row.get('init', 'pool')}, {schedule.get('kind', '?')}]"


def finals(theme: str, run_ids: list[str], adopted: dict[str, str], metrics: tuple[str, ...] = METRICS) -> dict:
    """(problem, label) -> metric -> seed -> final value."""
    rows_by_run = {}
    for run in list(run_ids) + sorted(set(adopted.values()) - set(run_ids)):
        rows_by_run[run] = [row for row in read_jsonl(REV1 / theme / "results" / run / "raw.jsonl")
                            if row.get("kind") not in ("trial", "best") and row.get("final")]
    combos = {(row.get("init", "pool"), (row.get("schedule") or {}).get("kind"))
              for rows in rows_by_run.values() for row in rows}  # tuned schedules (E3) share their kind
    varied = len(combos) > 1
    out = defaultdict(lambda: defaultdict(dict))
    for run, rows in rows_by_run.items():
        for row in rows:
            key = (problem_key(row, varied), row["label"])
            chosen = adopted.get(f"{row.get('problem_name', '?')}/{row['label']}")
            if (chosen is not None and chosen != run) or (chosen is None and run not in run_ids):
                continue
            for metric in metrics:
                if metric in row["final"]:
                    out[key][metric][row["seed"]] = float(row["final"][metric])
    return out


def paired(mine: dict[int, float], ref: dict[int, float], rng: np.random.Generator) -> dict | None:
    seeds = sorted(set(mine) & set(ref))
    if not seeds:
        return None
    d = np.array([(mine[s] / ref[s] - 1.0) * 100.0 for s in seeds])
    boot = np.median(d[rng.integers(0, d.size, size=(RESAMPLES, d.size))], axis=1)
    if np.all(d == 0.0):
        p = 1.0
    else:
        p = float(stats.wilcoxon(d, alternative="two-sided").pvalue)
    return dict(n=int(d.size), median=float(np.median(d)), ci_low=float(np.percentile(boot, 2.5)),
                ci_high=float(np.percentile(boot, 97.5)), lower=int(np.sum(d < 0.0)), p=p)


def holm(pvalues: list[float]) -> list[float]:
    order = np.argsort(pvalues)
    adjusted = np.empty(len(pvalues))
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[index]))
        adjusted[index] = running
    return adjusted.tolist()


def table(values: dict, pairs: list[tuple[str, str, str]], metric: str) -> list[dict]:
    rng = np.random.default_rng(0)
    rows = []
    for problem, label, reference in pairs:
        mine, ref = values.get((problem, label), {}).get(metric), values.get((problem, reference), {}).get(metric)
        if not mine or not ref:
            continue
        result = paired(mine, ref, rng)
        if result is not None:
            rows.append(dict(problem=problem, method=label, reference=reference, metric=metric, **result))
    for row, adjusted in zip(rows, holm([row["p"] for row in rows])):
        row["p_holm"] = adjusted
    return rows


def markdown(rows: list[dict], title: str) -> list[str]:
    lines = [f"## {title}", "", "| problem | method | reference | n | median % | 95% CI % | lower | p | p_holm |",
             "|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        lines.append(f"| {row['problem']} | {row['method']} | {row['reference']} | {row['n']} | {row['median']:+.3f} | "
                     f"[{row['ci_low']:+.3f}, {row['ci_high']:+.3f}] | {row['lower']}/{row['n']} | {row['p']:.2g} | "
                     f"{row['p_holm']:.2g} |")
    return lines + [""]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("theme")
    parser.add_argument("run_ids", nargs="+")
    parser.add_argument("--reference", default="Exact NG")
    parser.add_argument("--same-tau", action="store_true")
    parser.add_argument("--adopted", default=None)
    parser.add_argument("--name", default=None)
    parser.add_argument("--metrics", nargs="+", default=list(METRICS))
    args = parser.parse_args()
    metrics = tuple(args.metrics)
    adopted = json.loads(Path(args.adopted).read_text(encoding="utf-8"))["adopted"] if args.adopted else {}
    values = finals(args.theme, args.run_ids, adopted, metrics)
    problems = sorted({problem for problem, _ in values})
    labels = sorted({label for _, label in values})
    tables = {}
    against_reference = [(p, label, args.reference) for p in problems for label in labels if label != args.reference]
    for metric in metrics:
        tables[f"{metric} vs {args.reference}"] = table(values, against_reference, metric)
    if args.same_tau:
        same = []
        for p in problems:
            for label in labels:
                match = TAU.search(label)
                if match and ("Sub-NG" in label):
                    same.append((p, label, f"BPM-NG tau={match.group(1)}"))
        for metric in metrics:
            tables[f"{metric} vs BPM-NG at the same tau"] = table(values, same, metric)
    name = args.name or "_".join(["paired", args.reference.replace(" ", "_").replace("=", "")])
    run_dir = REV1 / args.theme / "results" / args.run_ids[-1]
    all_rows = [dict(row, table=title) for title, rows in tables.items() for row in rows]
    import pandas as pd

    pd.DataFrame(all_rows).to_csv(run_dir / f"paired_stats_{name}.csv", index=False)
    lines = [f"# Paired intervals and tests: {args.theme} {', '.join(args.run_ids)}", "",
             "d_s = (value / reference - 1) x 100 per seed.  median: over the paired seeds; 95% CI: percentile "
             f"bootstrap of the median ({RESAMPLES} resamples, generator seed 0); lower: seeds below the reference; p: "
             "two-sided Wilcoxon signed-rank test; p_holm: Holm over the rows of one table.  J8: final NG objective "
             "at lambda = 8 (J<lambda>: at that lambda); qe: final quantization error.  rev1/paired_stats.py." + (
                 f"  Adopted runs: {args.adopted}." if args.adopted else ""), ""]
    for title, rows in tables.items():
        lines += markdown(rows, title)
    (run_dir / f"summary_paired_stats_{name}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{run_dir / f'summary_paired_stats_{name}.md'}: {len(all_rows)} rows")


if __name__ == "__main__":
    main()
