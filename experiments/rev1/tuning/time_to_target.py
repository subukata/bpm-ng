"""E3: the time to reach every target value of the NG objective (experiments/PLAN.md, section 4 and E3).

No target value is chosen: the time is obtained for all of them.  A target
is the fraction f of the reduction that exact NG achieves on the same problem and seed (the same initial prototypes and
inputs):
    J*(f) = J(initial) - f (J(initial) - J(final, exact NG)),   J = the NG objective at lambda = 8.
A run reaches f after U(f) updates, the first checkpoint (every 500 updates, and the last update) with J <= J*(f); not
reached: infinite.  The time is U(f) times the median per-update time of the implementation run in E3 on the problem:
Numba from the warm re-measurement (night2 n2a_warm on the synthetic problem C = 2048, d = 32, lambda = 8; n2b_warm on
the six real data sets), NumPy from the re-measurement after night 1 (n1a_batch, n1b_batch).  Exact NG and BPM-NG were
run with the precision cut (exact NG: truncation at K = 294; BPM-NG: the cut K'), the other methods as in E3 (Scaled
Sub-NG without a cut).  With --subcut RUN_ID (the timing run of Sub-NG and Scaled Sub-NG with the precision cut,
timing/child.py, stages n2a_subcut_warm, n2b_subcut_warm, n1a_batch_subcut, n1b_batch_subcut), Scaled Sub-NG takes the
per-update time of Scaled Sub-NG [cut] from that run: the same learning up to rounding (checks/subcut_e3.py).  Exact
NG at lambda_eff (synthetic problem only, cut K = 907) has no measured per-update time: its curve is given in updates
only.
Runs: RUNS by default (--runs to change them; for the same problem, method and seed a later run replaces an earlier
one), and the adopted tunings of ADOPTED (--adopted; "none": not used): synthetic-large, birch1 and birch2 were tuned
again over a wider range (2026-12-12; tuning/run.py, stage e3tune_wide), and every method there takes the tuning,
first or wide, with the lower validation value (compare_wide.py, adopted.json: "<problem>/<method>" -> the evaluation
run).
Writes results/<run-id>_time_to_target/:
  curves.csv   per problem, method and f on a grid of 0.001 from 0.001 to the largest f reached on the problem: the
               seeds that reach f, and the quartiles over all seeds (infinite when not reached) of U(f) and of the
               times (Numba, NumPy; seconds)
  summary_time_to_target.md   per problem and method, only quantities of the whole curve: the median over the seeds
               of the largest f reached, and the intervals of f over which the median time is below that of exact NG
Run from the repository root:  experiments/.venv312/Scripts/python.exe -X utf8 -m experiments.rev1.tuning.time_to_target
    [--runs RUN,RUN,...] [--subcut RUN_ID]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.rev1.common import read_jsonl

THEME = Path(__file__).resolve().parent
REV1 = THEME.parent
RUNS = ("20261211_204658_e3eval_full", "20261212_133646_e3eval_add_full")
ADOPTED = THEME / "results" / "20261212_150353_e3eval_wide_full" / "adopted.json"
TIMING = REV1 / "timing" / "results"
NUMBA = TIMING / "20261212_115745_night2_full"
NUMPY = TIMING / "20261211_145555_night1_full"
REFERENCE = "Exact NG"
TIMED_AS = {"Exact NG": "Truncated NG K=294", "BPM-NG tau=0.1": "BPM-NG tau=0.1 [cut]",
            "BPM-NG tau=0.25": "BPM-NG tau=0.25 [cut]", "Exact NG lambda_eff": None}
SUBCUT_AS = {"Scaled Sub-NG tau=0.1": "Scaled Sub-NG tau=0.1 [cut]",
             "Scaled Sub-NG tau=0.25": "Scaled Sub-NG tau=0.25 [cut]"}
STEP = 0.001
SYNTHETIC = ("synthetic-large", 2048, 32, 8.0)


def read_times(out: dict, engine_name: str, folder: Path, grid: str, real: str) -> None:
    """Adds (engine, problem, timing label) -> median seconds per update from one run's summaries."""
    table = pd.read_csv(folder / grid)
    name, c, d, lam = SYNTHETIC
    part = table[(table.C == c) & (table.d == d) & (table.lam == lam)]
    out.update({(engine_name, name, row.label): row.median_us * 1e-6 for row in part.itertuples()})
    table = pd.read_csv(folder / real)
    out.update({(engine_name, row.dataset, row.label): row.median_us * 1e-6 for row in table.itertuples()})


