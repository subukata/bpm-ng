"""E7, memory (experiments/PLAN.md, E7): the peak memory of one learning run, each run in a new process (untimed).

The runs are those of the E7 timing (child.py, stage_e7): exact NG and BPM-NG (tau = 0.1), with the precision cut and
with the full ranking, and IPW-ODKM, in Numba and in NumPy, on the large synthetic data (C=2048, d=32) and on
digits70k (C=2048, d=784, seed 0, the data of E2b).  Added 2026-12-12 (E1): the truncation at
K = 15, 25, 49, 73 in Numba and NumPy, and PDE with the truncation in Numba (configurations(), appended).  Every run prepares the data as E7 does, then learns for
--updates updates (the peak is reached in the first updates: the work arrays of an update do not grow with the run),
then evaluates.  Two processes per run:
  traced  tracemalloc from before the data preparation: traced memory after the preparation, the traced peak during
          the learning above it (tracemalloc.reset_peak() after the preparation), and the traced peak during the
          final evaluation above the memory before it (its distance matrix of the evaluation points x C).  NumPy
          reports its array allocations to tracemalloc; allocations inside compiled Numba code are not traced (the
          buffers of methods_numba are allocated in Python, by nb.buffers, and are traced)
  wset    no tracemalloc (its bookkeeping would count): the process working set after the preparation, the peak
          working set after the learning (before the evaluation) and at the end (psutil, Windows: wset and
          peak_wset), and the private bytes
The runs go one after another (one process at a time).  Results: timing/results/<run-id>/raw.jsonl, config.json,
env.json.

Usage (from the repository root):
  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.memory [--updates 2000] [--run-id ID]
  experiments/.venv/Scripts/python.exe -X utf8 -m experiments.rev1.timing.memory --summarize RUN_ID   (summary.md)
"""
from __future__ import annotations

from experiments.rev1.common import single_thread_environment

single_thread_environment()

import argparse  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import tracemalloc  # noqa: E402

import numpy as np  # noqa: E402
import psutil  # noqa: E402

from experiments.rev1.common import PROJECT, REV1, JsonlWriter, environment, new_run_id, read_jsonl, write_json  # noqa: E402

RESULTS = REV1 / "timing" / "results"


def configurations() -> list[dict]:
    """The E7 runs (indices 0-19), then the truncation at the K of E1 and, in Numba, PDE with the truncation (added
    2026-12-12; appended, so the indices of the first run 20261211_165147_e7_memory hold)."""
    from experiments.rev1.suite import TRUNCATION_K

    rows = []
    for data in ("synthetic-large", "digits70k"):
        for engine_name in ("numba", "numpy"):
            for label, method, tau, cut in (("Exact NG [cut]", "ng", None, True), ("Exact NG", "ng", None, False),
                                            ("BPM-NG tau=0.1 [cut]", "bpm", 0.1, True),
                                            ("BPM-NG tau=0.1", "bpm", 0.1, False),
                                            ("IPW-ODKM", "ipw_odkm", None, False)):
                rows.append(dict(data=data, engine=engine_name, label=label, method=method, tau=tau, cut=cut,
                                 top_k=None))
    for data in ("synthetic-large", "digits70k"):
        for engine_name in ("numba", "numpy"):
            for k in TRUNCATION_K:
                rows.append(dict(data=data, engine=engine_name, label=f"Truncated NG K={k}", method="truncated_ng",
                                 tau=None, cut=False, top_k=k))
                if engine_name == "numba":  # PDE is implemented in Numba only
                    rows.append(dict(data=data, engine=engine_name, label=f"PDE truncated NG K={k}",
                                     method="pde_truncated_ng", tau=None, cut=False, top_k=k))
    return rows


