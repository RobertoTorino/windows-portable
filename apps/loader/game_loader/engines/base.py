# SPDX-License-Identifier: GPL-3.0-or-later
"""What the window asks of an emulator, the same for every system (owner, 26-12-2026: one app, the emulators' engines
inside it). An engine finds its games, installs its emulator, says what is missing and gives the command that starts a
game. It shows nothing and starts nothing: main_window.py and watch.py do that. Qt-free."""

from __future__ import annotations

import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from .. import folders

if TYPE_CHECKING:
    from .release import Release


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
    release: Release                    # what this version of the app installs (release.py)
    games_home = Path()                 # Games\PSP, in the user's folder
    needs_help = ""                     # what the user does about needs(), in a sentence or two
    saves_note = ""                     # where the saves are, for the Saves box
    # For play.run (core), while a game runs: what answers the emulator's own quit question, and what its windows need
    confirm: Callable[[int], int] | None = None
    windows: Callable[[int], str] | None = None

    def __init__(self, home: Path | None = None, user_home: Path | None = None,
                 drives: Callable[[], list[Path]] = folders.removable_drives) -> None:
        self.home, self.user_home, self.drives = home or self.release.default_home(), user_home, drives

    @property
    def version(self) -> str:
        return self.release.version

    def folders(self) -> list[Path]:
        return folders.game_folders(self.games_home, self.user_home, self.drives)

    def games(self) -> list[Game]:
        raise NotImplementedError

    def pictures(self, game: Game) -> tuple[bytes | None, bytes | None]:
        """The game's own icon and background, None for each it does not have."""
        return None, None

    def program(self) -> Path:
        return self.release.program(self.home)

    def installed(self) -> str:
        """The installed version; "" without one, "another build" when the emulator replaced itself."""
        return "another build" if self.release.replaced(self.home) else self.release.installed(self.home)

    def needs(self) -> str:
        """What the user has to add before a game can start ("BIOS"); "" for nothing. The emulator is not in it: the
        app installs that by itself."""
        return ""

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        """Installs the emulator, or updates it; its version. EngineError says why not."""
        raise NotImplementedError

    # An emulator that plays only what it has installed itself (Vita3K, and RPCS3 for packages)

    def waits(self, game: Game) -> bool:
        """Whether the emulator still has to install *game* before it can start it."""
        return False

    def to_add(self, game: Game) -> bool:
        """Whether add() has something to do before *game* can start: the game itself, or the firmware."""
        return False

    def takes_key(self, game: Game) -> bool:
        """Whether add() needs a license key for *game*."""
        return False

    def problem(self, game: Game, copied: Callable[[], str]) -> str:
        """Why *game* cannot start or be installed as it is, and what the user does about it; "" when it can. *copied*: the
        text on the clipboard, where a license key may be."""
        return ""

    def add(self, game: Game, say: Callable[[str], None], key: str = "") -> Game | None:
        """The emulator gets the firmware and *game*, off the window's thread. The game to start then; None for what is
        no game (an update). EngineError says why not."""
        raise NotImplementedError

    def leftovers(self, game: Game) -> list[Path]:
        """The files the emulator installed *game* from, which it does not need anymore."""
        return []

    def remove(self) -> None:
        """Deletes the emulator's program files. The saves stay."""
        self.release.remove(self.home)

    def running(self) -> bool:
        return self.release.running(self.home)

    def prepare(self) -> list[str]:
        """Sets what the app sets in the emulator's settings; what changed. Not while the emulator runs."""
        return []

    def command(self, game: Game) -> list[str]:
        raise NotImplementedError

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """The files of *game* to delete, never a save; with none, why not."""
        raise NotImplementedError

    def own_folder(self, game: Game, found: list[Game], *places: Path) -> tuple[list[Path], str]:
        """The folder of a game that is a folder. Never a drive, one of the game folders (or *places*), or a folder with
        another game in it."""
        folder, by_hand = game.file.parent, f"Delete the files of {game.title} by hand."
        if folder.parent == folder:
            return [], f"{game.title} is not in a folder of its own. {by_hand}"
        for place in [*self.folders(), *places]:
            if os.path.normcase(str(place)) == os.path.normcase(str(folder)) or folder in place.parents:
                return [], f"{game.title} is not in a folder of its own. {by_hand}"
        for other in found:
            if other.file != game.file and folder in other.file.parents:
                return [], f"{folder.name} also holds {other.title}. {by_hand}"
        return [folder], ""

    def saves(self) -> list[tuple[str, str]]:
        """The rows of the Saves box: what is there, and how many."""
        return []


def count(folder: Path, suffix: str = "") -> int:
    """What *folder* holds: its folders, or what ends in *suffix* (a save state has a picture beside it)."""
    try:
        return sum(1 for p in folder.iterdir() if (p.suffix.lower() == suffix if suffix else p.is_dir()))
    except OSError:
        return 0
