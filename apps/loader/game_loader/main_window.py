# SPDX-License-Identifier: GPL-3.0-or-later
"""The window: every emulator's games in one place (owner, 26-12-2026: the user sees this app with all the games, and no
emulator manager anymore; both screens approved as pictures the same day).

The games page: tabs (Recent, then a tab per system), two rows of six tiles, and a strip that names the chosen game. A
starts it: the emulator is installed first when it is not there yet. X shows the game's details, where Y removes it. Y
looks for games again. Menu opens the Emulators page: a card per emulator with its state, A Install or Update, X Saves
and Y Remove. There are no emulator settings: each engine sets what matters itself.

The window starts the emulator (watch.start), and the helper beside it closes the game on View, LB and RB. The window
itself only looks whether the emulator still runs. It reads the engines' games off its own thread, and shows the list
it remembers meanwhile (shelf.py). Removing asks for a second press, never with a dialog."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import QObject, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QStackedWidget, QVBoxLayout, QWidget

from bc250_core import applog, chip, instance, keep, play, power
from bc250_core.gamepad import Gamepad
from bc250_core.platform import private, suite_data
from bc250_core.portable import (BODY, DIM, MENU, Legend, PortableHeader, PortableWindow, Tabs, allow_foreground, px,
                                 status_clock, text_label)

from . import APP_ID, APP_NAME, SUITE, __version__, shelf, watch
from .engines import Engine, Game, make_all
from .widgets import DetailsPane, EmulatorCard, GameTile, PageMarker, Strip

STATUS_MS = 2000                # the header: the chip, the clock and the battery, as the portal
PROGRESS_MS = 500               # the megabytes of a download
GAME_MS = 500                   # whether the game still runs
CONFIRM_MS = 5000               # a second press removes, or exits while the app is busy
COLUMNS, PER_PAGE = 6, 12
SHORT = 5                       # s: an emulator that ends sooner did not start the game
RECENT = "recent"
MB = 1_000_000                  # as the portal shows a download
BUSY = "Wait until this is done."


class _Worker(QObject):
    """One job at a time off the window's thread; done (its result, or the exception) and said arrive on the window's."""

    done = pyqtSignal(object)
    said = pyqtSignal(str)

    def __init__(self) -> None:
        super().__init__()
        self.busy = False

    def run(self, job: Callable[[], object]) -> bool:
        if self.busy:
            return False
        self.busy = True
        threading.Thread(target=self._run, args=(job,), daemon=True).start()
        return True

    def _run(self, job: Callable[[], object]) -> None:
        try:
            result = job()
        except Exception as error:  # noqa: BLE001  (shown in the window, not raised)
            result = error
        self.busy = False
        self.done.emit(result)


def _named(paths: list[Path]) -> str:
    """"Daxter.iso (1.2 GB)": what goes, each name once, and how big it is together."""
    names = ", ".join(dict.fromkeys(path.name for path in paths))
    return f"{names} ({keep.human(sum(keep.size_of(path) for path in paths))})"


def _chip_reader() -> tuple[Callable[[], list[str]], Callable[[], None]]:
    """What reads the CPU's and the GPU's load and temperature for the header, and what closes it."""
    sensors, load = chip.Temperatures(), chip.CpuLoad()

    def read() -> list[str]:
        cpu, gpu = sensors.read()
        return chip.parts(load.read(), cpu, sensors.gpu_load(), gpu)
    return read, sensors.close


class MainWindow(PortableWindow):
    def __init__(self, log_path: Path | None = None, gamepad: Gamepad | None = None,
                 battery: Callable[[], tuple[int, bool] | None] = power.battery, engines: list[Engine] | None = None,
                 home: Path | None = None, start: Callable[[list[str], Path], object] = watch.start,
                 beside: Callable[[str, int], object] = watch.beside,
                 chip_parts: Callable[[], list[str]] | None = None,
                 copied: Callable[[], str] = lambda: QGuiApplication.clipboard().text()) -> None:
        """*engines*: every emulator (engines.make_all). *home*: where games.json and the pictures are. *start*: starts an
        emulator, *beside*: starts its helper (watch.py). *chip_parts*: the chip's line in the header (core's chip).
        *copied*: the text on the clipboard."""
        super().__init__(gamepad)
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.log = applog.logger(APP_ID)
        self.log_path = log_path
        self.battery = battery
        self.engines = {engine.key: engine for engine in (make_all() if engines is None else engines)}
        self.shelf = shelf.Shelf(home or suite_data(SUITE) / APP_ID)
        self.shelf.load()
        self.shelf.entries = [entry for entry in self.shelf.entries if entry.game.system in self.engines]
        self.start_emulator, self.beside = start, beside
        self.close_chip: Callable[[], None] = lambda: None
        if chip_parts is None:
            chip_parts, self.close_chip = _chip_reader()
        self.chip_parts, self.copied = chip_parts, copied

        self.page = 0                                   # the tab's page that shows
        self.current: Game | None = None                # the game with the focus, or the one the details show
        self.playing: tuple[Game, watch.Session] | None = None
        self.message = ""                               # the last outcome, until the focus moves
        self.asked = ""                                 # what a second press does: "game", an engine's key or "exit"
        self.left: list[Path] = []                      # what the details' game was installed from (engine.leftovers)
        self.job = ""                                   # "install", "add", "remove" or "files"
        self.job_engine: Engine | None = None
        self.job_game: Game | None = None               # the game being removed, or the one to start after an install
        self.got, self.stage = 0, ""

        self._build()
        self.tabs.changed.connect(lambda _key: self.show_tab())
        self.back.connect(self.on_back)
        for action, handler in (("accept", self.a_action), ("x", self.x_action), ("y", self.y_action),
                                ("previous", lambda: self.step_tab(-1)), ("next", lambda: self.step_tab(1)),
                                ("menu", self.show_emulators)):
            self.bind(action, handler)
        self.looker, self.worker = _Worker(), _Worker()
        self.looker.done.connect(self._looked)
        self.worker.done.connect(self._job_done)
        self.worker.said.connect(self._said)
        self.status_timer = self._timer(STATUS_MS, self.update_status)
        self.progress_timer = self._timer(PROGRESS_MS, self.refresh)
        self.game_timer = self._timer(GAME_MS, self.check_game)
        self.confirm_timer = self._timer(CONFIRM_MS, self.ask_over)
        self.confirm_timer.setSingleShot(True)
        if not self.shelf.recent() and self.engines:
            self.tabs.select(next(iter(self.engines)))
        self.show_tab()

    def _timer(self, ms: int, then: Callable[[], None]) -> QTimer:
        timer = QTimer(self)
        timer.setInterval(ms)
        timer.timeout.connect(then)
        return timer

    def _build(self) -> None:
        page = QVBoxLayout(self)
        page.setContentsMargins(*self.margins())
        self.header = PortableHeader(APP_NAME, __version__)
        page.addWidget(self.header)
        page.addSpacing(px(6))
        self.stack = QStackedWidget()
        page.addWidget(self.stack, 1)
        page.addSpacing(px(8))
        self.legend = Legend()
        page.addWidget(self.legend)

        self.games_page = QWidget()
        column = QVBoxLayout(self.games_page)
        column.setContentsMargins(0, 0, 0, 0)
        self.tabs = Tabs([(RECENT, "Recent"), *((key, engine.system) for key, engine in self.engines.items())])
        line = QHBoxLayout()
        line.addWidget(self.tabs, 1)
        self.marker = PageMarker()
        self.marker.pressed.connect(lambda: self.turn_page(1, wrap=True))
        line.addWidget(self.marker, 0, Qt.AlignmentFlag.AlignVCenter)
        column.addLayout(line)
        column.addSpacing(px(8))
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(px(14))
        self.grid.setVerticalSpacing(px(14))
        self.grid.setColumnStretch(COLUMNS, 1)
        self.tiles = [GameTile() for _ in range(PER_PAGE)]
        for at, tile in enumerate(self.tiles):
            tile.hide()
            tile.focused.connect(lambda tile=tile: self.choose(tile))
            tile.activated.connect(self.a_action)
            self.grid.addWidget(tile, at // COLUMNS, at % COLUMNS)
        column.addLayout(self.grid)
        self.empty = text_label("", BODY + 3, color=DIM, wrap=True)
        column.addWidget(self.empty)
        column.addStretch()
        self.strip = Strip()
        column.addWidget(self.strip)

        self.details = DetailsPane()
        self.emulators_page = QWidget()
        cards = QGridLayout(self.emulators_page)
        cards.setContentsMargins(0, px(10), 0, 0)
        cards.setSpacing(px(16))
        self.cards: dict[str, EmulatorCard] = {}
        for at, (key, engine) in enumerate(self.engines.items()):
            card = EmulatorCard(engine.system, engine.name)
            card.activated.connect(self.a_action)
            card.focused.connect(self._card_focused)
            self.cards[key] = card
            cards.addWidget(card, at // 3, at % 3)
        for at in range(3):
            cards.setColumnStretch(at, 1)
        self.emulators_status = text_label("", BODY + 1, wrap=True)
        cards.addWidget(self.emulators_status, 2, 0, 1, 3)
        cards.setRowStretch(3, 1)
        for widget in (self.games_page, self.details, self.emulators_page):
            self.stack.addWidget(widget)

    def start(self) -> None:
        """After the window is shown: the controller, the header, and a first look for games."""
        self.start_gamepad()
        self.update_status()
        self.status_timer.start()
        self.focus_tile(0)
        self.look()

    def update_status(self) -> None:
        if self.playing is None:                        # nothing is read beside a game
            self.header.set_status(status_clock(), [*self.chip_parts(), power.text(self.battery())])

    # The games

    @property
    def busy(self) -> bool:
        """The app downloads, installs or removes, or a game that it started runs: core does not start it again on
        another screen meanwhile (can_restart)."""
        return bool(self.job) or self.playing is not None

    def shown(self) -> list[shelf.Entry]:
        return self.shelf.recent() if self.tabs.current == RECENT else self.shelf.of(self.tabs.current)

    def pages(self) -> int:
        return max(1, -(-len(self.shown()) // PER_PAGE))

    def show_tab(self, page: int = 0, focus: int = 0) -> None:
        """The tab's *page*, with the focus on its tile *focus* (the last one when there are fewer)."""
        self.stack.setCurrentWidget(self.games_page)
        self.page = min(page, self.pages() - 1)
        entries = self.shown()[self.page * PER_PAGE:(self.page + 1) * PER_PAGE]
        needs = {key: self.engines[key].needs() for key in {entry.game.system for entry in entries}}
        for tile, entry in zip(self.tiles, entries):
            need = needs[entry.game.system]
            engine = self.engines[entry.game.system]
            badge = f"Needs {need}" if need else "New" if engine.waits(entry.game) else ""
            tile.show_entry(entry, engine.system, badge)
        for at, tile in enumerate(self.tiles):
            tile.setVisible(at < len(entries))
        self.marker.set_page(self.page, self.pages())
        self.empty.setText("" if entries else self.empty_text())
        self.empty.setVisible(not entries)
        self.current = None
        self.focus_tile(focus)
        self.refresh()

    def empty_text(self) -> str:
        if self.tabs.current == RECENT:
            return "The games you played last are here. RB shows the games of a system."
        engine = self.engines[self.tabs.current]
        return (f"There are no {engine.system} games yet. Put them in {engine.games_home} in your user folder, or in the same "
                "folder on an SD card. Then press Y.")

    def focus_tile(self, at: int) -> None:
        shown = [tile for tile in self.tiles if not tile.isHidden()]
        if shown:
            tile = shown[min(at, len(shown) - 1)]
            tile.setFocus()
            self.current = tile.entry.game

    def choose(self, tile: GameTile) -> None:
        if tile.entry is None or self.stack.currentWidget() is not self.games_page:
            return
        if self.current != tile.entry.game:
            self.current = tile.entry.game
            self.clear_message()
        self.refresh()

    def step_tab(self, step: int) -> None:
        if self.stack.currentWidget() is self.games_page:
            self.clear_message()
            self.tabs.step(step)

    def turn_page(self, step: int, row: int = 0, wrap: bool = False) -> bool:
        """The next or previous page, the focus on *row*'s first tile going forward and its last going back."""
        page = (self.page + step) % self.pages() if wrap else self.page + step
        if self.pages() < 2 or not 0 <= page < self.pages():
            return False
        self.show_tab(page, row * COLUMNS + (COLUMNS - 1 if step < 0 else 0))
        return True

    def move_focus(self, direction: str) -> QWidget | None:
        """The d-pad as everywhere, and past the tiles' left or right edge to the previous or next page."""
        before = QGuiApplication.focusObject()
        moved = super().move_focus(direction)
        if moved is before and before in self.tiles and direction in ("left", "right") and self.popup is None:
            if self.turn_page(1 if direction == "right" else -1, self.tiles.index(before) // COLUMNS):
                return QGuiApplication.focusObject()
        return moved

    def look(self) -> None:
        """Looks for games off the window's thread; the list that shows stays until then."""
        engines, home = list(self.engines.values()), self.shelf.home
        if self.looker.run(lambda: shelf.look(engines, home)):
            self.refresh()

    def _looked(self, result: object) -> None:
        if isinstance(result, Exception):
            self.log.error(f"Looking for games failed: {result}")
            self.say(f"The games could not be read: {private(result)}")
            return
        chosen, before = self.current, {entry.game.key for entry in self.shelf.entries}
        self.shelf.entries = result
        self.save()
        keys = {entry.game.key for entry in result}
        if result and not before and self.tabs.current != RECENT and not self.shown():
            self.tabs.select(result[0].game.system)     # the first look ever: a system that has games
        if keys != before:
            self.log.info(f"{len(result)} game(s) found.")
        if self.stack.currentWidget() is self.games_page:
            message = self.message
            keys = [entry.game.key for entry in self.shown()]
            at = keys.index(chosen.key) if chosen is not None and chosen.key in keys else 0
            self.show_tab(at // PER_PAGE, at % PER_PAGE)
            self.message = message
        self.refresh()

    def save(self) -> None:
        try:
            self.shelf.save()
        except OSError as error:
            self.log.error(f"The list of games could not be kept: {error}")

    # Playing

    def play_game(self, game: Game) -> None:
        engine = self.engines[game.system]
        if self.playing is not None:
            self.say(f"{self.playing[0].title} is still running. Quit it first.")
        elif self.job:
            self.say(BUSY)
        elif play.missing(game.file):
            self.say(f"{game.title} is no longer there. Press Y to look for games again.")
        elif engine.running():
            self.say(f"{engine.name} is already open. Close it first.")
        elif engine.needs():                            # before a download that would not help yet
            self.say(f"{engine.system} games need the {engine.needs()}. {engine.needs_help}")
        elif why := engine.key_problem(game, self.copied):
            self.say(why)
        elif not engine.installed():
            self.install(engine, game)
        elif engine.to_add(game):
            self.add(engine, game)
        else:
            self.launch(engine, game)

    def launch(self, engine: Engine, game: Game) -> None:
        self.prepare(engine)
        allow_foreground()                              # the game's window may come to the front
        try:
            process = self.start_emulator(engine.command(game), engine.program().parent)
        except OSError as error:
            self.log.error(f"Play: {engine.name} could not start: {error}")
            self.say(f"{engine.name} could not start: {error.strerror or error}")
            return
        self.playing = (game, watch.Session(process))
        self.log.info(f"Play: {game.title}, with {engine.name} {engine.installed()}.")
        try:
            self.beside(game.system, process.pid)
        except OSError as error:                        # the game runs all the same
            self.log.error(f"Play: the helper could not start, so View, LB and RB do not quit the game: {error}")
        self.shelf.started(game)
        self.save()
        self.game_timer.start()
        self.say(f"{game.title} is starting. {play.QUIT_HINT}")

    def prepare(self, engine: Engine) -> None:
        try:
            done = engine.prepare()
        except OSError as error:                        # the game starts with the settings as they are
            self.log.error(f"{engine.name}'s settings could not be written: {error}")
            return
        if done:
            self.log.info(f"{engine.name}'s settings: {', '.join(done)}.")

    def check_game(self) -> None:
        """Every GAME_MS while a game runs: once it has ended, its time is kept and the window comes back."""
        if self.playing is None or not self.playing[1].ended():
            return
        game, session = self.playing
        self.playing = None
        self.game_timer.stop()
        self.shelf.ended(game, session.seconds)
        self.save()
        self.log.info(f"Play: {game.title} ended after {session.seconds} s.")
        if self.stack.currentWidget() is self.games_page:       # the game is the first of Recent now
            keys = [entry.game.key for entry in self.shown()]
            at = keys.index(game.key) if game.key in keys else 0
            self.show_tab(at // PER_PAGE, at % PER_PAGE)
        self.say(f"{game.title} stopped right after its start. Try it again, or try another game."
                 if session.seconds < SHORT else "")
        self.update_status()
        instance.raise_window(self)

    # Installing and removing

    def install(self, engine: Engine, then: Game | None = None) -> None:
        """The emulator installed or updated; *then* starts after it."""
        if self.job or self.playing is not None:
            self.say(BUSY)
            return
        self.ask_over()
        self.job, self.job_engine, self.job_game = "install", engine, then
        self.got, self.stage, self.message = 0, "", ""
        self.log.info(f"Installing {engine.name} {engine.version}.")
        self.progress_timer.start()
        self.worker.run(lambda: engine.install(self._progress, self.worker.said.emit))
        self.refresh()

    def add(self, engine: Engine, game: Game) -> None:
        """The emulator installs *game* in its own storage (engine.add), and then it starts."""
        self.ask_over()
        self.job, self.job_engine, self.job_game = "add", engine, game
        self.stage, self.message = f"Installing {game.title}…", ""
        self.log.info(f"{engine.name} installs {game.title}.")
        key = self.copied() if engine.takes_key(game) else ""
        self.worker.run(lambda: engine.add(game, self.worker.said.emit, key))
        self.refresh()

    def _added(self, engine: Engine, game: Game, result: object) -> None:
        if isinstance(result, Exception):
            self.log.error(f"Installing {game.title} failed: {result}")
            self.say(private(f"{game.title} could not be installed: {result}."))
            return
        self.log.info(f"{game.title} is installed in {engine.name}.")
        self.say(f"{game.title} is installed.")
        if isinstance(result, Game) and self.current == game:
            self.current = result                       # the game in the emulator's storage, for the list and the details
            self.left = engine.leftovers(result)
        self.look()
        if isinstance(result, Game):
            self.launch(engine, result)

    def _progress(self, got: int) -> None:
        self.got = got                                  # read by refresh() on the window's thread

    def _said(self, text: str) -> None:
        self.stage = text
        self.refresh()

    def job_text(self) -> str:
        """What the app is doing now; "" for nothing."""
        engine = self.job_engine
        if self.job in ("install", "add") and engine is not None:
            if self.stage:
                return f"{engine.name}: {self.stage}"
            got = f" {self.got / MB:.0f} of {engine.release.size / MB:.0f} MB" if self.got else ""
            return f"Downloading {engine.name} {engine.version}…{got}"
        if self.job == "files":
            return "Deleting…"
        return f"Removing {self.job_game.title}…" if self.job and self.job_game is not None else ""

    def _job_done(self, result: object) -> None:
        job, engine, game = self.job, self.job_engine, self.job_game
        self.job, self.job_engine, self.job_game, self.stage = "", None, None, ""
        self.progress_timer.stop()
        self.ask_over()
        if job == "install" and engine is not None:
            if isinstance(result, Exception):
                self.log.error(f"Installing {engine.name} failed: {result}")
                self.say(private(f"{engine.name} could not be installed: {result}"))
                return
            self.log.info(f"{engine.name} {result} installed.")
            self.prepare(engine)
            self.say(f"{engine.name} {result} is installed.")
            self.look()                                 # the emulator may know the games' titles (PCSX2)
            if game is not None:
                self.play_game(game)
            return
        if game is None:
            return
        if job == "add" and engine is not None:
            self._added(engine, game, result)
            return
        failed = [str(result)] if isinstance(result, Exception) else result
        if job == "files":
            self.left = self.engines[game.system].leftovers(game)
            self.log.info(f"The files {game.title} was installed from: {', '.join(failed) if failed else 'deleted'}.")
            self.say(private(f"Not everything could be deleted: {', '.join(failed)}") if failed else
                     f"The install files are deleted. {game.title} stays.")
            return
        if failed:
            self.log.error(f"Removing {game.title} failed: {', '.join(failed)}")
        else:
            self.log.info(f"{game.title} removed.")
            self.shelf.entries = [entry for entry in self.shelf.entries if entry.game.key != game.key]
            self.shelf.played.pop(game.key, None)
            self.save()
        if self.stack.currentWidget() in (self.details, self.games_page):
            self.show_tab(self.page)
        self.say(private(f"{game.title} was not removed completely: {', '.join(failed)}") if failed else
                 f"{game.title} is removed. Its saves stay.")
        self.look()

    def _may_delete(self, engine: Engine) -> bool:
        """Nothing is deleted while a job or the emulator runs; it says so."""
        if self.job or self.playing is not None:
            self.say(BUSY if self.job else f"{self.playing[0].title} is still running. Quit it first.")
        elif engine.running():
            self.say(f"{engine.name} is open. Close it first.")
        else:
            return True
        return False

    def delete_files(self) -> None:
        """X on the details: the files the game was installed from go, on a second press. The game stays."""
        game = self.current
        if game is None or not self.left or not self._may_delete(self.engines[game.system]):
            return
        paths = list(self.left)
        if self.asked != "files":
            self.ask("files", f"Press X again to delete {_named(paths)}. The game stays.")
            return
        self.ask_over()
        self.job, self.job_game, self.message = "files", game, ""
        self.worker.run(lambda: keep.delete(paths))
        self.refresh()

    def remove_game(self) -> None:
        """Y on the details: the first press says what goes, a second one deletes it."""
        game = self.current
        if game is None:
            return
        engine = self.engines[game.system]
        if not self._may_delete(engine):
            return
        paths, why = engine.removal(game, [entry.game for entry in self.shelf.of(game.system)])
        if not paths:
            self.say(private(why))
            return
        if self.asked != "game":
            self.ask("game", f"Press Y again to delete {_named(paths)}. Your saves stay.")
            return
        self.ask_over()
        self.job, self.job_game, self.message = "remove", game, ""
        self.worker.run(lambda: keep.delete(paths))
        self.refresh()

    def remove_emulator(self, engine: Engine) -> None:
        if self.job or self.playing is not None:
            self.say(BUSY if self.job else f"{self.playing[0].title} is still running. Quit it first.")
        elif not engine.installed():
            self.say(f"{engine.name} is not installed.")
        elif engine.running():
            self.say(f"{engine.name} is open. Close it first.")
        elif self.asked != engine.key:
            self.ask(engine.key, f"Press Y again to remove {engine.name}. Your games and saves stay.")
        else:
            self.ask_over()
            try:
                engine.remove()
            except OSError as error:
                self.log.error(f"Removing {engine.name} failed: {error}")
                self.say(f"{engine.name} could not be removed: {error.strerror or error}")
                return
            self.log.info(f"{engine.name} removed.")
            self.say(f"{engine.name} is removed. Your games and saves stay.")

    # What is said, and the second press

    def say(self, text: str) -> None:
        self.message = text
        self.refresh()

    def clear_message(self) -> None:
        self.message = ""
        self.ask_over()

    def ask(self, what: str, text: str) -> None:
        self.asked, self.message = what, text
        self.confirm_timer.start()
        self.refresh()

    def ask_over(self) -> None:
        self.confirm_timer.stop()
        if self.asked:
            self.asked = self.message = ""
            self.refresh()

    # The pages

    def refresh(self) -> None:
        """What shows, filled again: the strip, the details or the cards, and the legend."""
        said = self.message if self.asked else self.job_text() or self.message
        page = self.stack.currentWidget()
        if page is self.games_page:
            game = self.current
            if game is None:
                self.strip.fill(self.engine_name(), said or ("Looking for games…" if self.looker.busy else ""), bool(said))
            else:
                last = shelf.when(self.shelf.last(game), time.time())
                facts = [self.engines[game.system].system, f"last played {last}" if last else "not played yet",
                         "hold View, LB and RB in the game to quit"]
                self.strip.fill(game.title, said or "  ·  ".join(facts), bool(said))
        elif page is self.details and self.current is not None:
            self.details.fill(self.current.title, self.detail_rows(self.current), said)
        elif page is self.emulators_page:
            self.fill_emulators()
            self.emulators_status.setText(said)
        self.update_legend()

    def engine_name(self) -> str:
        return "Recent" if self.tabs.current == RECENT else self.engines[self.tabs.current].system

    def detail_rows(self, game: Game) -> list[tuple[str, str]]:
        last = shelf.when(self.shelf.last(game), time.time())
        rows = [("System", self.engines[game.system].system), ("Number", game.code), ("Version", game.version),
                ("Last played", last or "not yet"),
                ("Played", shelf.duration(self.shelf.seconds(game)) if last else ""),
                ("File", private(game.file).replace("\\", "\\" + chr(0x200B)))]     # a long path may wrap
        return [row for row in rows if row[1]]

    def show_details(self) -> None:
        if self.current is None:
            return
        self.clear_message()
        self.left = self.engines[self.current.system].leftovers(self.current)
        self.stack.setCurrentWidget(self.details)
        self.setFocus()
        self.refresh()

    def show_emulators(self) -> None:
        if self.stack.currentWidget() is self.emulators_page:
            return
        self.clear_message()
        self.stack.setCurrentWidget(self.emulators_page)
        key = self.current.system if self.current is not None else self.tabs.current
        card = self.cards.get(key) or next(iter(self.cards.values()), None)
        if card is not None:
            card.setFocus()
        self.refresh()

    def _card_focused(self) -> None:
        if self.asked != "exit":
            self.clear_message()
        self.refresh()

    def chosen_engine(self) -> Engine | None:
        return next((self.engines[key] for key, card in self.cards.items() if card.hasFocus()), None)

    def fill_emulators(self) -> None:
        for key, card in self.cards.items():
            engine = self.engines[key]
            version, needs = engine.installed(), engine.needs()
            if needs:
                card.show_state(f"Needs {needs}", engine.needs_help, attention=True)
            elif not version:
                card.show_state("Not installed", "It installs with the first game you play.")
            elif version != engine.version:
                card.show_state("Update", f"{version} is installed. Press A for {engine.version}.", attention=True)
            else:
                card.show_state("Ready", f"Version {version}")

    def show_saves(self, engine: Engine) -> None:
        rows = "\n".join(f"{label}: {value}" for label, value in engine.saves())
        self.show_popup(f"{engine.system} saves", f"{rows}\n\n{engine.saves_note}")

    # The buttons

    def a_action(self) -> None:
        if self.stack.currentWidget() is not self.emulators_page:
            if self.current is not None:
                self.play_game(self.current)
            return
        engine = self.chosen_engine()
        if engine is not None and engine.installed() != engine.version:
            if engine.running():
                self.say(f"{engine.name} is open. Close it first.")
            else:
                self.install(engine)

    def x_action(self) -> None:
        page = self.stack.currentWidget()
        engine = self.chosen_engine()
        if page is self.games_page:
            self.show_details()
        elif page is self.details:
            self.delete_files()
        elif page is self.emulators_page and engine is not None:
            self.show_saves(engine)

    def y_action(self) -> None:
        page = self.stack.currentWidget()
        engine = self.chosen_engine()
        if page is self.games_page:
            self.clear_message()
            self.look()
        elif page is self.details:
            self.remove_game()
        elif engine is not None:
            self.remove_emulator(engine)

    def on_back(self) -> None:
        """B goes back to the games; there it does nothing (View exits)."""
        if self.stack.currentWidget() is self.games_page:
            return
        chosen = self.current
        self.clear_message()
        keys = [entry.game.key for entry in self.shown()]
        at = keys.index(chosen.key) if chosen is not None and chosen.key in keys else 0
        self.show_tab(at // PER_PAGE, at % PER_PAGE)

    def exit_app(self) -> None:
        """View: an install or a removal asks for a second press. A game goes on when the window closes."""
        if self.job and self.asked != "exit":
            self.ask("exit", "Press View again to exit. This stops what the app is doing.")
            return
        self.close()

    def update_legend(self) -> None:
        if not hasattr(self, "looker"):                 # the window is still being built
            return
        page, items = self.stack.currentWidget(), []
        if page is self.emulators_page:
            engine = self.chosen_engine()
            if engine is not None:
                version = engine.installed()
                if version != engine.version:
                    items.append(("A", "Update" if version else "Install"))
                items.append(("X", "Saves"))
                if version:
                    items.append(("Y", "Press again to remove" if self.asked == engine.key else "Remove"))
        elif self.current is not None:
            engine = self.engines[self.current.system]
            ready = engine.installed() and not engine.waits(self.current)
            items.append(("A", "Play" if ready else "Install and play"))
            if page is self.games_page:
                items.append(("X", "Details"))
            else:
                if self.left:
                    items.append(("X", "Press again to delete" if self.asked == "files" else "Delete install files"))
                items.append(("Y", "Press again to delete" if self.asked == "game" else "Remove game"))
        if page is self.games_page:
            items.append(("Y", "Look for games"))
        if page is not self.emulators_page:
            items.append((MENU, "Emulators"))
        self.legend.set_items([*items, *self.common_items(back=page is not self.games_page)])

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt override)
        for timer in (self.status_timer, self.progress_timer, self.game_timer, self.confirm_timer):
            timer.stop()
        self.close_chip()
        super().closeEvent(event)
