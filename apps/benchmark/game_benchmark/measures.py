# SPDX-License-Identifier: GPL-3.0-or-later
"""What the handheld does during a run, read by the app itself once a second, so no other program runs beside the game. The
load, the temperatures and the power come from AMD's driver, and the rest from Windows. A handheld without that driver gives
no power and no temperature of the processor."""

from __future__ import annotations

import csv
import ctypes
from collections.abc import Callable
from pathlib import Path

from bc250_core import chip, power

from .handheld import NONE

COLUMNS = {"GPU load": "%", "GPU temp": "°C", "CPU load": "%", "CPU temp": "°C", "Chip power": "W", "RAM": "GB", "Battery": "%"}
AT_WORK = 50                                        # % of GPU load
Sample = tuple[float | None, ...]                   # the time, then COLUMNS' values


class _Memory(ctypes.Structure):                    # MEMORYSTATUSEX
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                ("free", ctypes.c_ulonglong), ("rest", ctypes.c_ulonglong * 5)]


def used_memory() -> float | None:
    """The memory in use, in GB."""
    state = _Memory()
    state.length = ctypes.sizeof(state)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(state)):  # type: ignore[attr-defined]
        return None
    return (state.total - state.free) / 2**30


class Reader:
    """One run's readings, opened for it and closed after it. Tests pass their own sources."""

    def __init__(self, sensors: Callable[[], chip.Temperatures] = chip.Temperatures, load=chip.CpuLoad,
                 memory: Callable[[], float | None] = used_memory,
                 battery: Callable[[], tuple[int, bool] | None] = power.battery) -> None:
        self.chip, self.load, self.memory, self.battery = sensors(), load(), memory, battery

    def read(self, time: float) -> Sample:
        cpu, gpu = self.chip.read()
        return (time, self.chip.gpu_load(), gpu, self.load.read(), cpu, self.chip.watts(), self.memory(), (self.battery() or [None])[0])

    def close(self) -> None:
        self.chip.close()


def during(samples: list[Sample], end: float, seconds: float) -> list[Sample]:
    """The readings of the benchmark itself, its last *seconds* up to *end*, without the loading before it; all of them
    when none is in it."""
    return [sample for sample in samples if end - seconds <= sample[0] <= end] or samples


def busy(samples: list[Sample]) -> list[Sample]:
    """The readings from the first to the last one with the GPU at work, without the loading around them; all of them when
    the GPU never was, or does not say."""
    at_work = [n for n, sample in enumerate(samples) if (sample[1] or 0) >= AT_WORK]
    return samples[at_work[0]:at_work[-1] + 1] if at_work else samples


def means(samples: list[Sample]) -> dict[str, float]:
    """The mean of each value over the run, without the ones the handheld does not give. The battery's is what the run left."""
    found = {}
    for column, name in enumerate(COLUMNS, 1):
        if values := [row[column] for row in samples if row[column] is not None]:
            found[name] = values[-1] if name == "Battery" else sum(values) / len(values)
    return found


def text(values: dict[str, float], name: str) -> str:
    return f"{values[name]:.{1 if name == 'RAM' else 0}f} {COLUMNS[name]}" if name in values else NONE


def write(path: Path, samples: list[Sample]) -> None:
    """Every reading of a run, its loading too, beside its frame times."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        rows = csv.writer(fh)
        rows.writerow(["Time (s)", *(f"{name} ({unit})" for name, unit in COLUMNS.items())])
        rows.writerows([f"{row[0]:.1f}", *("" if value is None else round(value, 2) for value in row[1:])] for row in samples)
