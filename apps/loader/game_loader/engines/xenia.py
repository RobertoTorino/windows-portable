# SPDX-License-Identifier: GPL-3.0-or-later
"""XBOX 360, with Xenia (Xenia Canary): Xenia Manager's own parts behind the calls of base.Engine. XBOX 360 games are in
Games\\XBOX360. A tile shows the title and the system (owner, 26-12-2026). They need no BIOS. Xenia for Windows needs
Microsoft's Visual C++ runtime.

Before a game starts there is a profile that Xenia signs in (xenia_profiles.py): without one a game cannot save. Xenia
tells Discord nothing (xenia_config.py). Every other setting is Xenia's own choice, and what the user set in Xenia Manager
stays."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from . import runtime, x360_games, xenia_config, xenia_install, xenia_profiles
from .base import Engine, Game


class Xenia(Engine):
    key, system, name = "xbox360", "XBOX 360", "Xenia"
    release = xenia_install.RELEASE
    games_home = Path("Games") / "XBOX360"
    needs_help = runtime.HELP
    saves_note = "They are in Xenia's folder. They stay when you remove Xenia or a game."

    def games(self) -> list[Game]:
        return [Game(self.key, game.file, game.title, game.title_id) for game in x360_games.scan(self.folders())]

    def needs(self) -> str:
        return runtime.NAME if runtime.missing(xenia_install.RUNTIME_DLLS) else ""

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        return self.release.install(self.home, progress=progress, say=say)

    def prepare(self) -> list[str]:
        return [*xenia_config.prepare(self.home), *xenia_profiles.prepare(self.home)]

    def command(self, game: Game) -> list[str]:
        return [str(self.program()), *xenia_install.GAME_ARGS, str(game.file)]

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """An unpacked disc (default.xex) is its own folder, but never a drive, one of the game folders or a folder with
        another game in it. A package is its file with its .data folder: its title updates and add-ons stay. Anything else
        is its file."""
        file = game.file
        if file.name.lower() != "default.xex":
            data = file.with_name(file.name + ".data")
            package = file.parent.name.upper() in x360_games.PACKAGE_FOLDERS
            return [file, *([data] if package and data.is_dir() else [])], ""
        return self.own_folder(game, found)

    def saves(self) -> list[tuple[str, str]]:
        profiles = ", ".join(profile.gamertag for profile in xenia_profiles.find(self.home))
        return [("Profile", profiles or "none yet"),
                ("Games with saves", str(xenia_profiles.saved_games(self.home)))]