def one(index: int, mode: str, updates: int) -> dict:
    """One run in this process (see the module docstring)."""
    from experiments.config import MASTER_SEED
    from experiments.large_scale_learning.run import make_dataset
    from experiments.learning import geometric_schedule, online_step_lean
    from experiments.rev1 import engine, real_data
    from experiments.rev1 import methods_numba as nb
    from experiments.rev1.timing.child import lean_method

    cfg = configurations()[index]
    spec = engine.trial(cfg["method"], tau=cfg["tau"], top_k=cfg.get("top_k"), label=cfg["label"])
    process = psutil.Process()
    record = dict(cfg, mode=mode, updates=updates, wset_start=process.memory_info().wset)
    if cfg["engine"] == "numba":
        nb.compile_all()
    gc.collect()
    record["wset_ready"] = process.memory_info().wset
    if mode == "traced":
        tracemalloc.start()
    if cfg["data"] == "synthetic-large":
        data_seed = MASTER_SEED + 30000
        dataset = make_dataset(data_seed)
        stream, evaluation, pool = np.ascontiguousarray(dataset.stream), dataset.evaluation, dataset.initial_pool
        del dataset
    else:
        data_seed = MASTER_SEED + engine.OFFSETS["real"] + engine.STRIDE * real_data.LARGE.index("digits70k")
        part = real_data.split("digits70k", 0)
        stream = np.ascontiguousarray(part.train[np.random.default_rng(data_seed).permutation(part.train.shape[0])])
        keep = np.sort(np.random.default_rng(data_seed + 2000).choice(part.evaluation.shape[0], size=2048,
                                                                      replace=False))
        evaluation = np.ascontiguousarray(part.evaluation[keep])
        pool = part.train
        del part
    prototypes = np.ascontiguousarray(pool[np.random.default_rng(data_seed + 1000).choice(pool.shape[0], size=2048,
                                                                                         replace=False)])
    rates = np.ascontiguousarray(geometric_schedule(0.08, 0.01, stream.shape[0]))
    gc.collect()
    record.update(data_bytes=int(stream.nbytes + evaluation.nbytes + pool.nbytes), prototype_bytes=int(prototypes.nbytes),
                  dimension=int(stream.shape[1]), wset_prepared=process.memory_info().wset)
    if mode == "traced":
        record["traced_prepared"] = tracemalloc.get_traced_memory()[0]
        tracemalloc.reset_peak()
    # PDE draws no candidates; it takes the stream of the truncation (engine.stream_id does not list it)
    seed = data_seed + 2000 + engine.stream_id("truncated_ng" if spec["method"] == "pde_truncated_ng"
                                               else spec["method"], spec["tau"])
    if cfg["engine"] == "numba":
        q, implementation = engine.numba_parameters(spec, 2048, cut=cfg["cut"])
        buffers = nb.buffers(2048, max(int(q["k"]), 1))
        nb.seed_numba(seed % 2**32)
        nb.learn_segment(prototypes, stream, rates, 0, updates, q["code"], q["p"], q["first"], q["ratio"], q["k"],
                         *buffers)
    else:
        method, top_k = lean_method(spec, cfg["cut"])
        implementation = f"numpy lean {method}" + (f" K={top_k}" if top_k is not None else "")
        rng = np.random.default_rng(seed)
        for t in range(updates):
            online_step_lean(prototypes, stream[t], float(rates[t]), 8.0, method, rng, tau=spec["tau"], top_k=top_k)
    info = process.memory_info()
    record.update(wset_learned=info.wset, peak_wset_learned=info.peak_wset)
    if mode == "traced":
        current, peak = tracemalloc.get_traced_memory()
        record.update(traced_learned=current, traced_learning_extra=peak - record["traced_prepared"])
        tracemalloc.reset_peak()
    metrics = engine.evaluate_fast(evaluation, prototypes, (8.0,))
    info = process.memory_info()
    record.update(implementation=implementation, final_ng_objective=metrics["J8"], evaluation_points=int(
        evaluation.shape[0]), wset_end=info.wset, peak_wset=info.peak_wset, private_bytes=info.private)
    if mode == "traced":
        current, peak = tracemalloc.get_traced_memory()
        record.update(traced_end=current, traced_evaluation_extra=peak - record["traced_learned"])
        tracemalloc.stop()
    return record


