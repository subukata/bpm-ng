"""Night-1 timing of the revision (revision01/PLAN.md, section 2; experiments/PLAN.md, section 6): the driver.

Runs the timing processes one after another (never two at once): for each stage, processes 0, 1, 2, each a new
Python process (child.py) pinned to the same performance core.  Before the first process it records config.json
and env.json in results/<run-id>/; progress goes to progress.log and to stdout.  A (stage, process) unit is
complete when processes.jsonl holds its "done" record; a rerun with --run-id skips complete units and redoes an
interrupted one from its start (rows of an interrupted attempt stay in the raw file and are ignored by
summarize.py, which uses only attempts with a done record).

Usage (from the repository root):
  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.run --scale full
      [--stages n1a,n1c,n1b,n2a,n2c,n2b] [--processes 3] [--processor 8] [--mode flush] [--run-id RUN_ID]
The NumPy per-update stages in the design of n2a and n2b, added after the night-1 run: --stages n1a_batch,n1b_batch
(child.py).
Night 2 (D15; experiments/PLAN.md, section 6): --night 2, stages n2a_cut,n2b_cut,n1a_batch_cut,n1b_batch_cut,n2d,n1d,e7
by default (child.py); the run id then reads night2_<scale>.
Sub-NG and Scaled Sub-NG with the precision cut (2026-12-12, after the E3 time to target): --night 2 --stages
n2a_subcut_warm,n2b_subcut_warm,n1a_batch_subcut,n1b_batch_subcut --run-id <YYYYMMDD_HHMMSS>_subcut_<scale>
(summary: summarize_subcut.py).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime

from experiments.rev1.common import PROJECT, REV1, environment, new_run_id, read_jsonl, write_json

RESULTS = REV1 / "timing" / "results"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scale", choices=("full", "rehearsal", "pilot"), default="full")
    parser.add_argument("--night", type=int, choices=(1, 2), default=1)
    parser.add_argument("--stages", default=None,
                        help="default: n1a,n1c,n1b,n2a,n2c,n2b (night 1); "
                             "n2a_cut,n2b_cut,n1a_batch_cut,n1b_batch_cut,n2d,n1d,e7 (night 2)")
    parser.add_argument("--processes", type=int, default=3)
    parser.add_argument("--processor", type=int, default=8)
    parser.add_argument("--mode", choices=("flush", "default"), default="flush")
    parser.add_argument("--run-id", default=None)
    args = parser.parse_args()
    if args.stages is None:
        args.stages = ("n1a,n1c,n1b,n2a,n2c,n2b" if args.night == 1
                       else "n2a_cut,n2b_cut,n1a_batch_cut,n1b_batch_cut,n2d,n1d,e7")
    run_id = args.run_id or new_run_id(f"night{args.night}_{args.scale}")
    run_dir = RESULTS / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    stages = [stage.strip() for stage in args.stages.split(",") if stage.strip()]
    if not (run_dir / "config.json").exists():
        write_json({"run_id": run_id, "scale": args.scale, "stages": stages, "processes": args.processes,
                    "processor": args.processor, "mode": args.mode,
                    "protocol": "child.py docstring; experiments/PLAN.md section 6; "
                                ".agents/skills/run-numerical-experiments/references/timing.md",
                    "order": "stage-major: every process of a stage before the next stage; one process at a time"},
                   run_dir / "config.json")
        write_json(environment({"script": "rev1/timing/run.py", "run_id": run_id}), run_dir / "env.json")
    log = (run_dir / "progress.log").open("a", encoding="utf-8")

    def say(message: str) -> None:
        line = f"{datetime.now().strftime('%H:%M:%S')} {message}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    units = [(stage, p) for stage in stages for p in range(args.processes)]
    started = time.perf_counter()
    durations: list[float] = []
    for number, (stage, process) in enumerate(units, start=1):
        done = {(row["stage"], row["process"]) for row in read_jsonl(run_dir / "processes.jsonl")
                if row.get("status") == "done"}
        if (stage, process) in done:
            say(f"[{number}/{len(units)}] {stage} p{process}: already done, skipped")
            continue
        say(f"[{number}/{len(units)}] {stage} p{process}: start")
        unit_started = time.perf_counter()
        command = [sys.executable, "-X", "utf8", "-m", "experiments.rev1.timing.child", stage,
                   "--run-dir", str(run_dir), "--process", str(process), "--scale", args.scale,
                   "--processor", str(args.processor), "--mode", args.mode]
        with (run_dir / f"child_{stage}_p{process}.log").open("a", encoding="utf-8") as child_log:
            completed = subprocess.run(command, cwd=PROJECT, stdout=child_log, stderr=subprocess.STDOUT)
        elapsed = time.perf_counter() - unit_started
        durations.append(elapsed)
        if completed.returncode != 0:
            say(f"[{number}/{len(units)}] {stage} p{process}: FAILED (exit {completed.returncode}), see "
                f"child_{stage}_p{process}.log; stopping")
            sys.exit(completed.returncode)
        record = [row for row in read_jsonl(run_dir / "processes.jsonl")
                  if row["stage"] == stage and row["process"] == process and row.get("status") == "done"][-1]
        say(f"[{number}/{len(units)}] {stage} p{process}: done in {elapsed:.0f} s; speed check "
            f"{record['speed_first']['median_us']:.1f} -> {record['speed_last']['median_us']:.1f} us; processor "
            f"{record['speed_first']['processor']} -> {record['processor_after']}; total "
            f"{time.perf_counter() - started:.0f} s")
    say(f"all units done in {time.perf_counter() - started:.0f} s; run directory {run_dir}")
    log.close()
    print(json.dumps({"run_id": run_id, "run_dir": str(run_dir)}))


if __name__ == "__main__":
    main()