def per_update_seconds(subcut: str | None) -> dict[tuple[str, str, str], float]:
    """(engine, problem, timing label) -> median seconds per update; the [cut] rows of Sub-NG and Scaled Sub-NG from
    the run subcut (only those rows: the other configurations keep the night-2 and night-1 times)."""
    out = {}
    read_times(out, "numba", NUMBA, "summary_n2a_warm.csv", "summary_n2b_warm.csv")
    read_times(out, "numpy", NUMPY, "summary_n1a_batch.csv", "summary_n1b_batch.csv")
    if subcut:
        extra = {}
        read_times(extra, "numba", TIMING / subcut, "summary_n2a_subcut_warm.csv", "summary_n2b_subcut_warm.csv")
        read_times(extra, "numpy", TIMING / subcut, "summary_n1a_batch_subcut.csv", "summary_n1b_batch_subcut.csv")
        out.update({key: value for key, value in extra.items() if key[2].endswith("[cut]")
                    and key[2].startswith(("Sub-NG", "Scaled Sub-NG"))})
    return out


def runs(names: tuple[str, ...], adopted: dict[str, str]) -> tuple[dict, dict]:
    """(problem, method) -> seed -> (checkpoint updates, J at lambda = 8), a later run replacing an earlier one for
    the same problem, method and seed, except that a method in adopted ("<problem>/<method>" -> run) comes from its
    run only; and (problem, method) -> the run that holds it (every seed of a method must come from one run)."""
    out, source = defaultdict(dict), defaultdict(dict)
    for run in list(names) + sorted(set(adopted.values()) - set(names)):
        for row in read_jsonl(THEME / "results" / run / "raw.jsonl"):
            key = (row["problem_name"], row["label"])
            chosen = adopted.get(f"{key[0]}/{key[1]}")
            if (chosen is not None and chosen != run) or (chosen is None and run not in names):
                continue
            steps = row["trajectory"]
            out[key][row["seed"]] = (np.array([p["t"] for p in steps], dtype=float),
                                     np.array([p["J8"] for p in steps], dtype=float))
            source[key][row["seed"]] = run
    used = {}
    for key, by_seed in source.items():
        holders = set(by_seed.values())
        assert len(holders) == 1, (key, holders)
        used[key] = holders.pop()
    return out, used


def reached_fraction(objective: np.ndarray, initial: float, exact_final: float) -> np.ndarray:
    """The fraction of the reduction by exact NG reached so far at each checkpoint (running best)."""
    return (initial - np.minimum.accumulate(objective)) / (initial - exact_final)


def updates_to_reach(updates: np.ndarray, fraction: np.ndarray, grid: np.ndarray) -> np.ndarray:
    index = np.searchsorted(fraction, grid, side="left")  # fraction is non-decreasing: first checkpoint with >= f
    out = np.full(grid.size, np.inf)
    inside = index < fraction.size
    out[inside] = updates[index[inside]]
    return out


def quartiles(values: np.ndarray) -> np.ndarray:
    """Quartiles over the seeds (axis 0); a quartile that involves a run not reaching the target is infinite."""
    big = 1e300
    q = np.quantile(np.where(np.isfinite(values), values, big), [0.25, 0.5, 0.75], axis=0)
    return np.where(q >= big / 2, np.inf, q)