def summarize(run_id: str) -> None:
    """summary.md: per run, the peak working set after the learning and at the end (wset processes), the traced peaks
    of the learning and of the evaluation (traced processes), and the sizes of the data and of the prototypes."""
    import pandas as pd

    run_dir = RESULTS / run_id
    rows = read_jsonl(run_dir / "raw.jsonl")
    mib = 2.0 ** 20
    wset = {row["index"]: row for row in rows if row["mode"] == "wset"}
    traced = {row["index"]: row for row in rows if row["mode"] == "traced"}
    table = pd.DataFrame([{
        "data": row["data"], "engine": row["engine"], "label": row["label"],
        "data_MiB": row["data_bytes"] / mib, "prototypes_MiB": row["prototype_bytes"] / mib,
        "working_set_ready_MiB": row["wset_ready"] / mib, "peak_working_set_learning_MiB": row["peak_wset_learned"] / mib,
        "peak_working_set_end_MiB": row["peak_wset"] / mib,
        "traced_learning_extra_KiB": traced[i]["traced_learning_extra"] / 1024 if i in traced else float("nan"),
        "traced_evaluation_extra_MiB": traced[i]["traced_evaluation_extra"] / mib if i in traced else float("nan"),
        "evaluation_points": row["evaluation_points"]} for i, row in sorted(wset.items())])
    table.to_csv(run_dir / "summary.csv", index=False)
    updates = rows[0]["updates"] if rows else None
    lines = [f"# E7 memory {run_id}", "", f"{updates} updates per run, one process per run and mode "
             "(timing/memory.py).  The working set holds the interpreter, NumPy, Numba and the data.", "",
             table.to_markdown(index=False, floatfmt=".2f"), ""]
    (run_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--updates", type=int, default=2000)
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--summarize", default=None, metavar="RUN_ID")
    parser.add_argument("--one", type=int, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--mode", choices=("traced", "wset"), default=None, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.summarize:
        summarize(args.summarize)
        return
    if args.one is not None:
        print(json.dumps(one(args.one, args.mode, args.updates)), flush=True)
        return
    run_id = args.run_id or new_run_id("e7_memory")
    run_dir = RESULTS / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    if not (run_dir / "config.json").exists():
        write_json({"run_id": run_id, "updates": args.updates, "configurations": configurations(),
                    "protocol": "rev1/timing/memory.py docstring; experiments/PLAN.md E7"}, run_dir / "config.json")
        write_json(environment({"script": "rev1/timing/memory.py", "run_id": run_id}), run_dir / "env.json")
    done = {(row["index"], row["mode"]) for row in read_jsonl(run_dir / "raw.jsonl")}
    units = [(i, mode) for i in range(len(configurations())) for mode in ("wset", "traced")]
    started = time.perf_counter()
    with JsonlWriter(run_dir / "raw.jsonl") as writer:
        for number, (i, mode) in enumerate(units, start=1):
            if (i, mode) in done:
                continue
            command = [sys.executable, "-X", "utf8", "-m", "experiments.rev1.timing.memory", "--one", str(i), "--mode",
                       mode, "--updates", str(args.updates)]
            completed = subprocess.run(command, cwd=PROJECT, capture_output=True, text=True)
            if completed.returncode != 0:
                print(completed.stdout[-2000:], completed.stderr[-4000:], flush=True)
                sys.exit(completed.returncode)
            row = json.loads(completed.stdout.strip().splitlines()[-1])
            writer.write({"index": i, **row})
            print(f"[{number}/{len(units)}] {row['data']} {row['engine']} {row['label']} {mode}: peak working set "
                  f"after learning {row['peak_wset_learned'] / 2**20:.0f} MiB, at the end {row['peak_wset'] / 2**20:.0f}"
                  f" MiB" + (f"; traced: learning {row['traced_learning_extra'] / 2**20:.2f} MiB, evaluation "
                             f"{row['traced_evaluation_extra'] / 2**20:.2f} MiB" if mode == "traced" else "")
                  + f" ({time.perf_counter() - started:.0f} s)", flush=True)
    print(json.dumps({"run_id": run_id, "run_dir": str(run_dir)}))


if __name__ == "__main__":
    main()
