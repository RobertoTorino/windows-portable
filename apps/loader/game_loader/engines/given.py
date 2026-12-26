# SPDX-License-Identifier: GPL-3.0-or-later
"""given.json beside an emulator names the files that it took (path and stamp). So a firmware file, an update, an add-on or a
package is given once, and again only when it is replaced."""

from __future__ import annotations

import json
import os
from collections.abc import Callable, Iterable
from pathlib import Path

NAME = "given.json"


def stamp(path: Path) -> str:
    """What tells that a file changed: its size and its time; "" when it cannot be read."""
    try:
        there = path.stat()
    except OSError:
        return ""
    return f"{there.st_size}:{int(there.st_mtime)}"


def _read(home: Path) -> dict[str, str]:
    try:
        data = json.loads((home / NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def not_given(home: Path, paths: Iterable[Path], stamp: Callable[[Path], str] = stamp) -> list[Path]:
    """Which of *paths* the emulator did not get yet, as they are now."""
    known = _read(home)
    return [path for path in paths if known.get(os.path.normcase(str(path))) != stamp(path)]


def remember(home: Path, path: Path, stamp: Callable[[Path], str] = stamp) -> None:
    """*path* was given to the emulator. OSError is the caller's."""
    data = {**_read(home), os.path.normcase(str(path)): stamp(path)}
    (home / NAME).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
