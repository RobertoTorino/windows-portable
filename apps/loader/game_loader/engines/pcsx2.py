# SPDX-License-Identifier: GPL-3.0-or-later
"""PS2, with PCSX2: PCSX2 Manager's own parts behind the calls of base.Engine. PS2 games are in Games\\PS2. They bring no
picture, so a tile shows the title and the system (owner, 26-12-2026). PCSX2 needs the console's BIOS."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from . import pcsx2_bios, pcsx2_ini, pcsx2_install, ps2_games, ps2_titles
from .base import Engine, Game, count

BIOS = "BIOS"


class Pcsx2(Engine):
    key, system, name = "ps2", "PS2", "PCSX2"
    release = pcsx2_install.RELEASE
    games_home = Path("Games") / "PS2"
    needs_help = "Put the BIOS of your own PS2 in Games\\PS2\\BIOS in your user folder."
    saves_note = "They are in PCSX2's folder. They stay when you remove PCSX2 or a game."

    def folders(self) -> list[Path]:
        """The game folders; the BIOS folder in the user's own one is made too."""
        found = super().folders()
        try:
            (found[0] / BIOS).mkdir(exist_ok=True)
        except OSError:
            pass
        return found

    def games(self) -> list[Game]:
        return [Game(self.key, game.file, game.title, game.serial, game.version)
                for game in ps2_games.scan(self.folders(), ps2_titles.titles(self.home))]

    def _bios_places(self) -> list[Path]:
        return [place / BIOS for place in self.folders()]

    def needs(self) -> str:
        places = [*self._bios_places(), pcsx2_bios.folder(self.home)]
        return "" if any(pcsx2_bios.dumps(place) for place in places) else BIOS

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        return pcsx2_install.install(self.home, progress=progress, say=say)

    def remove(self) -> None:
        pcsx2_install.remove(self.home)

    def prepare(self) -> list[str]:
        copied = pcsx2_bios.sync(self._bios_places(), self.home)
        return [*(f"{name} copied" for name in copied), *pcsx2_ini.prepare(self.home)]

    def command(self, game: Game) -> list[str]:
        return [str(self.program()), *pcsx2_install.GAME_ARGS, "--", str(game.file)]

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        return [game.file], ""

    def saves(self) -> list[tuple[str, str]]:
        return [("Memory cards", str(count(self.home / "memcards", ".ps2"))),
                ("Save states", str(count(self.home / "sstates", ".p2s")))]
