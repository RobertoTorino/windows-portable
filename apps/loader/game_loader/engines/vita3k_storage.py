# SPDX-License-Identifier: GPL-3.0-or-later
"""The PS Vita's storage in Vita3K (portable\\fs), and what the app gave to Vita3K to put there.

The PS Vita's firmware is not ours to give, and most games need it. It comes from Sony in files that are all named
PSP2UPDAT.PUP: the system software (it fills vs0), the font package (sa0) and, optional, the preinstalled apps (pd0). The
user puts them in Games\\Vita\\Firmware. Vita3K counts a part as installed when its folder holds anything.

Vita3K says nothing of a file that it could not use. What it installed shows in its storage. It puts an update of a game
in that game's own folder.

What Vita3K took is remembered (given.py)."""

from __future__ import annotations

import os
from collections.abc import Iterable, Iterator
from pathlib import Path

from . import given
from .vita3k_install import PORTABLE
from .vita_games import stamp

PARTS = (("vs0", "system software"), ("sa0", "font package"))       # what a game needs
CONTENT = ("app", "patch", "addcont")                               # ux0's folders: games, updates, add-ons


def storage(home: Path) -> Path:
    return home / PORTABLE / "fs"


def _filled(folder: Path) -> bool:
    try:
        return any(folder.iterdir())
    except OSError:
        return False


def missing(home: Path) -> list[str]:
    """The parts of the firmware that games need and Vita3K does not have."""
    return [name for folder, name in PARTS if not _filled(storage(home) / folder)]


def firmware_files(folder: Path) -> list[Path]:
    """The .PUP files in *folder* and right below it, the largest first: the system software before the fonts."""
    found = []
    for place in (folder, *_folders(folder)):
        try:
            found += [(path.stat().st_size, path) for path in place.iterdir()
                      if path.suffix.lower() == ".pup" and path.is_file()]
        except OSError:
            continue
    return [path for _size, path in sorted(found, key=lambda f: (-f[0], str(f[1]).casefold()))]


def _folders(folder: Path) -> list[Path]:
    try:
        return sorted(p for p in folder.iterdir() if p.is_dir())
    except OSError:
        return []


def not_given(home: Path, paths: Iterable[Path]) -> list[Path]:
    return given.not_given(home, paths, stamp)


def remember(home: Path, path: Path) -> None:
    given.remember(home, path, stamp)


def content(home: Path) -> dict[Path, frozenset[tuple[str, int, int]]]:
    """The folders of the games, updates and add-ons (ux0\\app\\<title ID> and so on), with their files, sizes and times."""
    return {folder: frozenset(_files(folder)) for kind in CONTENT for folder in _folders(storage(home) / "ux0" / kind)}


def _files(folder: Path) -> Iterator[tuple[str, int, int]]:
    for root, _dirs, files in os.walk(folder):
        for name in files:
            try:
                there = os.stat(os.path.join(root, name))
            except OSError:
                continue
            yield os.path.join(root, name), there.st_size, there.st_mtime_ns


def written(home: Path, before: dict[Path, frozenset[tuple[str, int, int]]]) -> list[Path]:
    """The folders that changed since *before* (content). A file's time alone would not do: Vita3K gives a file the time
    it has in its archive."""
    return [folder for folder, files in content(home).items() if files and files != before.get(folder)]
