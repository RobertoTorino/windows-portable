# SPDX-License-Identifier: GPL-3.0-or-later
"""What the window asks of an emulator, the same for every system (owner, 26-12-2026: one app, the emulators' engines
inside it). An engine finds its games, installs its emulator, says what is missing and gives the command that starts a
game. It shows nothing and starts nothing: main_window.py and watch.py do that. Qt-free."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .. import folders


@dataclass(frozen=True)
class Game:
    system: str                         # the engine's key: "psp"
    file: Path                          # what the emulator is given
    title: str
    code: str = ""                      # the disc's own number: ULUS10041
    version: str = ""

    @property
    def key(self) -> str:
        return f"{self.system}:{self.file}"


class EngineError(Exception):
    """An emulator that could not be installed; its text says why."""


class Engine:
    key = ""                            # "psp"
    system = ""                         # as the tabs and the tiles name it: "PSP"
    name = ""                           # the emulator: "PPSSPP"
    version = ""                        # the release this version of the app installs
    size = 0                            # its download, in bytes
    games_home = Path()                 # Games\PSP, in the user's folder
    saves_note = ""                     # where the saves are, for the Saves box
    # For play.run (core), while a game runs: what answers the emulator's own quit question, and what its windows need
    confirm: Callable[[int], int] | None = None
    windows: Callable[[int], str] | None = None

    def __init__(self, home: Path, user_home: Path | None = None,
                 drives: Callable[[], list[Path]] = folders.removable_drives) -> None:
        self.home, self.user_home, self.drives = home, user_home, drives

    def folders(self) -> list[Path]:
        return folders.game_folders(self.games_home, self.user_home, self.drives)

    def games(self) -> list[Game]:
        raise NotImplementedError

    def pictures(self, game: Game) -> tuple[bytes | None, bytes | None]:
        """The game's own icon and background, None for each it does not have."""
        return None, None

    def program(self) -> Path:
        raise NotImplementedError

    def installed(self) -> str:
        """The installed version; "" without one."""
        raise NotImplementedError

    def needs(self) -> str:
        """What the user has to add before a game can start ("BIOS"); "" for nothing. The emulator is not in it: the
        app installs that by itself."""
        return ""

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        """Installs the emulator, or updates it; its version. EngineError says why not."""
        raise NotImplementedError

    def remove(self) -> None:
        """Deletes the emulator's program files. The saves stay."""
        raise NotImplementedError

    def running(self) -> bool:
        raise NotImplementedError

    def prepare(self) -> list[str]:
        """Sets what the app sets in the emulator's settings; what changed. Not while the emulator runs."""
        return []

    def command(self, game: Game) -> list[str]:
        raise NotImplementedError

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """The files of *game* to delete, never a save; with none, why not."""
        raise NotImplementedError

    def saves(self) -> list[tuple[str, str]]:
        """The rows of the Saves box: what is there, and how many."""
        return []
