# SPDX-License-Identifier: GPL-3.0-or-later
"""PS4, with shadPS4: shadPS4 Manager's own parts behind the calls of base.Engine. PS4 games are in Games\\PS4: a dumped game's
folder with eboot.bin, or a package (.pkg). The app unpacks a package itself, beside it, before the game starts (add).

The system modules of the user's own PS4 go in Games\\PS4\\Modules. shadPS4 gets the new ones with the next game. Many games
play without them, so they are not in needs()."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from bc250_core import play

from . import ps4_games, ps4_packages, runtime, shadps4_install, shadps4_user
from .base import Engine, EngineError, Game

MODULES = "Modules"


class ShadPs4(Engine):
    key, system, name = "ps4", "PS4", "shadPS4"
    release = shadps4_install.RELEASE
    games_home = Path("Games") / "PS4"
    needs_help = runtime.HELP
    saves_note = "They are in shadPS4's folder. They stay when you remove shadPS4 or a game."
    confirm = staticmethod(play.press_enter)            # its own question before it quits, which has no setting

    @property
    def user(self) -> Path:
        return self.home / shadps4_install.USER

    def folders(self) -> list[Path]:
        """The game folders; the Modules folder in the user's own one is made too."""
        found = super().folders()
        try:
            (found[0] / MODULES).mkdir(exist_ok=True)
        except OSError:
            pass
        return found

    # The games

    def games(self) -> list[Game]:
        """The games that can start, and the packages that wait to be unpacked."""
        folders = self.folders()
        own = ps4_games.scan(folders)
        there = [Game(self.key, game.eboot, game.title, game.title_id, self._version(game).removeprefix("0"))
                 for game in own]
        by_id = {game.title_id: game for game in own}
        packages = ps4_packages.found(folders)
        for package in packages:
            game = by_id.get(package.title_id)
            if self._waits(package, game):
                extra = package.update and (game is not None or self._game_of(package, packages) is not None)
                title = f"{package.title} (update)" if extra else package.title
                there.append(Game(self.key, package.path, title, package.title_id, package.version.removeprefix("0")))
        return sorted(there, key=lambda g: (g.title.casefold(), g.code, str(g.file)))

    @staticmethod
    def _version(game: ps4_games.Game) -> str:
        """The version that plays: the update's, when there is a newer one beside the game."""
        update = ps4_games.version_of(ps4_games.sfo_of(ps4_games.update_folder(game.folder)))
        return update if ps4_packages.newer(update, game.version) else game.version

    def _waits(self, package: ps4_packages.Package, game: ps4_games.Game | None) -> bool:
        """A game waits until it is there; an update unpacked without its game is not the game. An update waits while it is
        newer than what is there."""
        if game is None:
            return True
        return ps4_packages.newer(package.version, self._version(game)) if package.update else game.patched

    @staticmethod
    def _game_of(update: ps4_packages.Package, packages: list[ps4_packages.Package]) -> ps4_packages.Package | None:
        """The package of the game that *update* is for."""
        return next((package for package in packages if package.title_id == update.title_id and not package.update), None)

    def problem(self, game: Game, copied: Callable[[], str]) -> str:
        package = ps4_packages.known(game.file) if self.waits(game) else None
        if package is not None and package.update and self._there(package.title_id) is None \
                and self._game_of(package, ps4_packages.found(self.folders())) is not None:
            return "This is an update. Unpack its game first."
        return ""

    def _there(self, title_id: str) -> ps4_games.Game | None:
        return next((game for game in ps4_games.scan(self.folders()) if game.title_id == title_id), None)

    def waits(self, game: Game) -> bool:
        return game.file.suffix.lower() == ps4_packages.PACKAGE

    def pictures(self, game: Game) -> tuple[bytes | None, bytes | None]:
        def read(name: str) -> bytes | None:
            if self.waits(game):
                return ps4_packages.picture(game.file, name)
            try:
                return (game.file.parent / "sce_sys" / name).read_bytes()
            except OSError:
                return None
        return read("icon0.png"), read("pic1.png")

    # shadPS4

    def needs(self) -> str:
        return runtime.NAME if runtime.missing(shadps4_install.RUNTIME_DLLS) else ""

    def install(self, progress: Callable[[int], None], say: Callable[[str], None]) -> str:
        return shadps4_install.install(self.home, progress=progress, say=say)

    def prepare(self) -> list[str]:
        return shadps4_user.prepare(self.user)

    def _modules(self) -> list[Path]:
        """The system modules that shadPS4 does not have yet."""
        return shadps4_user.new_modules(self.folders()[0] / MODULES, self.user)

    def to_add(self, game: Game) -> bool:
        return self.waits(game) or bool(self._modules())

    def add(self, game: Game, say: Callable[[str], None], key: str = "") -> Game | None:
        try:
            if new := self._modules():
                say("Copying the system modules…")
                shadps4_user.add_modules(new, self.user)
        except OSError as error:
            raise EngineError(f"the system modules could not be copied: {error.strerror or error}") from error
        return self._unpack(game, say) if self.waits(game) else game

    def _unpack(self, game: Game, say: Callable[[str], None]) -> Game | None:
        package = ps4_packages.known(game.file)
        if package is None:
            raise EngineError("the package may be damaged or not complete")
        say(f"Unpacking {game.title}…")

        def files(done: str) -> None:
            say(f"Unpacking {game.title}, {done}…")
        own = self._there(package.title_id)
        if own is not None and package.update:          # an update starts nothing
            ps4_packages.unpack(package, ps4_games.update_folder(own.folder), files, replace=True)
            return None
        ps4_packages.unpack(package, ps4_packages.folder_for(package), files)
        return next((found for found in self.games() if found.code == package.title_id and not self.waits(found)), None)

    def command(self, game: Game) -> list[str]:
        return [str(self.program()), *shadps4_install.GAME_ARGS, str(game.file)]

    # What goes

    def leftovers(self, game: Game) -> list[Path]:
        """The packages of a game that are unpacked."""
        if self.waits(game) or not game.code:
            return []
        own = self._there(game.code)
        return [package.path for package in ps4_packages.found(self.folders())
                if package.title_id == game.code and own is not None and not self._waits(package, own)]

    def removal(self, game: Game, found: list[Game]) -> tuple[list[Path], str]:
        """A package that waits is its file. A game is its folder, with its update and mods beside it, and its packages,
        else it would be in the list again. Never a save."""
        if self.waits(game):
            return [game.file], ""
        folders, why = self.own_folder(game, found)
        if not folders:
            return [], why
        folder = game.file.parent
        beside = [folder.with_name(folder.name + suffix) for suffix in ps4_games.OVERLAYS]
        return [folder, *(path for path in beside if path.is_dir()),
                *(path for path in self.leftovers(game) if folder not in path.parents)], ""

    def saves(self) -> list[tuple[str, str]]:
        return [("Games with saves", str(shadps4_user.games_with_saves(self.user))),
                ("System modules", f"{shadps4_user.needed_modules(self.user)} of {len(shadps4_user.NEEDED)}")]
