# SPDX-License-Identifier: GPL-3.0-or-later
"""The PS3 games RPCS3 can start: a folder with PARAM.SFO (its title, its title ID BLUS30443 and its version) and
USRDIR\\EBOOT.BIN. There are two kinds:

* a disc game, copied from its disc: a folder with PS3_DISC.SFB and PS3_GAME\\, which holds the two. RPCS3 does not start
  one without a valid PS3_DISC.SFB (its first four bytes are ".SFB").
* a game installed from a package: a folder in RPCS3's dev_hdd0\\game.

The games are those in dev_hdd0\\game and the disc games in Games\\PS3. The update of a disc game is no game: it is in
dev_hdd0\\game too, in a folder named by the game's ID, with the category "GD" (game data). RPCS3 uses it by itself.

PARAM.SFO is the format of the PS Vita's param.sfo (vita_games.read_sfo). The reading is RPCS3 Manager's (its games.py)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .vita_games import read_sfo

MAX_DEPTH = 5
GAME_DATA = "GD"                        # an update or other game data, not a game


@dataclass(frozen=True)
class Game:
    eboot: Path                         # USRDIR/EBOOT.BIN, what RPCS3 starts
    title: str
    title_id: str = ""
    version: str = ""
    disc: bool = False                  # a disc game (PS3_GAME/ beside PS3_DISC.SFB)

    @property
    def content(self) -> Path:
        """The folder with PARAM.SFO and the game's pictures (PS3_GAME, or the installed game's folder)."""
        return self.eboot.parent.parent

    @property
    def folder(self) -> Path:
        """The game's own folder: the disc's, or the installed game's."""
        return self.content.parent if self.disc else self.content

    @property
    def startable(self) -> bool:
        """False for a disc game without a valid PS3_DISC.SFB, which RPCS3 does not start."""
        if not self.disc:
            return True
        try:
            with (self.folder / "PS3_DISC.SFB").open("rb") as sfb:
                return sfb.read(4) == b".SFB"
        except OSError:
            return False

    def picture(self, name: str) -> bytes | None:
        """One of the game's own pictures: ICON0.PNG (320 x 176) or PIC1.PNG (1920 x 1080)."""
        try:
            return (self.content / name).read_bytes()
        except OSError:
            return None


def read_game(content: Path, disc: bool = False) -> Game | None:
    """The game whose PARAM.SFO and USRDIR are in *content*; None for game data (an update), or without either."""
    eboot = content / "USRDIR" / "EBOOT.BIN"
    try:
        sfo = read_sfo((content / "PARAM.SFO").read_bytes())
    except OSError:
        return None
    if not sfo or sfo.get("CATEGORY") == GAME_DATA or not eboot.is_file():
        return None
    folder = content.parent if disc else content
    title = " ".join(str(sfo.get("TITLE") or "").split()) or folder.name   # PS3 titles may hold line breaks
    return Game(eboot, title, str(sfo.get("TITLE_ID") or ""), str(sfo.get("APP_VER") or sfo.get("VERSION") or ""),
                disc)


def _disc_games(root: Path, depth: int = MAX_DEPTH):
    """The disc games below *root*: folders with PS3_GAME/PARAM.SFO. Not looked into further once found."""
    if (root / "PS3_GAME" / "PARAM.SFO").is_file():
        yield root
        return
    if depth <= 0:
        return
    try:
        entries = sorted(os.scandir(root), key=lambda e: e.name)
    except OSError:
        return
    for entry in entries:
        if entry.is_dir(follow_symlinks=False) and not entry.name.startswith(".") and entry.name != "USRDIR":
            yield from _disc_games(Path(entry.path), depth - 1)


def installed(hdd0_game: Path) -> list[Game]:
    """The games installed in RPCS3's dev_hdd0/game."""
    try:
        folders = sorted(p for p in hdd0_game.iterdir() if p.is_dir())
    except OSError:
        return []
    return [g for g in (read_game(folder) for folder in folders) if g is not None]


def scan(folders: list[Path], hdd0_game: Path) -> list[Game]:
    """The games installed in RPCS3 and the disc games below *folders*, by title."""
    found = installed(hdd0_game)
    for folder in folders:
        found += [g for g in (read_game(d / "PS3_GAME", disc=True) for d in _disc_games(folder)) if g is not None]
    return sorted(found, key=lambda g: (g.title.casefold(), g.title_id, str(g.eboot)))