def intervals(mask: np.ndarray, grid: np.ndarray) -> str:
    out, start = [], None
    for k, flag in enumerate(mask):
        if flag and start is None:
            start = k
        if start is not None and (not flag or k == mask.size - 1):
            end = k if flag else k - 1
            out.append(f"{grid[start]:.3f}-{grid[end]:.3f}")
            start = None
    return ", ".join(out) if out else "none"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", default=",".join(RUNS), help="E3 evaluation runs, later ones replacing earlier ones")
    parser.add_argument("--subcut", default=None, help="timing run of Sub-NG and Scaled Sub-NG with the precision cut")
    parser.add_argument("--adopted", default=str(ADOPTED), help='adopted.json of compare_wide.py, or "none"')
    args = parser.parse_args()
    names = tuple(name.strip() for name in args.runs.split(",") if name.strip())
    timed_as = {**TIMED_AS, **(SUBCUT_AS if args.subcut else {})}
    run_dir = THEME / "results" / f"{datetime.now():%Y%m%d_%H%M%S}_time_to_target"
    run_dir.mkdir(parents=True)
    timing = per_update_seconds(args.subcut)
    adopted = ({} if args.adopted == "none"
               else json.loads(Path(args.adopted).read_text(encoding="utf-8"))["adopted"])
    data, used = runs(names, adopted)
    problems = sorted({problem for problem, _ in data})
    frames, lines = [], [f"# E3: time to reach every target ({run_dir.name})", "",
                         "f: fraction of the reduction of the NG objective (lambda = 8) achieved by exact NG on the same "
                         "seed.  f reached: median over the seeds of the largest f reached.  Faster than exact NG: the "
                         "intervals of f (grid 0.001) where the median time (Numba) is below that of exact NG, with the "
                         "range of the ratio t(exact NG) / t(method) there.  us/update: Numba, NumPy (microseconds per update).",
                         "", "Per-update times: exact NG and BPM-NG with the precision cut; Scaled Sub-NG "
                         + (f"with the precision cut (timing run {args.subcut})" if args.subcut else
                            "without the cut (every candidate sorted)")
                         + "; the other methods as run in E3.", ""]
    for problem in problems:
        reference = data[(problem, REFERENCE)]
        seeds = sorted(reference)
        fractions = {}
        for (name, method), by_seed in data.items():
            if name != problem:
                continue
            assert sorted(by_seed) == seeds, (problem, method)
            for seed, (updates, objective) in by_seed.items():
                ref_updates, ref_objective = reference[seed]
                assert objective[0] == ref_objective[0], (problem, method, seed)  # the same initial prototypes
                fractions[(method, seed)] = (updates, reached_fraction(objective, ref_objective[0], ref_objective[-1]))
        top = max(f[-1] for _, f in fractions.values())
        grid = np.round(np.arange(STEP, np.ceil(top / STEP) * STEP + STEP / 2, STEP), 3)
        methods = sorted({method for method, _ in fractions}, key=lambda m: (m != REFERENCE, m))
        medians = {}
        sources = sorted({used[key] for key in used if key[0] == problem})
        lines += [f"## {problem}", "", f"Runs: {', '.join(sources)}.", "",
                  "| method | f reached | faster than exact NG (f) | ratio there | us/update |",
                  "|---|---|---|---|---|"]
        for method in methods:
            u = np.array([updates_to_reach(*fractions[(method, seed)], grid) for seed in seeds])
            frame = pd.DataFrame({"problem": problem, "method": method, "f": grid,
                                  "seeds_reached": np.isfinite(u).sum(axis=0)})
            for name, values in (("updates", u),):
                q = quartiles(values)
                frame[[f"{name}_q1", f"{name}_median", f"{name}_q3"]] = q.T
            seconds = {}
            for engine_name in ("numba", "numpy"):
                label = timed_as.get(method, method)
                seconds[engine_name] = timing.get((engine_name, problem, label)) if label else None
                q = quartiles(u * seconds[engine_name]) if seconds[engine_name] else np.full((3, grid.size), np.nan)
                frame[[f"{engine_name}_s_q1", f"{engine_name}_s_median", f"{engine_name}_s_q3"]] = q.T
            frames.append(frame)
            medians[method] = frame.numba_s_median.to_numpy()
            reached = np.median([fractions[(method, seed)][1][-1] for seed in seeds])
            if method == REFERENCE or seconds["numba"] is None:
                faster, ratio = "-", "-"
            else:
                mine, ref = medians[method], medians[REFERENCE]
                mask = np.isfinite(mine) & (mine < ref)
                faster = intervals(mask, grid)
                both = mask & np.isfinite(ref)
                ratio = f"{(ref[both] / mine[both]).min():.2f}-{(ref[both] / mine[both]).max():.2f}" if both.any() \
                    else "-"
            timed = ", ".join(f"{seconds[e] * 1e6:.1f}" if seconds[e] else "not measured" for e in ("numba", "numpy"))
            lines.append(f"| {method} | {reached:.3f} | {faster} | {ratio} | {timed} |")
        lines.append("")
    pd.concat(frames).to_csv(run_dir / "curves.csv", index=False, float_format="%.6g")
    text = "\n".join(lines) + "\n"
    (run_dir / "summary_time_to_target.md").write_text(text, encoding="utf-8")
    (run_dir / "config.json").write_text(json.dumps(
        {"runs": names, "adopted": args.adopted, "used": {f"{problem} / {method}": run for (problem, method), run in sorted(used.items())},
         "numba_timing": NUMBA.name, "numpy_timing": NUMPY.name, "subcut_timing": args.subcut,
         "reference": REFERENCE, "timed_as": timed_as, "grid_step": STEP,
         "note": "every target value (the author, 2026-12-12); no target value is chosen"}, indent=1), encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
