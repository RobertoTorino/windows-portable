# SPDX-License-Identifier: GPL-3.0-or-later
"""The frame times a game's own benchmark writes, and the frame rates they make."""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass
from pathlib import Path

MIN_FRAMES = 100
STUTTER_FACTOR = 2.0            # a frame over twice the median
HEADER_LINES = 10               # the columns' names are in the first lines or nowhere
COLUMNS = ("Delta (ms)", "Frame time (ms)")     # Shadow of the Tomb Raider's and Cyberpunk 2077's


@dataclass(frozen=True)
class Stats:
    avg: float
    low1: float
    low01: float
    stutter: float              # % of the frames


def _number(text: str) -> float:
    try:
        return float(text)
    except ValueError:
        return 0.0


def read(path: Path) -> list[float]:
    """The time of every frame in ms; [] when the file has none. The first frame's can be 0: it has no frame before it."""
    try:
        with path.open(newline="", encoding="utf-8-sig", errors="replace") as fh:
            rows = [[cell.strip() for cell in row] for row in csv.reader(fh)]
    except (OSError, csv.Error):
        return []
    for n, row in enumerate(rows[:HEADER_LINES]):
        if column := next((name for name in COLUMNS if name in row), None):
            at = row.index(column)
            return [value for r in rows[n + 1:] if len(r) > at and (value := _number(r[at])) > 0]
    return []


def stats(times: list[float]) -> Stats | None:
    """A low is the frame rate of the slowest 1% or 0.1% of the frames. None with too few."""
    if len(times) < MIN_FRAMES:
        return None
    ft = sorted(times)
    median = ft[len(ft) // 2]

    def low(part: int) -> float:
        worst = ft[-max(1, len(ft) // part):]
        return 1000 * len(worst) / sum(worst)
    return Stats(1000 * len(ft) / sum(ft), low(100), low(1000),
                 100 * sum(v > STUTTER_FACTOR * median for v in ft) / len(ft))


def difference(first: list[float], second: list[float]) -> tuple[float, bool] | None:
    """How much the median of *second* differs from the one of *first* in %, and whether the runs of the two do not
    overlap: only then the difference is more than chance. None when one has no runs."""
    if not first or not second or not (before := statistics.median(first)):
        return None
    return 100 * (statistics.median(second) - before) / before, min(first) > max(second) or min(second) > max(first)
