# SPDX-License-Identifier: GPL-3.0-or-later
"""Where the games are: one folder per system, Games\\PSP and so on, in the user's folder and on a removable drive that has
one (owner, 30-10-2026: put the games there, no browsing)."""

from __future__ import annotations

import ctypes
import string
import sys
from collections.abc import Callable
from pathlib import Path

DRIVE_REMOVABLE = 2                     # GetDriveTypeW


def removable_drives() -> list[Path]:
    """The removable drives' roots (an SD card, a USB stick); [] off Windows."""
    if sys.platform != "win32":
        return []
    k32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
    mask = k32.GetLogicalDrives()
    found = []
    for n, letter in enumerate(string.ascii_uppercase):
        if mask & (1 << n) and k32.GetDriveTypeW(f"{letter}:\\") == DRIVE_REMOVABLE:
            found.append(Path(f"{letter}:\\"))
    return found


def game_folders(games_home: Path, home: Path | None = None,
                 drives: Callable[[], list[Path]] = removable_drives) -> list[Path]:
    """*games_home* (Games\\PSP) in the user's folder, made when it is missing, then on each removable drive with one."""
    own = (home or Path.home()) / games_home
    try:
        own.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    return [own, *[d / games_home for d in drives() if _is_dir(d / games_home)]]


def _is_dir(place: Path) -> bool:
    """Whether the place is a folder; a removable drive without a card (an empty SD slot keeps its letter) makes
    Windows raise rather than answer, and is no place."""
    try:
        return place.is_dir()
    except OSError:
        return False
