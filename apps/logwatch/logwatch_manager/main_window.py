# SPDX-License-Identifier: GPL-3.0-or-later
"""The window: the suite's portable window with five cards (Findings, Search, Recorder, Ignored, Settings) and their panes
beside them. The lines are the recorder's (background.py, store.py). The window only reads them, in a thread of its own, and
again every few seconds while it is in front."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QObject, QStandardPaths, QTimer, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QStackedWidget, QVBoxLayout, QWidget

from bc250_core import applog, glyphs, power, sharing
from bc250_core.gamepad import Gamepad
from bc250_core.keep import human
from bc250_core.lists import Choices
from bc250_core.platform import private, show_in_folder
from bc250_core.portable import (AMBER, DIM, DOT, TEXT, Card, Legend, Pane, PortableHeader, PortableWindow, px, status_clock)
from bc250_core.settings import open_settings

from . import APP_ID, APP_NAME, INFO, __version__, background, ignored, options, places, share, store
from .panes import (FINDINGS_INFO, IGNORED_INFO, MARKS, SETTINGS_INFO, RecorderPane, SearchPane, list_pane, short, spaced,
                    stamp)
from .records import CRITICAL, ERROR, LEVELS, SOURCES, WARNING, Record

STATUS_MS, LOOK_MS = 30_000, 10_000     # the header's battery and time; a look at the recorder's lines
CARDS_WIDTH, CARD_HEIGHT = 330, 92
HOUR, DAY = 3600, 86400
PERIODS = ((HOUR, "Last hour"), (DAY, "24 hours"), (7 * DAY, "7 days"), (28 * DAY, "4 weeks"))
FROM = ((0, "Every level"), (WARNING, "From WARNING up"), (ERROR, "From ERROR up"))
AROUND = 60                             # s before and after a line
MOST = 200                              # rows in a list
SHARED = 7 * DAY                        # the zip's period
ON, OFF, PURGE = "on", "off", "purge"


@dataclass
class Look:
    """What one look at the recorder's lines gives."""
    runs: bool = False
    findings: list[tuple[Record, int]] = field(default_factory=list)
    totals: store.Totals = field(default_factory=store.Totals)
    days: list[str] = field(default_factory=list)
    skipped: dict[str, int] = field(default_factory=dict)


def grouped(findings: list[Record]) -> list[tuple[Record, int]]:
    """Each finding once, with its newest line and how many times it came."""
    found: dict[tuple[str, str], list[Record]] = {}
    for record in findings:
        found.setdefault((record.name, record.finding), []).append(record)
    return [(same[0], len(same)) for same in found.values()]


def look(running: Callable[[], bool] = background.running) -> Look:
    folder = places.days()
    return Look(running(), grouped(store.findings(folder)), store.totals(folder), store.days(folder),
                ignored.read_skipped(places.skipped()))


class _Worker(QObject):
    """One job at a time in a thread; done(result) in the window's own."""

    done = pyqtSignal(object)

    def __init__(self) -> None:
        super().__init__()
        self.busy = False

    def run(self, job: Callable[[], object], threaded: bool = True) -> bool:
        if self.busy:
            return False
        self.busy = True
        if threaded:
            threading.Thread(target=self._run, args=(job,), daemon=True).start()
        else:
            self._run(job)
        return True

    def _run(self, job: Callable[[], object]) -> None:
        try:
            result = job()
        except Exception as error:  # noqa: BLE001  (shown on the pane, not raised)
            result = error
        self.busy = False
        self.done.emit(result)


