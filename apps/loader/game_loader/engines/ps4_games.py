# SPDX-License-Identifier: GPL-3.0-or-later
"""The PS4 games: a folder with eboot.bin and sce_sys\\param.sfo, which has the title, the title ID (CUSA00001) and the
version. It is the format of the PS Vita's param.sfo (vita_games.read_sfo).

An update or a mod is no game: shadPS4 lays it over the game from a folder beside it, named like the game's with -UPDATE,
-patch or -mods. An update says category "gp", and so does a game dumped with its update in it. So a "gp" folder is left
out only when its game is there too. The reading is shadPS4 Manager's (its games.py)."""

from __future__ import annotations

import os
import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from .vita_games import read_sfo

DEPTH = 5                               # as deep as shadPS4 itself looks for a game
OVERLAYS = ("-UPDATE", "-patch", "-mods")
_PREFIX = re.compile(r"^\[PS4\]\s*", re.IGNORECASE)


@dataclass(frozen=True)
class Game:
    eboot: Path
    title: str
    title_id: str = ""
    version: str = ""
    patched: bool = False               # category "gp"

    @property
    def folder(self) -> Path:
        return self.eboot.parent


def sfo_of(folder: Path) -> dict[str, str | int]:
    try:
        return read_sfo((folder / "sce_sys" / "param.sfo").read_bytes())
    except OSError:
        return {}


def version_of(sfo: dict[str, str | int]) -> str:
    return str(sfo.get("APP_VER") or sfo.get("VERSION") or "")


def update_folder(game: Path) -> Path:
    """Where shadPS4 looks for the update of the game in *game*."""
    return game.with_name(f"{game.name}-UPDATE")


def read_game(eboot: Path) -> Game | None:
    """The game in eboot's folder; None for an update or a mod in its own folder, and for an add-on."""
    folder = eboot.parent
    sfo = sfo_of(folder)
    if folder.name.endswith(OVERLAYS) or sfo.get("CATEGORY") == "ac":
        return None
    title = " ".join(str(sfo.get("TITLE") or "").split()) or _PREFIX.sub("", folder.name).strip() or folder.name
    return Game(eboot, title, str(sfo.get("TITLE_ID") or ""), version_of(sfo), str(sfo.get("CATEGORY", "")).startswith("gp"))


def walk(root: Path, wanted: Callable[[str], bool], depth: int = DEPTH) -> Iterator[Path]:
    """The files in *root* and below it with a name (in small letters) that is *wanted*. Never in a folder that starts
    with a dot: a game that is being unpacked is in one."""
    try:
        entries = sorted(os.scandir(root), key=lambda e: e.name.lower())
    except OSError:
        return
    for entry in entries:
        try:
            if entry.is_dir(follow_symlinks=False):
                if depth and not entry.name.startswith(".") and entry.name != "sce_sys":
                    yield from walk(Path(entry.path), wanted, depth - 1)
            elif wanted(entry.name.lower()):
                yield Path(entry.path)
        except OSError:
            continue


def scan(folders: list[Path]) -> list[Game]:
    """The games below *folders*, by title."""
    found = [game for folder in folders for eboot in walk(folder, "eboot.bin".__eq__)
             if (game := read_game(eboot)) is not None]
    whole = {game.title_id for game in found if not game.patched and game.title_id}
    return sorted((game for game in found if not (game.patched and game.title_id in whole)),
                  key=lambda g: (g.title.casefold(), g.title_id, str(g.eboot)))
