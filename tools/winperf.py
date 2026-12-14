"""Conditions of a time measurement on Windows with performance and efficiency cores.

The timing protocol is described in experiments/rev1/timing/child.py.

    no_power_throttling()   opt the process out of power throttling (always the high quality of service)
    pin(processor)          restrict the process to one logical processor
    current_processor()     the logical processor that runs the calling thread
"""
from __future__ import annotations

import ctypes
import sys

if sys.platform == "win32":
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    _kernel32.SetProcessAffinityMask.argtypes = (ctypes.c_void_p, ctypes.c_size_t)
    _kernel32.SetProcessInformation.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong)


class _PowerThrottling(ctypes.Structure):
    _fields_ = (("Version", ctypes.c_ulong), ("ControlMask", ctypes.c_ulong), ("StateMask", ctypes.c_ulong))


def no_power_throttling() -> None:
    """ProcessPowerThrottling with the execution-speed control bit set and the state bit cleared: the process
    keeps the high quality of service whether or not it owns the foreground window."""
    state = _PowerThrottling(1, 0x1, 0x0)                 # version 1, PROCESS_POWER_THROTTLING_EXECUTION_SPEED
    if not _kernel32.SetProcessInformation(_kernel32.GetCurrentProcess(), 4, ctypes.byref(state),
                                           ctypes.sizeof(state)):         # 4 = ProcessPowerThrottling
        raise OSError(ctypes.get_last_error(), "SetProcessInformation failed")


def pin(processor: int) -> None:
    if not _kernel32.SetProcessAffinityMask(_kernel32.GetCurrentProcess(), 1 << processor):
        raise OSError(ctypes.get_last_error(), "SetProcessAffinityMask failed")


def current_processor() -> int:
    return int(_kernel32.GetCurrentProcessorNumber())
