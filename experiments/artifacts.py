"""Small helpers for persistent experiment artifacts."""

from __future__ import annotations

from datetime import datetime, timezone
import gc
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from typing import Any

import matplotlib
import numpy as np
import pandas as pd
import psutil
import scipy
import sklearn
from threadpoolctl import threadpool_info


ROOT = Path(__file__).resolve().parent
REPOSITORY = ROOT.parent
THREAD_ENVIRONMENT_VARIABLES = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)


def experiment_dir(name: str) -> Path:
    path = ROOT / name / "results"
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_frame(rows: list[dict[str, Any]], path: Path) -> pd.DataFrame:
    frame = pd.DataFrame.from_records(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return frame


def git_state() -> dict[str, Any]:
    def run(*args: str) -> str:
        return subprocess.run(
            ["git", *args],
            cwd=REPOSITORY,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    try:
        return {
            "commit": run("rev-parse", "HEAD"),
            "dirty": bool(run("status", "--porcelain")),
        }
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def cpu_brand() -> str:
    """Return the processor product name when the platform exposes it."""
    if sys.platform == "win32":
        try:
            import winreg

            key_path = (
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
            )
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
                value, _ = winreg.QueryValueEx(key, "ProcessorNameString")
            return str(value).strip()
        except (ImportError, OSError):
            pass
    return platform.processor()


def numerical_libraries() -> list[dict[str, Any]]:
    """Record active BLAS/OpenMP libraries without machine-local paths."""
    np.dot(np.ones((1, 1)), np.ones((1, 1)))
    fields = (
        "user_api",
        "internal_api",
        "num_threads",
        "version",
        "threading_layer",
        "architecture",
    )
    return [
        {field: entry.get(field) for field in fields if entry.get(field) is not None}
        for entry in threadpool_info()
    ]


def metadata(configuration: dict[str, Any]) -> dict[str, Any]:
    return {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "configuration": configuration,
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "processor": platform.processor(),
            "cpu_brand": cpu_brand(),
            "machine": platform.machine(),
            "physical_cpu_cores": psutil.cpu_count(logical=False),
            "logical_cpu_cores": psutil.cpu_count(logical=True),
            "memory_gib": psutil.virtual_memory().total / 2**30,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit_learn": sklearn.__version__,
            "matplotlib": matplotlib.__version__,
            "threadpools": numerical_libraries(),
            "thread_environment": {
                name: os.environ.get(name)
                for name in THREAD_ENVIRONMENT_VARIABLES
            },
            "python_gc_enabled": gc.isenabled(),
        },
        "git": git_state(),
    }


def save_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