class MainWindow(PortableWindow):
    def __init__(self, log_path: Path | None = None, gamepad: Gamepad | None = None,
                 battery: Callable[[], tuple[int, bool] | None] = power.battery, recorder=background, threaded: bool = True):
        """*recorder*: running(), turn_on(), turn_off() and tell(); tests pass their own, and *threaded* False."""
        super().__init__(gamepad)
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.log = applog.logger(APP_ID)
        self.log_path, self.battery, self.recorder, self.threaded = log_path, battery, recorder, threaded
        self.settings = open_settings(INFO)
        self.known = sharing.names()
        self.ignored_file = ignored.beside(Path(self.settings.fileName()))
        self.seen = Look()
        self.source, self.period, self.least, self.group = "", 7 * DAY, 0, True
        self.lines: list[store.Group] = []
        self.shown: dict[Pane, list[tuple[str, str]]] = {}
        self.around: float | None = None                # the moment the lines are around, instead of a search
        self.again = False                              # a search asked for while one runs

        page = QVBoxLayout(self)
        page.setContentsMargins(*self.margins())
        self.header = PortableHeader(APP_NAME, __version__)
        page.addWidget(self.header)
        page.addSpacing(px(14))
        body = QHBoxLayout()
        column = QWidget()
        column.setFixedWidth(px(CARDS_WIDTH))
        cards = QVBoxLayout(column)
        cards.setContentsMargins(0, 0, 0, 0)
        cards.setSpacing(px(12))
        self.findings_pane = list_pane("Findings", FINDINGS_INFO, glyphs.check)
        self.search_pane, self.recorder_pane = SearchPane(), RecorderPane()
        self.ignored_pane = list_pane("Ignored", IGNORED_INFO, glyphs.skip)
        self.settings_pane = list_pane("Settings", SETTINGS_INFO, glyphs.settings)
        self.cards: dict[Pane, Card] = {}
        self.panes = QStackedWidget()
        for pane, title, glyph in ((self.findings_pane, "Findings", glyphs.warn), (self.search_pane, "Search", glyphs.search),
                                   (self.recorder_pane, "Recorder", glyphs.record), (self.ignored_pane, "Ignored", glyphs.skip),
                                   (self.settings_pane, "Settings", glyphs.settings)):
            card = Card(title, glyph=glyph)
            card.setFixedHeight(px(CARD_HEIGHT))
            card.focused.connect(lambda pane=pane: self.show_pane(pane))
            card.activated.connect(lambda pane=pane: self.enter_pane(pane))
            cards.addWidget(card)
            self.panes.addWidget(pane)
            self.cards[pane] = card
        cards.addStretch()
        body.addWidget(column)
        body.addSpacing(px(16))
        body.addWidget(self.panes, 1)
        page.addLayout(body, 1)
        page.addSpacing(px(8))
        self.legend = Legend(self.common_items())
        page.addWidget(self.legend)

        self.looker, self.searcher, self.doer = _Worker(), _Worker(), _Worker()
        self.looker.done.connect(self.looked)
        self.searcher.done.connect(self.searched)
        self.doer.done.connect(self.did)
        self.doing: Callable[[object], None] | None = None
        self.findings_pane.list.chosen.connect(self.open_finding)
        self.search_pane.list.chosen.connect(self.open_line)
        self.search_pane.asked.connect(lambda _words: self.search())
        self.search_pane.typing.connect(self.show_keyboard)
        self.search_pane.tabs.changed.connect(self.choose_source)
        self.ignored_pane.list.chosen.connect(self.record_again)
        self.settings_pane.list.chosen.connect(self.change_setting)
        self.bind("previous", lambda: self.step(-1))
        self.bind("next", lambda: self.step(1))
        self.bind("x", self.on_x)
        self.bind("y", self.on_y)
        self.back.connect(self.on_back)
        self.status_timer, self.look_timer = QTimer(self), QTimer(self)
        self.status_timer.setInterval(STATUS_MS)
        self.status_timer.timeout.connect(self.update_status)
        self.look_timer.setInterval(LOOK_MS)
        self.look_timer.timeout.connect(lambda: self.isActiveWindow() and self.look())

    def start(self) -> None:
        """After the window is shown: the controller, the status line, the focus on the first card, the first look."""
        self.start_gamepad()
        self.update_status()
        self.fill_settings()
        self.fill_ignored()
        self.cards[self.findings_pane].setFocus()
        self.show_pane(self.findings_pane)
        self.status_timer.start()
        self.look_timer.start()
        self.look()

    def update_status(self) -> None:
        self.header.set_status([*status_clock(), power.text(self.battery())])   # the battery last (owner, 30-10-2026)

    def mask(self, text: str) -> str:
        return " ".join(sharing.mask(text, self.known).split())

    def fill_list(self, pane, items: list[tuple[str, str]], marks: dict) -> None:
        """The pane's rows, only when they are different: a look every few seconds must not make them again."""
        if self.shown.get(pane) != items:
            self.shown[pane] = items
            pane.list.set_items(items, marks)

    # --- What was recorded --------------------------------------------------------------------------------------

    def look(self) -> None:
        self.looker.run(lambda: look(self.recorder.running), self.threaded)

    def looked(self, found: object) -> None:
        if isinstance(found, Exception):
            self.log.error(f"The lines could not be read: {found}")
            self.recorder_pane.status.warn(f"The lines could not be read: {private(str(found))}")
            return
        self.seen = found
        counts, asked = found.totals.levels, self.chosen()
        self.recorder_pane.fill({
            "Recorder": ("On" if found.runs else "Off", AMBER if found.runs else DOT),
            "Lines": (spaced(found.totals.lines), TEXT),
            "First day": (datetime.strptime(found.days[-1], "%Y-%m-%d").strftime("%d-%m-%Y") if found.days else "—", TEXT),
            "On disk": (human(found.totals.size), TEXT), "Retention": (self.weeks(asked.weeks), TEXT),
            **{LEVELS[level]: (spaced(counts[level]), DOT if counts[level] and level != WARNING else TEXT)
               for level in (CRITICAL, ERROR, WARNING)}})
        self.cards[self.recorder_pane].set_status(glyphs.record if found.runs else glyphs.pause, "On" if found.runs else "Off",
                                                  f"The recorder is {'on' if found.runs else 'off'}", AMBER if found.runs else DOT)
        worst = max((record.level for record, _times in found.findings), default=-1)
        self.cards[self.findings_pane].set_status(glyphs.warn if found.findings else glyphs.check, str(len(found.findings) or ""),
                                                  f"{len(found.findings)} findings", DOT if worst >= ERROR else DIM)
        self.fill_list(self.findings_pane,
            [(str(n), f"{short(record.time)}   {self.mask(record.name)}   {self.mask(record.finding)}"
              + (f"   ×{times}" if times > 1 else "")) for n, (record, times) in enumerate(found.findings[:MOST])],
            {str(n): MARKS[record.level] for n, (record, _times) in enumerate(found.findings[:MOST])})
        self.cards[self.search_pane].set_status(glyphs.log, spaced(found.totals.lines), "lines")
        if not found.runs and not found.totals.lines:
            self.findings_pane.status.warn("Nothing is recorded yet. Turn the recorder on, on the Recorder card.")
        else:
            self.findings_pane.status.clear()
        self.fill_ignored()
        self.update_legend()

    def open_finding(self, key: str) -> None:
        if int(key) < len(self.seen.findings):
            self.show_around(self.seen.findings[int(key)][0].time)

    # --- Search -------------------------------------------------------------------------------------------------

    def search(self) -> None:
        """The lines that match, in the search's thread. Asked again while it runs, it searches once more after it."""
        if self.searcher.busy:
            self.again = True
            return
        self.around = None
        asked = store.Search(self.search_pane.words, time.time() - self.period, 0.0,
                             frozenset(range(self.least, len(LEVELS))),
                             frozenset({self.source}) if self.source else frozenset(SOURCES))
        once = self.group
        self.search_pane.status.busy("Searching")
        self.searcher.run(lambda: self._search(asked, once), self.threaded)

    @staticmethod
    def _search(asked: store.Search, once: bool) -> store.Groups:
        if once:
            return store.grouped(places.days(), asked, MOST)
        found = store.search(places.days(), asked, MOST)
        return store.Groups(found.total, found.total, [store.Group(record, record.time, 1) for record in found.lines])

    def searched(self, found: object) -> None:
        if self.again:
            self.again = False
            self.search()
            return
        if isinstance(found, Exception):
            self.search_pane.status.problem(f"The search failed: {private(str(found))}")
            return
        self.lines = found.groups
        self.log.info(f"Search: {found.total} lines found.")            # never what was searched: it can be private
        self.search_pane.summary.setText("", self.filter_text())
        self.fill_list(self.search_pane,
            [(str(n), f"{short(group.record.time)}   {self.mask(group.record.name)}   {self.mask(group.record.text)}"
              + (f"   ×{group.times}" if group.times > 1 else "")) for n, group in enumerate(self.lines)],
            {str(n): MARKS[group.record.level] for n, group in enumerate(self.lines)})
        rest = f", {spaced(found.different)} different" if found.different < found.total else ""
        more = f". The newest {MOST} are here" if found.different > MOST else ""
        self.search_pane.status.done(f"{spaced(found.total)} lines found{rest}{more}.", spaced(found.total))
        if self.around is not None and self.lines:
            nearest = min(range(len(self.lines)), key=lambda n: abs(self.lines[n].record.time - self.around))
            self.search_pane.list.pills[str(nearest)].setFocus()
        self.update_legend()

    def filter_text(self) -> str:
        if self.around is not None:
            return f"{stamp(self.around)}   ± 1 min"
        return "   ".join([dict(PERIODS)[self.period], dict(FROM)[self.least], *(["Same lines once"] if self.group else [])])

    def show_around(self, moment: float) -> None:
        """Every log, one minute before and after *moment*."""
        if self.searcher.busy:
            return
        self.around = moment
        self.cards[self.search_pane].setFocus()
        self.show_pane(self.search_pane)
        self.search_pane.status.busy("Reading the lines around it")
        asked = store.Search(since=moment - AROUND, until=moment + AROUND)
        self.searcher.run(lambda: self._search(asked, False), self.threaded)

    def choose_source(self, key: str) -> None:
        self.source = key
        self.search()

    def filters(self) -> None:
        """X on Search: each row goes to its next choice."""
        rows = [("period", dict(PERIODS)[self.period], glyphs.clock), ("least", dict(FROM)[self.least], glyphs.warn),
                ("group", "Same lines once: " + ("on" if self.group else "off"), glyphs.layers)]
        box = Choices(rows)

        def change(key: str) -> None:
            if key == "period":
                self.period = _next([length for length, _word in PERIODS], self.period)
            elif key == "least":
                self.least = _next([level for level, _word in FROM], self.least)
            else:
                self.group = not self.group
            for name, text in (("period", dict(PERIODS)[self.period]), ("least", dict(FROM)[self.least]),
                               ("group", "Same lines once: " + ("on" if self.group else "off"))):
                box.rows[name].whole = text
                box.rows[name].label.setText(text)
        box.chosen.connect(change)
        before = (self.period, self.least, self.group)
        popup = self.show_popup("Filter", "", self.focusWidget(), box, [("A", "Change")])
        popup.closed.connect(lambda: self.search() if before != (self.period, self.least, self.group) else None)

    def open_line(self, key: str) -> None:
        """All of a line, and what can be done with it."""
        if int(key) >= len(self.lines):
            return
        group = self.lines[int(key)]
        record = group.record
        left_out = ignored.same(record) in {one.same for one in ignored.read(self.ignored_file)}
        rows = [("around", "Lines around it", glyphs.view)]
        rows += [("again", "Record it again", glyphs.record)] if left_out else [
            ("known", "Leave out: a known issue", glyphs.skip), ("false", "Leave out: a false alarm", glyphs.skip)]
        times = f"\n{spaced(group.times)} times, the first at {stamp(group.first)}" if group.times > 1 else ""
        text = (f"{stamp(record.time)}   {LEVELS[record.level]}   {SOURCES[record.source]}{times}\n\n"
                f"{sharing.mask(record.text, self.known)}")
        box = Choices(rows)

        def act(what: str) -> None:
            self.popup.dismiss()
            if what == "around":
                self.show_around(record.time)
            elif what == "again":
                self.keep_ignored(ignored.same(record), None)
            else:
                self.keep_ignored(ignored.same(record),
                                  ignored.entry(record, ignored.KNOWN if what == "known" else ignored.FALSE, time.time()))
        box.chosen.connect(act)
        self.show_popup(self.mask(record.name), text, self.focusWidget(), box, [("A", "Choose")])

    # --- Ignored ------------------------------------------------------------------------------------------------

    def fill_ignored(self) -> None:
        self.entries = ignored.read(self.ignored_file)
        self.fill_list(self.ignored_pane,
            [(str(n), f"×{self.seen.skipped.get(one.key, 0)}   {self.mask(one.name)}   {self.mask(one.text)}")
             for n, one in enumerate(self.entries)],
            {str(n): MARKS[one.level] for n, one in enumerate(self.entries)})
        self.cards[self.ignored_pane].set_status(glyphs.skip, str(len(self.entries)), "lines are left out")

    def record_again(self, key: str) -> None:
        if int(key) < len(self.entries):
            self.keep_ignored(self.entries[int(key)].same, None)

    def keep_ignored(self, same: ignored.Same, new: ignored.Entry | None) -> None:
        """*new* in the place of what the list has of the same line; None takes it out."""
        others = [one for one in ignored.read(self.ignored_file) if one.same != same]
        status = self.search_pane.status if new else self.ignored_pane.status
        if new and len(others) >= ignored.MOST:
            status.problem(f"The list is full: {ignored.MOST} lines are left out.")
            return
        try:
            ignored.write(self.ignored_file, [new, *others] if new else others)
        except OSError as error:
            status.problem(f"The list was not saved: {private(str(error))}")
            return
        self.recorder.tell(background.CHANGED)
        applog.change("A line is left out from now on." if new else "A line is recorded again.")
        status.done("The line is left out from now on." if new else "The line is recorded again from now on.")
        self.fill_ignored()

    # --- The recorder -------------------------------------------------------------------------------------------

    def do(self, job: Callable[[], object], after: Callable[[object], None], doing: str) -> None:
        """*job* in a thread, *doing* on the Recorder pane meanwhile."""
        if self.doer.busy:
            return
        self.doing = after
        applog.action(doing)
        self.recorder_pane.status.busy(doing)
        self.doer.run(job, self.threaded)

    def did(self, result: object) -> None:
        if isinstance(result, Exception):
            result = private(str(result)) or type(result).__name__
        after, self.doing = self.doing, None
        if after is not None:
            after(result)
        self.look()

    def switch(self) -> None:
        on = not self.seen.runs

        def after(problem: object) -> None:
            if problem:
                self.log.error(f"The recorder: {problem}")
                self.recorder_pane.status.problem(private(str(problem)))
            else:
                applog.result(f"The recorder is {ON if on else OFF}.")
                self.recorder_pane.status.done(f"The recorder is {ON if on else OFF}.")
        self.do(self.recorder.turn_on if on else self.recorder.turn_off, after, f"Turning the recorder {ON if on else OFF}")

    def make_zip(self) -> None:
        desktop = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DesktopLocation))
        target = desktop / f"Logwatch-{datetime.now():%Y%m%d-%H%M%S}.zip"
        since = time.time() - SHARED

        def job() -> str:
            share.make(places.days(), target, since)
            return ""

        def after(problem: object) -> None:
            if problem:
                self.log.error(f"The zip was not made: {problem}")
                self.recorder_pane.status.problem(f"The zip was not made: {problem}")
                return
            applog.result("The zip is on the Desktop.")
            self.recorder_pane.status.done(f"{target.name} is on the Desktop. Look through it before you share it.", target.name)
            show_in_folder(target)
        self.do(job, after, "Making the zip")

    # --- The settings -------------------------------------------------------------------------------------------

    @staticmethod
    def weeks(number: int) -> str:
        return f"{number} week" + ("s" if number > 1 else "")

    def chosen(self) -> options.Options:
        self.settings.sync()
        return options.from_values({key: str(self.settings.value(key)) for key in self.settings.allKeys()})

    def fill_settings(self) -> None:
        asked = self.chosen()
        self.settings_pane.list.set_items([
            (options.FULL, "Logging: " + ("Full" if asked.full else "From WARNING up")),
            *((key, f"{word}: {ON if key in asked.sources else OFF}") for key, word in SOURCES.items()),
            (options.RETENTION, f"Retention: {self.weeks(asked.weeks)}"),
            (options.NOTIFY, f"Message: {ON if asked.notify else OFF}"), (PURGE, "Purge")], {
            options.FULL: (glyphs.record, DIM), options.RETENTION: (glyphs.clock, DIM), options.NOTIFY: (glyphs.warn, DIM),
            PURGE: (glyphs.delete, DOT),
            **{key: (glyphs.check if key in asked.sources else glyphs.close, AMBER if key in asked.sources else DIM)
               for key in SOURCES}})
        self.cards[self.settings_pane].set_status(glyphs.record, "Full" if asked.full else "WARNING", "Logging")

    def change_setting(self, key: str) -> None:
        asked = self.chosen()
        if key == PURGE:
            self.confirm("Purge?", "Every line, finding and counter that was recorded is deleted. The apps' own logs stay.",
                         "Purge", self.purge)
        elif key == options.RETENTION:
            weeks = _next(list(options.WEEKS), asked.weeks)
            if weeks < asked.weeks:
                self.confirm(f"Keep {self.weeks(weeks)}?", "The lines from before that are deleted, now and from now on.", "Keep",
                             lambda: self.set_option(key, weeks))
            else:
                self.set_option(key, weeks)
        else:
            now = {options.FULL: asked.full, options.NOTIFY: asked.notify}.get(key, key in asked.sources)
            self.set_option(key, not now)

    def confirm(self, title: str, text: str, word: str, action: Callable[[], None]) -> None:
        box = Choices([("yes", word, glyphs.check)])

        def act(_key: str) -> None:
            self.popup.dismiss()
            action()
        box.chosen.connect(act)
        self.show_popup(title, text, self.focusWidget(), box, [("A", word)])

    def set_option(self, key: str, value: object) -> None:
        self.settings.setValue(key, value)
        self.settings.sync()
        self.recorder.tell(background.CHANGED)
        self.fill_settings()
        applog.change(self.settings_pane.list.pills[key].text() + ".")

    def purge(self) -> None:
        applog.action("Purging all lines")
        if not self.recorder.tell(background.PURGE):    # it does not run: the window deletes them itself
            store.Store(places.days()).purge()
        self.settings_pane.status.done("Every line that was recorded is deleted.")
        self.lines = []
        self.fill_list(self.search_pane, [], {})
        self.look()

    # --- The panes and the buttons ------------------------------------------------------------------------------

    def show_pane(self, pane: Pane) -> None:
        self.panes.setCurrentWidget(pane)
        if pane is self.search_pane and not self.lines and self.around is None:
            self.search()
        self.update_legend()

    def enter_pane(self, pane: Pane) -> None:
        if pane is self.recorder_pane:
            self.switch()
        elif pane is self.search_pane:
            self.search_pane.row.setFocus()
        elif first := pane.list.first():
            first.setFocus()

    def step(self, delta: int) -> None:
        if self.panes.currentWidget() is self.search_pane:
            self.search_pane.tabs.step(delta)

    def on_x(self) -> None:
        if self.panes.currentWidget() is self.search_pane:
            self.filters()
        elif self.panes.currentWidget() is self.recorder_pane and self.seen.totals.lines:
            self.make_zip()

    def on_y(self) -> None:
        if self.panes.currentWidget() is self.search_pane:
            self.search()
        else:
            self.look()

    def update_legend(self) -> None:
        """The pane's buttons, then core's Menu Info, B Back and View Exit (the suite's rule)."""
        if not hasattr(self, "legend"):
            return
        pane, items = self.panes.currentWidget(), []
        inside = self.can_go_back()
        if pane is self.recorder_pane:
            items = [("A", "Turn off" if self.seen.runs else "Turn on"),
                     *([("X", "Share")] if self.seen.totals.lines else [])]
        elif pane is self.search_pane:
            items = [("A", "Open"), ("X", "Filter")]
        elif pane is self.findings_pane and inside:
            items = [("A", "Lines around it")]
        elif pane is self.ignored_pane and inside:
            items = [("A", "Record again")]
        elif pane is self.settings_pane and inside:
            items = [("A", "Change")]
        self.legend.set_items([*items, ("Y", "Refresh"), *self.common_items()])

    def on_back(self) -> None:
        """B leaves the search field, or goes back from a pane to its card. View exits the app."""
        if self.search_pane.editing:
            self.search_pane.leave()
        else:
            self.go_back()

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt override)
        self.status_timer.stop()
        self.look_timer.stop()
        super().closeEvent(event)


def _next(choices: list, now: object):
    return choices[(choices.index(now) + 1) % len(choices)] if now in choices else choices[0]
