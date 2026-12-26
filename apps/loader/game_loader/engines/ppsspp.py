# SPDX-License-Identifier: GPL-3.0-or-later
"""PSP, with PPSSPP: PPSSPP Manager's own parts (psp_games.py, ppsspp_install.py, ppsspp_ini.py) behind the calls of
base.Engine. PSP games are in Games\\PSP and on PPSSPP's memory stick. They need no BIOS, and most bring a picture."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

from . import ppsspp_ini, ppsspp_install, psp_games
from .base import Engine, EngineError, Game


class Ppsspp(Engine):
    key, system, name = "psp", "PSP", "PPSSPP"
    version, size = ppsspp_install.VERSION, ppsspp_install.SIZE
    games_home = Path("Games") / "PSP"
    saves_note = "They are on PPSSPP's memory stick. They stay when you remove PPSSPP or a game."

    def __init__(self, home: Path | None = None, **more) -> None:
        super().__init__(home or ppsspp_install.emulator_home(), **more)

    @property
    def stick(self) -> Path:
        return ppsspp_install.memstick(self.home)

    def games(self) -> list[Game]:
        return [Game(self.key, game.file, game.title, game.disc_id, game.version)
                for game in psp_games.scan(self.folders(), psp_games.memstick_game(self.stick))]

    def pictures(self, game: Game) -> tuple[bytes | None, bytes | None]:
        found = self._own(game)
        return found.picture("ICON0.PNG"), found.picture("PIC1.PNG")

    @staticmethod
    def _own(game: Game) -> psp_games.Game:
        return psp_games.Game(game.file, game.title, game.code, game.version, game.file.suffix.lower().lstrip("."))

    def program(self) -> Path:
        return ppsspp_install.program(self.home)

    def installed(self) -> str:
        return ppsspp_install.installed(self.home)

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        try:
            return ppsspp_install.install(self.home, progress=progress, say=say)
        except ppsspp_install.EmulatorError as error:
            raise EngineError(str(error)) from error

    def remove(self) -> None:
        ppsspp_install.remove(self.home)

    def running(self) -> bool:
        return ppsspp_install.running(self.home)

    def prepare(self) -> list[str]:
        return ppsspp_ini.prepare(self.home)

    def command(self, game: Game) -> list[str]:
        return [str(self.program()), *ppsspp_install.GAME_ARGS, str(game.file)]

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """A disc image is its file alone. A memory stick game (an EBOOT.PBP) is its own folder, but never a drive, one
        of the game folders or a folder with another game in it."""
        if game.file.suffix.lower() != ".pbp":
            return [game.file], ""
        folder = game.file.parent
        by_hand = f"Delete the files of {game.title} by hand."
        if folder.parent == folder:
            return [], f"{game.title} is not in a folder of its own. {by_hand}"
        for place in [*self.folders(), psp_games.memstick_game(self.stick)]:
            if os.path.normcase(str(place)) == os.path.normcase(str(folder)) or folder in place.parents:
                return [], f"{game.title} is not in a folder of its own. {by_hand}"
        for other in found:
            if other.file != game.file and folder in other.file.parents:
                return [], f"{folder.name} also holds {other.title}. {by_hand}"
        return [folder], ""

    def saves(self) -> list[tuple[str, str]]:
        psp = self.stick / "PSP"
        return [("Saves", str(_count(psp / "SAVEDATA"))), ("Save states", str(_count(psp / "PPSSPP_STATE", ".ppst")))]


def _count(folder: Path, suffix: str = "") -> int:
    """What *folder* holds: its folders, or its files with *suffix* (a save state has a picture beside it)."""
    try:
        return sum(1 for p in folder.iterdir() if (p.suffix.lower() == suffix if suffix else p.is_dir()))
    except OSError:
        return 0
