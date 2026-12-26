# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app remembers between two starts, in games.json beside its log: the games it found, so the list is there at
once, and when each was played and for how long. The games' own pictures are files in pictures\\, taken out of the games
once. Qt-free. A file that cannot be read or written costs only the memory: the games are looked for at every start."""

from __future__ import annotations

import hashlib
import json
import os
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

from .engines import Engine, Game

FILE, PICTURES = "games.json", "pictures"


@dataclass
class Entry:
    """A game with its two pictures ("" for none)."""
    game: Game
    icon: str = ""
    background: str = ""


@dataclass
class Played:
    last: float = 0.0                   # time.time() of its last start
    seconds: int = 0                    # in all


@dataclass
class Shelf:
    home: Path
    clock: Callable[[], float] = time.time
    entries: list[Entry] = field(default_factory=list)
    played: dict[str, Played] = field(default_factory=dict)

    def load(self) -> None:
        try:
            data = json.loads((self.home / FILE).read_text(encoding="utf-8"))
            entries = [Entry(Game(g["system"], Path(g["file"]), g["title"], g.get("code", ""), g.get("version", "")),
                             g.get("icon", ""), g.get("background", "")) for g in data["games"]]
            played = {key: Played(float(p["last"]), int(p["seconds"])) for key, p in data["played"].items()}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return
        self.entries, self.played = entries, played

    def save(self) -> None:
        """OSError is the caller's."""
        data = {"games": [{"system": e.game.system, "file": str(e.game.file), "title": e.game.title, "code": e.game.code,
                           "version": e.game.version, "icon": e.icon, "background": e.background} for e in self.entries],
                "played": {key: {"last": p.last, "seconds": p.seconds} for key, p in self.played.items()}}
        self.home.mkdir(parents=True, exist_ok=True)
        work = self.home / f".{FILE}.{os.getpid()}"
        work.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        work.replace(self.home / FILE)

    # What the tabs show

    def of(self, system: str) -> list[Entry]:
        return [entry for entry in self.entries if entry.game.system == system]

    def recent(self) -> list[Entry]:
        """The games that were played and are still there, the last one first."""
        return sorted((e for e in self.entries if self.last(e.game)), key=lambda e: -self.last(e.game))

    def last(self, game: Game) -> float:
        return self.played.get(game.key, Played()).last

    def seconds(self, game: Game) -> int:
        return self.played.get(game.key, Played()).seconds

    # What changes

    def started(self, game: Game) -> None:
        self.played.setdefault(game.key, Played()).last = self.clock()

    def ended(self, game: Game, seconds: int) -> None:
        self.played.setdefault(game.key, Played()).seconds += max(0, seconds)


def look(engines: Iterable[Engine], home: Path) -> list[Entry]:
    """Every engine's games, with their pictures: off the window's thread."""
    return [Entry(game, *_pictures(engine, game, home / PICTURES)) for engine in engines for game in engine.games()]


def _pictures(engine: Engine, game: Game, folder: Path) -> tuple[str, str]:
    """The game's two pictures as files, named after the game's file, its size and its date, so a changed game gets new
    ones; "" for one it does not have or that cannot be kept."""
    try:
        stat = game.file.stat()
    except OSError:
        return "", ""
    name = hashlib.sha1(f"{game.key}|{stat.st_size}|{stat.st_mtime_ns}".encode()).hexdigest()[:20]
    paths = [folder / f"{name}-{part}.png" for part in ("icon", "background")]
    if not any(path.is_file() for path in paths):
        try:
            for path, data in zip(paths, engine.pictures(game)):
                if data:
                    folder.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
        except OSError:
            pass
    icon, background = (str(path) if path.is_file() else "" for path in paths)
    return icon, background


def _noon(moment: float) -> float:
    return time.mktime((*time.localtime(moment)[:3], 12, 0, 0, 0, 0, -1))


def when(then: float, now: float) -> str:
    """"today", "yesterday", "3 days ago" or the date; "" for never."""
    if not then:
        return ""
    days = round((_noon(now) - _noon(then)) / 86400)
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    return f"{days} days ago" if days < 7 else time.strftime("%d/%m/%Y", time.localtime(then))


def duration(seconds: int) -> str:
    """"less than a minute", "12 min", "3 h 5 min"."""
    minutes = seconds // 60
    if not minutes:
        return "less than a minute"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes} min" if hours else f"{minutes} min"
