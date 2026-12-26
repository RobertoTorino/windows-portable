# SPDX-License-Identifier: GPL-3.0-or-later
"""The PS2's BIOS. PCSX2 cannot start a game without it, and it comes from the user's own console. A dump is a .bin or .rom
file, often with files beside it under the same name (.nvm, .mec, .erom). The user puts it in Games\\PS2\\BIOS, and the app
copies it into PCSX2's bios folder (owner, 30-10-2026: drop it there, the app takes care of it)."""

from __future__ import annotations

import shutil
from collections.abc import Iterable
from pathlib import Path

SUFFIXES = (".bin", ".rom")


def folder(home: Path) -> Path:
    """PCSX2's own bios folder."""
    return home / "bios"


def dumps(place: Path) -> list[Path]:
    try:
        return sorted(p for p in place.iterdir() if p.is_file() and p.suffix.lower() in SUFFIXES)
    except OSError:
        return []


def sync(sources: Iterable[Path], home: Path) -> list[str]:
    """Copies the dumps of the first of *sources* that has any into PCSX2's folder, with the files beside them. Only what
    is new or changed (another size or time); the names copied. OSError is the caller's."""
    source = next((place for place in sources if dumps(place)), None)
    if source is None:
        return []
    stems = {dump.stem.lower() for dump in dumps(source)}
    copied = []
    for item in sorted(p for p in source.iterdir() if p.is_file() and p.stem.lower() in stems):
        target = folder(home) / item.name
        here = item.stat()
        there = target.stat() if target.is_file() else None
        if there and there.st_size == here.st_size and int(there.st_mtime) == int(here.st_mtime):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        copied.append(item.name)
    return copied
