"""E3 tuned again over a wider range on synthetic-large, birch1 and birch2 (2026-12-12; tuning/run.py, stages
e3tune_wide and e3eval_wide; experiments/PLAN.md, section 10) against the first tuning (eta0 in [1e-3, 2], ratio in
[1e-3, 1]).

Per problem and method:
  - the tuned eta0 and ratio = eta_end / eta0 of both tunings, and whether each lies near an end of its range (within a
    factor of 1.5 of the bound; ratio = 1, the constant rate, is a natural end and only shown);
  - the best validation value (mean final NG objective at lambda = 8 over the validation seeds 5000, 5001) of both;
  - the final NG objective of the evaluation (32 seeds): the median of both runs, the median over the seeds of the
    paired relative change wide / first - 1, and the paired median relative to exact NG within each run;
  - the adopted tuning: the one with the lower validation value (both searches together are one tuning of 80 trials
    selected by the validation objective alone, the same for every method), and the paired median relative to exact
    NG with every method at its adopted tuning (the same problems, seeds and candidate streams in both runs).
Writes summary_wide.md and adopted.json ("<problem>/<method>" -> the evaluation run of the adopted tuning) into the
wide evaluation run directory and prints the summary.
Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.tuning.compare_wide
"""
from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.rev1.common import read_jsonl

RESULTS = Path(__file__).resolve().parent / "results"
FIRST_TUNE = ("20261211_163113_e3tune_full", "20261212_131417_e3tune_add_full")
FIRST_EVAL = ("20261211_204658_e3eval_full", "20261212_133646_e3eval_add_full")
WIDE_TUNE = "20261212_145551_e3tune_wide_full"
WIDE_EVAL = "20261212_150353_e3eval_wide_full"
PROBLEMS = ("synthetic-large", "birch1", "birch2")
FIRST_RANGE = {"eta0": (1e-3, 2.0), "ratio": (1e-3, 1.0)}
NEAR = 1.5
REFERENCE = "Exact NG"


def best_rows(runs: tuple[str, ...]) -> dict[tuple[str, str], dict]:
    out = {}
    for run in runs:
        for row in read_jsonl(RESULTS / run / "raw.jsonl"):
            if row.get("kind") == "best":
                out[(row["unit"].split("/")[1], row["label"])] = row
    return out


def finals(runs: tuple[str, ...]) -> dict[tuple[str, str], dict[int, float]]:
    out = defaultdict(dict)
    for run in runs:
        for row in read_jsonl(RESULTS / run / "raw.jsonl"):
            if row["problem_name"] in PROBLEMS:
                out[(row["problem_name"], row["label"])][row["seed"]] = (
                    math.inf if row["diverged"] else row["final"]["J8"])
    return out


def end_flag(value: float, low: float, high: float, name: str) -> str:
    if value <= low * NEAR:
        return "low end"
    if value >= high / NEAR:
        return "constant rate" if name == "ratio" and high == 1.0 else "high end"
    return ""


def paired_median(a: dict[int, float], b: dict[int, float]) -> float:
    seeds = sorted(set(a) & set(b))
    return float(np.median([a[s] / b[s] - 1.0 for s in seeds]))


_HELD: dict[str, set[tuple[str, str]]] = {}


def eval_run(problem: str, label: str) -> str:
    """The first evaluation run holding a method (the add run holds BPM-NG tau = 0.25 on the real data)."""
    for run in FIRST_EVAL:
        if run not in _HELD:
            _HELD[run] = {(row["problem_name"], row["label"]) for row in read_jsonl(RESULTS / run / "raw.jsonl")}
        if (problem, label) in _HELD[run]:
            return run
    raise KeyError((problem, label))


def main() -> None:
    import json

    first, wide = best_rows(FIRST_TUNE), best_rows((WIDE_TUNE,))
    first_final, wide_final = finals(FIRST_EVAL), finals((WIDE_EVAL,))
    adopted, adopted_final = {}, {}
    for (problem, label), b in wide.items():
        a = first.get((problem, label))
        use_wide = a is None or b["value"] < a["value"]
        adopted[f"{problem}/{label}"] = WIDE_EVAL if use_wide else eval_run(problem, label)
        adopted_final[(problem, label)] = (wide_final if use_wide else first_final).get((problem, label), {})
    lines = [f"# E3 tuned again over a wider range ({WIDE_TUNE}, {WIDE_EVAL})", "",
             "First tuning: eta0 in [1e-3, 2], ratio in [1e-3, 1]; wide: eta0 in [1e-4, 10], ratio in [1e-4, 1] "
             f"(log-uniform, Optuna TPE, 40 trials, tuner seed 0, validation seeds 5000, 5001).  End: within a factor "
             f"of {NEAR:g} of a bound.  Validation: best mean final J8 over the validation seeds.  Final: J8 after "
             "learning, 32 evaluation seeds (median); change: median over the seeds of wide / first - 1; vs exact NG: "
             "paired median within the run.", ""]
    for problem in PROBLEMS:
        lines += [f"## {problem}", "",
                  "| method | eta0 first | eta0 wide | ratio first | ratio wide | validation first | validation wide "
                  "| final first | final wide | change | vs exact NG first | vs exact NG wide | adopted "
                  "| vs exact NG adopted |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        labels = [label for (name, label) in wide if name == problem]
        labels.sort(key=lambda label: (label != REFERENCE, label))
        for label in labels:
            a, b = first.get((problem, label)), wide[(problem, label)]
            low, high = b["search_space"]["low"], b["search_space"]["high"]
            cells = [label]
            for key in ("eta0", "ratio"):
                for row, (lo, hi) in ((a, FIRST_RANGE[key]), (b, (low[key], high[key]))):
                    if row is None:
                        cells.append("-")
                        continue
                    flag = end_flag(row[key], lo, hi, key)
                    cells.append(f"{row[key]:.4g}" + (f" ({flag})" if flag else ""))
            cells +=[f"{a['value']:.6g}" if a else "-", f"{b['value']:.6g}"]
            fa, fb = first_final.get((problem, label), {}), wide_final.get((problem, label), {})
            cells += [f"{np.median(list(fa.values())):.6g}" if fa else "-",
                      f"{np.median(list(fb.values())):.6g}" if fb else "-",
                      f"{100 * paired_median(fb, fa):+.2f}%" if fa and fb else "-"]
            for runs_final in (first_final, wide_final):
                mine, ref = runs_final.get((problem, label), {}), runs_final.get((problem, REFERENCE), {})
                cells.append("-" if label == REFERENCE or not mine or not ref
                             else f"{100 * paired_median(mine, ref):+.2f}%")
            cells.append("wide" if adopted[f"{problem}/{label}"] == WIDE_EVAL else "first")
            mine, ref = adopted_final[(problem, label)], adopted_final[(problem, REFERENCE)]
            cells.append("-" if label == REFERENCE or not mine or not ref
                         else f"{100 * paired_median(mine, ref):+.2f}%")
            lines.append("| " + " | ".join(cells) + " |")
        diverged = {label: sum(math.isinf(v) for v in wide_final.get((problem, label), {}).values())
                    for label in labels}
        lines += ["", f"Diverged runs (wide): {sum(diverged.values())} "
                  + (str({k: v for k, v in diverged.items() if v}) if any(diverged.values()) else ""), ""]
    text = "\n".join(lines) + "\n"
    (RESULTS / WIDE_EVAL / "summary_wide.md").write_text(text, encoding="utf-8")
    (RESULTS / WIDE_EVAL / "adopted.json").write_text(json.dumps(
        {"rule": "per method, the tuning (first or wide) with the lower validation value", "adopted": adopted},
        indent=1), encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
