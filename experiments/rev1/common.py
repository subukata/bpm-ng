"""Shared helpers of the revision experiments (experiments/PLAN.md): run ids, JSONL records, environment.

Entry scripts that time or that must use one thread call single_thread_environment() before NumPy is imported.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

REV1 = Path(__file__).resolve().parent
EXPERIMENTS = REV1.parent
PROJECT = EXPERIMENTS.parent
REPOSITORY = PROJECT  # the public repository: the project is the repository root
SKILL_SCRIPTS = PROJECT / "tools"
THREAD_VARIABLES = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "NUMBA_NUM_THREADS",
)


def single_thread_environment() -> None:
    """One thread for BLAS, OpenMP, MKL, NumExpr and Numba (before NumPy and Numba are imported)."""
    for variable in THREAD_VARIABLES:
        os.environ[variable] = "1"


def skill_scripts_on_path() -> None:
    """winperf.py and fpmode.py (tools/)."""
    if str(SKILL_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SKILL_SCRIPTS))


def new_run_id(tag: str) -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + tag


class JsonlWriter:
    """Appends one JSON object per line and flushes it; the file stays open (appends that reopen a large file are
    slow on Windows)."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self._file = path.open("a", encoding="utf-8")

    def write(self, row: dict[str, Any]) -> None:
        self._file.write(json.dumps(row, ensure_ascii=False, default=_json_default) + "\n")
        self._file.flush()

    def close(self) -> None:
        self._file.close()

    def __enter__(self) -> "JsonlWriter":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:  # a line cut by an interruption: ignored, its unit runs again
                continue
    return rows


def write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default) + "\n", encoding="utf-8")


def environment(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """The environment record of experiments.artifacts.metadata plus Numba, Optuna, the command and the time zone."""
    from experiments.artifacts import metadata  # imports NumPy: call after the thread environment is set

    record = metadata(extra or {})
    env = record["environment"]
    for name in ("numba", "llvmlite", "optuna", "threadpoolctl", "psutil"):
        try:
            module = __import__(name)
            env[name] = getattr(module, "__version__", None)
        except ImportError:
            env[name] = None
    env["thread_environment"] = {name: os.environ.get(name) for name in THREAD_VARIABLES}
    env["command"] = sys.argv
    env["executable"] = sys.executable
    env["timezone"] = datetime.now().astimezone().tzname()
    return record


def _json_default(value: Any) -> Any:
    try:
        import numpy as np

        if isinstance(value, np.integer):
            return int(value)
        if isinstance(value, np.floating):
            return float(value)
        if isinstance(value, np.ndarray):
            return value.tolist()
        if isinstance(value, np.bool_):
            return bool(value)
    except ImportError:
        pass
    return str(value)
