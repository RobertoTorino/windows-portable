# SPDX-License-Identifier: GPL-3.0-or-later
"""PS Vita, with Vita3K: Vita3K Manager's own parts behind the calls of base.Engine. PS Vita games are put in Games\\Vita, and
Vita3K plays only what it has installed in its own storage. So a game that waits in Games\\Vita is in the list too, and A
installs it before it starts (add). The firmware comes from Sony: the user puts its two files in Games\\Vita\\Firmware,
and Vita3K gets them with the first game.

A .pkg installs only with its license key (a zRIF). The user copies it, and A takes it from the clipboard. The app keeps
it nowhere."""

from __future__ import annotations

import os
import re
from collections.abc import Callable
from pathlib import Path

from . import runtime, vita3k_config, vita3k_install, vita3k_storage, vita_games
from .base import Engine, EngineError, Game, count

FIRMWARE = "Firmware"
ZRIF = re.compile(r"KO5i[A-Za-z0-9+/=_-]+")


class Vita3k(Engine):
    key, system, name = "vita", "PS Vita", "Vita3K"
    release = vita3k_install.RELEASE
    games_home = Path("Games") / "Vita"
    saves_note = "They are in Vita3K's folder. They stay when you remove Vita3K or a game."
    windows = staticmethod(vita3k_install.minimize_library)

    @property
    def storage(self) -> Path:
        return vita3k_storage.storage(self.home)

    def folders(self) -> list[Path]:
        """The game folders; the Firmware folder in the user's own one is made too."""
        found = super().folders()
        try:
            (found[0] / FIRMWARE).mkdir(exist_ok=True)
        except OSError:
            pass
        return found

    # The games

    def games(self) -> list[Game]:
        """The installed games, and what waits in the game folders. A game that is installed does not wait, and an update,
        an add-on or a package waits until Vita3K took it."""
        there = vita_games.installed(self.storage)
        ids = {game.title_id for game in there}
        waiting = [game for game in vita_games.waiting(self.folders(), FIRMWARE) if game.extra or game.title_id not in ids]
        new = set(vita3k_storage.not_given(self.home, [game.path for game in waiting]))
        there += [game for game in waiting if game.path in new or not (game.extra or self._is_package(game.path))]
        return sorted((self._game(game) for game in there), key=lambda g: (g.title.casefold(), g.code, str(g.file)))

    def _game(self, game: vita_games.Game) -> Game:
        return Game(self.key, game.path, f"{game.title} ({game.extra})" if game.extra else game.title, game.title_id,
                    game.version)

    @staticmethod
    def _is_package(path: Path) -> bool:
        return path.suffix.lower() == vita_games.PACKAGE

    def waits(self, game: Game) -> bool:
        return os.path.normcase(str(game.file.parent)) != os.path.normcase(str(self.storage / "ux0" / "app"))

    def pictures(self, game: Game) -> tuple[bytes | None, bytes | None]:
        return vita_games.picture(game.file, "icon0.png"), vita_games.picture(game.file, "pic0.png")

    # What a game needs

    def _firmware(self) -> list[Path]:
        """The firmware files that Vita3K did not get yet."""
        return vita3k_storage.not_given(self.home, vita3k_storage.firmware_files(self.folders()[0] / FIRMWARE))

    def needs(self) -> str:
        if runtime.missing(vita3k_install.RUNTIME_DLLS):
            return runtime.NAME
        return "firmware" if len(self._firmware()) < len(vita3k_storage.missing(self.home)) else ""

    @property
    def needs_help(self) -> str:
        if runtime.missing(vita3k_install.RUNTIME_DLLS):
            return runtime.HELP
        return "Put Sony's system software and font package in Games\\Vita\\Firmware."

    def takes_key(self, game: Game) -> bool:
        return self.waits(game) and self._is_package(game.file)

    def key_problem(self, game: Game, copied: Callable[[], str]) -> str:
        if not self.takes_key(game) or ZRIF.fullmatch("".join(copied().split())):
            return ""
        return "This package needs its license key (zRIF). Copy the key, which starts with KO5i, then press A again."

    # Vita3K

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        return vita3k_install.install(self.home, progress=progress, say=say)

    def prepare(self) -> list[str]:
        return vita3k_config.prepare(self.home)

    def to_add(self, game: Game) -> bool:
        return self.waits(game) or bool(self._firmware())

    def add(self, game: Game, say: Callable[[str], None], key: str = "") -> Game | None:
        try:
            self.prepare()
            self._add_firmware(say)
            return self._add_game(game, say, "".join(key.split())) if self.waits(game) else game
        except OSError as error:
            raise EngineError(str(error.strerror or error)) from error

    def _add_firmware(self, say: Callable[[str], None]) -> None:
        files = self._firmware()
        for at, path in enumerate(files):
            say(f"Installing the firmware, file {at + 1} of {len(files)}. This takes a minute or two…")
            vita3k_install.run_quiet(self.home, "--firmware", str(path))
            vita3k_storage.remember(self.home, path)
        if gone := vita3k_storage.missing(self.home):
            raise EngineError(f"the firmware's {' and '.join(gone)} did not come out of the files in "
                              f"{self.games_home / FIRMWARE}")

    def _add_game(self, game: Game, say: Callable[[str], None], key: str) -> Game | None:
        say(f"Installing {game.title}…")
        before = vita3k_storage.content(self.home)
        if self._is_package(game.file):
            vita3k_install.run_quiet(self.home, "--pkg", str(game.file), "--zrif", key)
        else:
            vita3k_install.take(self.home, game.file)
        written = vita3k_storage.written(self.home, before)
        own = [folder for folder in written if folder.name == game.code] or written
        if not own:
            raise EngineError("Vita3K did not take the file. It may be damaged" +
                              (", or the license key is another game's" if self._is_package(game.file) else ""))
        vita3k_storage.remember(self.home, game.file)
        if vita_games.extra_of(game.file) in vita_games.EXTRAS.values():        # an update or an add-on starts nothing
            return None
        made = next((found for folder in own if folder.parent.name == "app"
                     and (found := vita_games.read_installed(folder)) is not None), None)
        return self._game(made) if made is not None else None

    def command(self, game: Game) -> list[str]:
        return [str(self.program()), *vita3k_install.GAME_ARGS, game.file.name]

    # What goes

    def leftovers(self, game: Game) -> list[Path]:
        """What of an installed game is still in the game folders. Vita3K does not need it anymore."""
        if self.waits(game) or not game.code:
            return []
        own = [found for found in vita_games.waiting(self.folders(), FIRMWARE) if found.title_id == game.code]
        new = set(vita3k_storage.not_given(self.home, [found.path for found in own]))
        return [found.path for found in own if not (found.extra and found.path in new)]

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """What waits is its file or its folder. An installed game is its folder in Vita3K's storage, with its update, its
        add-ons and what is left of it in the game folders, else it would be in the list again. Never a save."""
        if self.waits(game):
            return [game.file], ""
        more = [self.storage / "ux0" / kind / game.file.name for kind in ("patch", "addcont")]
        return [game.file, *(folder for folder in more if folder.is_dir()), *self.leftovers(game)], ""

    def saves(self) -> list[tuple[str, str]]:
        return [("Games with saves", str(count(self.storage / "ux0" / "user" / "00" / "savedata")))]
