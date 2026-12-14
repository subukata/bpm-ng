"""Floating-point mode of a time measurement: subnormal numbers taken as zero.

The timing protocol is described in experiments/rev1/timing/child.py.

    set_flush(on)   DAZ and FTZ of the SSE control register (C runtime _controlfp) in the calling thread and in
                    the Numba worker threads; returns probe()
    probe()         FTZ and DAZ tested separately, values built and results read as bit patterns (a floating-point
                    comparison can itself apply DAZ), in NumPy (calling thread), OpenBLAS's matrix product and the
                    Numba worker threads:
                        FTZ: 1e-300 * 1e-20, a subnormal result of two normal numbers, gives zero
                        DAZ: 2**-1023 * 2, a subnormal operand with a normal result, gives zero
    check(flags, on) raises unless every part behaves as the mode requires

Windows (ucrtbase) on x86-64 only.  The Numba thread count must be fixed before the first parallel call.
"""
from __future__ import annotations

import ctypes

import numba
import numpy as np
from numba import njit, prange

PROTOCOL = 2
_MCW_DN, _DN_SAVE, _DN_FLUSH = 0x03000000, 0x00000000, 0x01000000       # float.h of the C runtime
_controlfp = ctypes.CDLL("ucrtbase")._controlfp
_controlfp.argtypes = (ctypes.c_uint, ctypes.c_uint)
_controlfp.restype = ctypes.c_uint


@njit(parallel=True)
def _set_in_workers(new, mask, out):
    for i in prange(out.shape[0]):
        out[i] = _controlfp(new, mask)


@njit(parallel=True)
def _product_in_workers(a, b, out):
    for i in prange(out.shape[0]):
        out[i] = a[0] * b[0]


def probe() -> dict:
    subnormal = np.array([1 << 51], dtype=np.uint64).view(np.float64)        # 2**-1023, built from its bits
    cases = (("ftz", np.array([1e-300]), np.array([1e-20])),
             ("daz", subnormal, np.array([2.0])))
    flags = {}
    for name, a, b in cases:
        product = a * b
        workers = np.empty(numba.get_num_threads())
        _product_in_workers(a, b, workers)
        left = np.zeros((64, 64))                    # only the last term of every inner product is nonzero
        right = np.zeros_like(left)
        left.view(np.uint64)[:, -1] = a.view(np.uint64)[0]
        right.view(np.uint64)[-1, :] = b.view(np.uint64)[0]
        blas = left @ right
        flags[f"numpy_{name}"] = bool(np.all(product.view(np.uint64) == 0))
        flags[f"openblas_{name}"] = bool(np.all(blas.view(np.uint64) == 0))
        flags[f"numba_workers_{name}"] = bool(np.all(workers.view(np.uint64) == 0))
    return flags


def set_flush(on: bool) -> dict:
    new = _DN_FLUSH if on else _DN_SAVE
    _controlfp(new, _MCW_DN)
    _set_in_workers(new, _MCW_DN, np.zeros(numba.get_num_threads()))
    return probe()


def check(flags: dict, on: bool) -> None:
    wrong = sorted(name for name, value in flags.items() if value != on)
    if wrong:
        raise SystemExit(f"floating-point mode {'flushed' if on else 'default'} not in effect in: {wrong} ({flags})")


def record(on: bool) -> dict:
    """Sets the mode, checks it in every part and returns the record for invocations.jsonl."""
    flags = set_flush(on)
    check(flags, on)
    return {"flush_subnormals": on, "probe_protocol": PROTOCOL, "probe": flags,
            "numba_threading_layer": numba.threading_layer(), "numba_threads": numba.get_num_threads()}
