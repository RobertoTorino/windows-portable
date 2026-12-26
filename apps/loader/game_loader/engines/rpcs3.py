# SPDX-License-Identifier: GPL-3.0-or-later
"""PS3, with RPCS3: RPCS3 Manager's own parts behind the calls of base.Engine. PS3 games are in Games\\PS3: a disc game as the
folder that was copied from its disc, or a package (.pkg) with its license (.rap). A disc game plays from its folder. RPCS3
installs a package in its own storage first, so A does that before the game starts (add).

The firmware comes from Sony: the user puts it in Games\\PS3\\Firmware. RPCS3 gets it, and every new license, with the next
game."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

from . import given, ps3_games, ps3_packages, rpcs3_config, rpcs3_install, runtime
from .base import Engine, EngineError, Game, count

FIRMWARE = "Firmware"


class Rpcs3(Engine):
    key, system, name = "ps3", "PS3", "RPCS3"
    release = rpcs3_install.RELEASE
    games_home = Path("Games") / "PS3"
    saves_note = "They are in RPCS3's folder. They stay when you remove RPCS3 or a game."

    @property
    def hdd0(self) -> Path:
        return self.home / "dev_hdd0"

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
        """The games that can start, and the packages that wait. A game's package waits until the game is installed. An
        update or an add-on waits until RPCS3 took it."""
        own = ps3_games.scan(self.folders(), self.hdd0 / "game")
        names = {game.title_id: game.title for game in own}
        there = [Game(self.key, game.eboot, game.title, game.title_id, game.version.removeprefix("0")) for game in own]
        for package in self._waiting(set(names)):
            title = names.get(package.title_id, package.path.stem)
            there.append(Game(self.key, package.path, f"{title} ({package.extra})" if package.extra else title,
                              package.title_id))
        return sorted(there, key=lambda g: (g.title.casefold(), g.code, str(g.file)))

    def _waiting(self, there: set[str]) -> list[ps3_packages.Package]:
        packages, _licenses = ps3_packages.found(self.folders())
        new = set(given.not_given(self.home, [package.path for package in packages]))
        return [package for package in packages
                if package.path in new or not package.extra and package.title_id not in there]

    def waits(self, game: Game) -> bool:
        return game.file.suffix.lower() == ps3_packages.PACKAGE

    def _own(self, game: Game) -> ps3_games.Game | None:
        """*game* as ps3_games reads it; None for a package."""
        if self.waits(game):
            return None
        content = game.file.parent.parent
        return ps3_games.read_game(content, disc=not self._in_storage(content))

    def _in_storage(self, folder: Path) -> bool:
        return os.path.normcase(str(folder.parent)) == os.path.normcase(str(self.hdd0 / "game"))

    def pictures(self, game: Game) -> tuple[bytes | None, bytes | None]:
        own = self._own(game)
        return (own.picture("ICON0.PNG"), own.picture("PIC1.PNG")) if own is not None else (None, None)

    # What a game needs

    def _firmware(self) -> Path | None:
        """The firmware file that RPCS3 did not get yet; None when there is none, or when its version is installed."""
        try:
            files = [path for path in (self.folders()[0] / FIRMWARE).iterdir() if path.suffix.lower() == ".pup"]
        except OSError:
            return None
        there = ps3_packages.firmware_version(self.home / "dev_flash")
        new = [path for path in given.not_given(self.home, sorted(files))
               if not there or ps3_packages.pup_version(path) != there]
        return new[0] if new else None

    def _licenses(self) -> list[Path]:
        """The licenses that RPCS3 did not get yet."""
        kept = ps3_packages.kept_licenses(self.hdd0)
        _packages, licenses = ps3_packages.found(self.folders())
        return given.not_given(self.home, [path for path in licenses if path.name.casefold() not in kept])

    def needs(self) -> str:
        if runtime.missing(rpcs3_install.RUNTIME_DLLS):
            return runtime.NAME
        there = ps3_packages.firmware_version(self.home / "dev_flash")
        return "" if there or self._firmware() is not None else "firmware"

    @property
    def needs_help(self) -> str:
        if runtime.missing(rpcs3_install.RUNTIME_DLLS):
            return runtime.HELP
        return "Put Sony's PS3UPDAT.PUP in Games\\PS3\\Firmware."

    def problem(self, game: Game, copied: Callable[[], str]) -> str:
        own = self._own(game)
        if own is not None and not own.startable:
            return f"{game.title} has no valid PS3_DISC.SFB. Copy that file from the disc too."
        package = ps3_packages.read_package(game.file) if own is None else None
        if package is not None and package.extra == "update" and not self._there(package.title_id):
            return "This is an update. Install its game first."
        return ""

    def _there(self, title_id: str) -> bool:
        return any(game.title_id == title_id for game in ps3_games.scan(self.folders(), self.hdd0 / "game"))

    # RPCS3

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        return self.release.install(self.home, progress=progress, say=say)

    def prepare(self) -> list[str]:
        return rpcs3_config.prepare(self.home)

    def to_add(self, game: Game) -> bool:
        return self.waits(game) or self._firmware() is not None or bool(self._licenses())

    def add(self, game: Game, say: Callable[[str], None], key: str = "") -> Game | None:
        try:
            self.prepare()
            self._add_firmware(say)
            for path in self._licenses():               # before the packages, as RPCS3 does it
                say(f"Installing the license {path.name}…")
                rpcs3_install.run_quiet(self.home, "--installpkg", str(path))
                given.remember(self.home, path)
            return self._add_package(game, say) if self.waits(game) else game
        except OSError as error:
            raise EngineError(str(error.strerror or error)) from error

    def _add_firmware(self, say: Callable[[str], None]) -> None:
        path = self._firmware()
        if path is None:
            return
        say("Installing the firmware. This takes a minute or two…")
        log = rpcs3_install.run_quiet(self.home, "--installfw", str(path))
        given.remember(self.home, path)
        if not ps3_packages.firmware_version(self.home / "dev_flash"):
            why = ps3_packages.firmware_problem(log)
            raise EngineError(f"RPCS3 did not take the firmware {path.name}{f' ({why})' if why else ''}")

    def _add_package(self, game: Game, say: Callable[[str], None]) -> Game | None:
        say(f"Installing {game.title}. A large game takes minutes…")
        if not ps3_packages.installed(rpcs3_install.run_quiet(self.home, "--installpkg", str(game.file))):
            raise EngineError("RPCS3 did not take the package. It may be damaged, or not complete")
        given.remember(self.home, game.file)
        package = ps3_packages.read_package(game.file)
        if package is None or package.extra:            # an update or an add-on starts nothing
            return None
        return next((found for found in self.games() if found.code == package.title_id and not self.waits(found)), None)

    def command(self, game: Game) -> list[str]:
        return [str(self.program()), *rpcs3_install.GAME_ARGS, str(game.file)]

    # What goes

    def leftovers(self, game: Game) -> list[Path]:
        """The packages of a game that RPCS3 has installed."""
        if self.waits(game) or not game.code:
            return []
        packages, _licenses = ps3_packages.found(self.folders())
        own = [package.path for package in packages if package.title_id == game.code]
        new = set(given.not_given(self.home, own))
        return [part for path in own if path not in new for part in ps3_packages.parts(path)]

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """A package that waits is its file. An installed game is its folder in RPCS3's storage, with its updates and
        add-ons in it. A disc game is its own folder, with its update in RPCS3's storage. The packages go too, else the
        game would be in the list again. Never a save or a license."""
        own = self._own(game)
        if own is None:
            return (ps3_packages.parts(game.file), "") if self.waits(game) else ([], f"{game.title} is no longer there.")
        if not own.disc:
            return [own.folder, *self.leftovers(game)], ""
        others = [other for other in found if other.file != game.file]
        folders, why = self.own_folder(Game(self.key, own.folder / "PS3_GAME", game.title), others)
        if not folders:
            return [], why
        data = self.hdd0 / "game" / (game.code or "?")
        if data.is_dir() and not any(data in other.file.parents for other in others):
            folders.append(data)
        return [*folders, *(path for path in self.leftovers(game) if own.folder not in path.parents)], ""

    def saves(self) -> list[tuple[str, str]]:
        try:
            users = list((self.hdd0 / "home").iterdir())
        except OSError:
            users = []
        return [("Saves", str(sum(count(user / "savedata") for user in users)))]
