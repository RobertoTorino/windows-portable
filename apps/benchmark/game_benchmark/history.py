# SPDX-License-Identifier: GPL-3.0-or-later
"""Every series, a JSON file each in the runs folder: the game, the handheld at the start, how it ended, and its runs. The file is
written after every step, so a series that stopped goes on where it was. The frame times and the readings of a run that
counts are beside it, with the series' name in front of theirs."""

from __future__ import annotations

import json
import os
import statistics
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from bc250_core import applog

from . import frames
from .handheld import MODE, NONE, POWER

RUNS, WARM_UP = 6, 1                    # one warm-up and five that count, on every game (owner, 29-12-2026)
COUNTED = RUNS - WARM_UP
OLDER = 4                               # runs that count in a series of version 0.1.0
RESTARTED = "The handheld restarted" # the outcome of a series that a restart broke off
ALL_DONE = "All runs done"              # the outcome of a whole series
WAITING, RUNNING, DONE, REFUSED, CLOSED, HUNG = "Waiting", "Running", "Done", "Refused", "Closed", "Hung"
NUMBERS = {"avg": "Average", "low1": "1% low", "low01": "0.1% low", "per_watt": "FPS per watt"}


@dataclass
class Run:
    state: str = WAITING
    counts: bool = False
    note: str = ""
    stats: dict[str, float] = field(default_factory=dict)       # avg, and low1, low01 and stutter when the game gives its frames
    values: dict[str, float] = field(default_factory=dict)      # measures.means()

    def number(self, name: str) -> float | None:
        if name == "per_watt":
            watts = self.values.get("Chip power")
            return self.stats["avg"] / watts if watts and "avg" in self.stats else None
        return self.stats.get(name)
    warm: bool = False                  # it warms the game and the handheld up, so it has no number and does not count


@dataclass
class Series:
    id: str
    game: str
    started: float
    ended: float = 0.0
    outcome: str = ""
    busy: bool = False                  # a run goes on, or the app or the handheld stopped in the middle of one
    open: bool = True                   # it can go on
    boot: str = ""
    handheld: dict[str, str] = field(default_factory=dict)
    runs: list[Run] = field(default_factory=list)

    @property
    def counted(self) -> list[Run]:
        return [run for run in self.runs if run.counts]

    @property
    def whole(self) -> int:
        """The runs that count in it when it is whole: four in an older one that has them."""
        return OLDER if self.outcome == ALL_DONE and len(self.counted) == OLDER else COUNTED

    @property
    def left(self) -> int:
        """The runs that count and are still to do."""
        return max(0, self.whole - len(self.counted))

    def places(self) -> list[int | None]:
        """The number of each run, from 1; None for a warm-up. A run that failed gives its number to the one after it."""
        found: list[int | None] = []
        counted = 0
        for run in self.runs:
            found.append(None if run.warm else counted + 1)
            counted += run.counts
        return found

    def numbers(self, name: str) -> list[float]:
        return [value for run in self.counted if (value := run.number(name)) is not None]

    def average(self, name: str) -> float | None:
        found = self.numbers(name)
        return statistics.fmean(found) if found else None

    def value(self, name: str) -> float | None:
        """The average over the runs that count of what the handheld did, such as its power."""
        found = [run.values[name] for run in self.counted if name in run.values]
        return statistics.fmean(found) if found else None

    @property
    def label(self) -> str:
        """What two series are told apart by."""
        return f"{self.handheld.get(MODE, NONE)}, {self.handheld.get(POWER, NONE).lower()}"


def new(game: str, now: float) -> Series:
    return Series(time.strftime("%Y-%m-%d_%H.%M.%S", time.localtime(now)), game, now)


def path(folder: Path, series: Series) -> Path:
    return folder / f"{series.id}.json"


def save(folder: Path, series: Series) -> bool:
    """False when the disk did not take it: the series goes on."""
    target = path(folder, series)
    try:
        folder.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(".new")
        temporary.write_text(json.dumps(asdict(series), indent=1), encoding="utf-8")
        os.replace(temporary, target)
    except OSError as error:
        applog.once(f"The series could not be saved: {error}")
        return False
    return True


def _read(file: Path) -> Series | None:
    try:
        found = json.loads(file.read_text(encoding="utf-8"))
        runs = [Run(**run) for run in found.pop("runs")]
        for place, run in enumerate(runs):              # version 0.1.0 said it in the note only
            run.warm = run.warm or not run.counts and (place == 0 or run.note.startswith("Warm-up"))
        series = Series(**found, runs=runs)
        return series if series.id == file.stem and isinstance(series.handheld, dict) else None
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def load(folder: Path) -> list[Series]:
    """The newest first. A file that is not ours, or broken, is left out."""
    try:
        files = sorted(folder.glob("*.json"), reverse=True)
    except OSError:
        return []
    return [series for file in files if (series := _read(file))]


def delete(folder: Path, series: Series) -> None:
    """The series, its frame times and its readings."""
    for file in [path(folder, series), *folder.glob(f"{series.id}-*")]:
        file.unlink(missing_ok=True)


def saved_at(folder: Path, series: Series) -> float:
    """When its last step was."""
    try:
        return path(folder, series).stat().st_mtime
    except OSError:
        return series.started


def to_go_on(found: list[Series], game: str) -> Series | None:
    """The newest series of *game*, when it stopped before its end."""
    newest = next((series for series in found if series.game == game), None)
    return newest if newest and newest.open and newest.left else None


def stopped(folder: Path, found: list[Series], boot: str) -> Series | None:
    """The series that was busy when the app or the handheld stopped: its run is marked, so it can go on."""
    broken = None
    for series in found:
        if not series.busy:
            continue
        why = RESTARTED if series.boot != boot else "The app closed"
        for run in series.runs:
            if run.state in (RUNNING, WAITING):
                run.state, run.note = HUNG, why
        series.busy, series.outcome = False, why
        save(folder, series)
        broken = broken or series
    return broken


def differences(first: Series, second: Series) -> dict[str, tuple[float, bool]]:
    """For each number both have: how much the second differs in %, and whether that is more than chance."""
    return {name: found for name in NUMBERS if (found := frames.difference(first.numbers(name), second.numbers(name)))}
