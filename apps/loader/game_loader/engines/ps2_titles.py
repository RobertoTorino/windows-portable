# SPDX-License-Identifier: GPL-3.0-or-later
"""The titles of the PS2's games, from PCSX2's own catalog: resources\\GameIndex.yaml beside pcsx2-qt.exe, every game that
PCSX2 knows by its serial. A PS2 disc has no title. Without PCSX2 a game keeps its file's name.

The file is read line by line, not as YAML (the app has no YAML library): a serial at the start of a line, then its "name:"
and "name-en:", each in double quotes. The English one, which Japanese games have, is preferred."""

from __future__ import annotations

import re
from pathlib import Path

GAME_INDEX = "GameIndex.yaml"

_NAME = re.compile(r'^  (name|name-en):\s*"((?:[^"\\]|\\.)*)"\s*(?:#.*)?$')
_titles: dict[Path, tuple[float, dict[str, str]]] = {}


def path_of(home: Path) -> Path:
    return home / "resources" / GAME_INDEX


def _unquote(text: str) -> str:
    return re.sub(r"\\(.)", r"\1", text)


def read_titles(path: Path) -> dict[str, str]:
    """{serial: title} from a GameIndex.yaml; the English name where a game has one."""
    names: dict[str, dict[str, str]] = {}
    serial = ""
    with path.open(encoding="utf-8", errors="replace") as file:
        for line in file:
            if line[:1] not in ("", " ", "\t", "\n", "#"):
                serial = line.split(":", 1)[0].strip()
                continue
            found = _NAME.match(line.rstrip("\n"))
            if found and serial:
                names.setdefault(serial, {})[found.group(1)] = _unquote(found.group(2)).strip()
    return {serial: n.get("name-en") or n.get("name", "") for serial, n in names.items() if any(n.values())}


def titles(home: Path) -> dict[str, str]:
    """The titles of the PCSX2 in *home*, read once per change of the file; {} without one."""
    path = path_of(home)
    try:
        stamp = path.stat().st_mtime
        kept = _titles.get(path)
        if kept is None or kept[0] != stamp:
            kept = _titles[path] = (stamp, read_titles(path))
    except OSError:
        return {}
    return kept[1]
