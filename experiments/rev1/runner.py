"""Parallel execution of experiment units with records, progress and resumption (experiments/PLAN.md, section 8).

A theme script builds a list of units (dicts with a unique "key", the "function" that runs them as "module:name", an
estimated "cost" and their own fields) and calls run().  Each worker process runs one unit at a time with one thread
(the thread variables are set before NumPy is imported, and the workers inherit them) at below-normal priority, so the
computer stays usable.  Only the parent writes files:
  config.json         the theme's configuration and the unit list (written once, before the workers start)
  env.json            the environment (env_resume_<time>.json on a resumption)
  raw.jsonl           one line per trial record, with its unit key, appended and flushed as units finish
  units.jsonl         one line per finished or failed unit (status, seconds, worker pid; the error if it failed)
  progress.log        the progress lines also printed to standard output
Resumption: run() with the same run directory skips the units recorded as done in units.jsonl; failed units run
again.  A unit's trials are written together with its done line, so an interrupted unit runs again as a whole.
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment

single_thread_environment()  # before NumPy is imported here and in the workers

import argparse  # noqa: E402
import importlib  # noqa: E402
import os  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any, Callable  # noqa: E402

from experiments.rev1.common import JsonlWriter, environment, new_run_id, read_jsonl, write_json  # noqa: E402


def _init_worker() -> None:
    try:
        import psutil

        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001 - priority is a courtesy, not a requirement
        pass


def execute(unit: dict) -> dict:
    started = time.time()
    try:
        module, name = unit["function"].split(":")
        records = getattr(importlib.import_module(module), name)(unit)
        return {"unit": unit["key"], "status": "done", "records": records, "seconds": time.time() - started,
                "pid": os.getpid()}
    except Exception:  # noqa: BLE001 - recorded and reported; the unit runs again on resumption
        return {"unit": unit["key"], "status": "failed", "error": traceback.format_exc(),
                "seconds": time.time() - started, "pid": os.getpid()}


def _clock(seconds: float) -> str:
    seconds = int(max(seconds, 0))
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def run(units: list[dict], run_dir: Path, workers: int, configuration: dict[str, Any],
        before_start: Callable[[], None] | None = None) -> dict[str, int]:
    """Runs the units not yet done in run_dir.  Returns the counts of done and failed units of this call."""
    keys = [u["key"] for u in units]
    if len(set(keys)) != len(keys):
        raise ValueError("unit keys must be unique")
    run_dir.mkdir(parents=True, exist_ok=True)
    resumed = (run_dir / "config.json").exists()
    if not resumed:
        write_json({**configuration, "units": units}, run_dir / "config.json")
        write_json(environment({"workers": workers}), run_dir / "env.json")
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        write_json(environment({"workers": workers, "resumed": True}), run_dir / f"env_resume_{stamp}.json")
    done = {row["unit"] for row in read_jsonl(run_dir / "units.jsonl") if row.get("status") == "done"}
    todo = sorted((u for u in units if u["key"] not in done), key=lambda u: -float(u.get("cost", 1.0)))
    total_cost = sum(float(u.get("cost", 1.0)) for u in todo)
    if before_start is not None:
        before_start()
    counts = {"done": 0, "failed": 0}
    started = time.time()
    finished_cost = 0.0
    with (JsonlWriter(run_dir / "raw.jsonl") as raw, JsonlWriter(run_dir / "units.jsonl") as unit_log,
          (run_dir / "progress.log").open("a", encoding="utf-8") as progress):
        def say(line: str) -> None:
            stamped = f"{datetime.now():%H:%M:%S} {line}"
            print(stamped, flush=True)
            progress.write(stamped + "\n")
            progress.flush()

        say(f"start: {len(todo)} units to run ({len(done)} already done), {workers} workers")
        if not todo:
            return counts
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker) as pool:
            pending = {pool.submit(execute, unit): unit for unit in todo}
            while pending:
                finished, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in finished:
                    unit = pending.pop(future)
                    result = future.result()
                    for record in result.pop("records", []) or []:
                        raw.write({"unit": unit["key"], **record})
                    unit_log.write(result)
                    counts[result["status"]] += 1
                    finished_cost += float(unit.get("cost", 1.0))
                    elapsed = time.time() - started
                    eta = elapsed * (total_cost - finished_cost) / finished_cost if finished_cost > 0 else 0.0
                    say(f"[{counts['done'] + counts['failed']}/{len(todo)}] {result['status']} {unit['key']} "
                        f"({result['seconds']:.1f} s; elapsed {_clock(elapsed)}, eta {_clock(eta)})")
                    if result["status"] == "failed":
                        say(result["error"].strip().splitlines()[-1])
        say(f"end: {counts['done']} done, {counts['failed']} failed, {_clock(time.time() - started)}")
    return counts


def parser(description: str, stages: tuple[str, ...]) -> argparse.ArgumentParser:
    out = argparse.ArgumentParser(description=description)
    out.add_argument("--stage", choices=stages, required=True)
    out.add_argument("--scale", choices=("smoke", "full"), default="full")
    out.add_argument("--workers", type=int, default=4)
    out.add_argument("--run-id", help="resume this run (its directory under the theme's results/)")
    return out


def run_directory(theme_dir: Path, args: argparse.Namespace) -> Path:
    if args.run_id:
        return theme_dir / "results" / args.run_id
    return theme_dir / "results" / new_run_id(f"{args.stage}_{args.scale}")


if __name__ == "__main__":
    sys.exit("run a theme script, e.g. python -m experiments.rev1.tuning.run --stage d6")
