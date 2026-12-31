# SPDX-License-Identifier: GPL-3.0-or-later
"""The processes of a game: found by the name of its program, and ended by force when it hangs."""

from __future__ import annotations

import ctypes
import os

SNAPSHOT, TERMINATE = 0x2, 0x1


class _Entry(ctypes.Structure):                         # PROCESSENTRY32W
    _fields_ = [("size", ctypes.c_ulong), ("usage", ctypes.c_ulong), ("pid", ctypes.c_ulong), ("heap", ctypes.c_size_t),
                ("module", ctypes.c_ulong), ("threads", ctypes.c_ulong), ("parent", ctypes.c_ulong),
                ("priority", ctypes.c_long), ("flags", ctypes.c_ulong), ("name", ctypes.c_wchar * 260)]


def _kernel():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]  # Windows only
    kernel.CreateToolhelp32Snapshot.restype = kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.Process32FirstW.argtypes = kernel.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Entry)]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    return kernel


def _all() -> list[tuple[int, int, str]]:
    """Every process: its number, the number of the one that started it, and its program."""
    kernel = _kernel()
    handle = kernel.CreateToolhelp32Snapshot(SNAPSHOT, 0)
    if handle in (None, ctypes.c_void_p(-1).value):
        return []
    found, entry = [], _Entry()
    entry.size = ctypes.sizeof(entry)
    try:
        more = kernel.Process32FirstW(handle, ctypes.byref(entry))
        while more:
            found.append((entry.pid, entry.parent, entry.name))
            more = kernel.Process32NextW(handle, ctypes.byref(entry))
    finally:
        kernel.CloseHandle(handle)
    return found


def find(program: str) -> list[int]:
    """The numbers of the processes that run *program*, such as SOTTR.exe."""
    return [pid for pid, _parent, name in _all() if name.lower() == program.lower()]


def family(pids: list[int]) -> list[int]:
    """The processes *pids*, and all that they started."""
    listed, found = _all(), list(pids)
    for one in found:                                   # it grows while it is read
        found += [pid for pid, parent, _name in listed if parent == one and pid not in found]
    return found


def end(pids: list[int]) -> None:
    kernel = _kernel()
    for pid in pids:
        if pid != os.getpid() and (handle := kernel.OpenProcess(TERMINATE, False, pid)):
            kernel.TerminateProcess(handle, 1)
            kernel.CloseHandle(handle)
