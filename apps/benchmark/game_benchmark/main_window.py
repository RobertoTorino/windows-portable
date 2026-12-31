# SPDX-License-Identifier: GPL-3.0-or-later
"""The window: the suite's portable window with four cards (Games, Run, Results, Compare) and their panes beside them. A
series runs in a thread of its own (runner.py). The window steps aside while the game is on the screen, and comes back when the
series is over."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QStandardPaths, QTimer
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QStackedWidget, QVBoxLayout, QWidget

from bc250_core import applog, glyphs, power
from bc250_core.gamepad import Gamepad
from bc250_core.lists import Choices
from bc250_core.platform import private, show_in_folder
from bc250_core.portable import AMBER, DIM, DOT, Card, Legend, Pane, PortableHeader, PortableWindow, px, status_clock

from . import APP_ID, APP_NAME, __version__, games, history, places, profiles, report, restarts, runner, scores
from .hand import HandAlert
from .handheld import NONE, VERSION
from .history import COUNTED, Series
from .panes import GAMES_INFO, RESULTS_INFO, ComparePane, RunPane, detail, list_pane, picture

STATUS_MS = 30_000                      # the header's battery and time
CARDS_WIDTH, CARD_HEIGHT = 330, 100
HAND = "Your hand is needed"
MOST = 100                              # series on Results
HOW = ("The game starts, and Benchmark presses its keys. Do not touch the handheld until this window is back, after 20 to 35 "
       "minutes. Choose the mode first.")


def source(profile: profiles.Profile | scores.Scored) -> str:
    """Where a game or a test comes from."""
    return scores.source(profile) if isinstance(profile, scores.Scored) else games.source(profile)


class MainWindow(PortableWindow):
    def __init__(self, log_path: Path | None = None, gamepad: Gamepad | None = None,
                 battery: Callable[[], tuple[int, bool] | None] = power.battery, machine=None,
                 source: Callable[[profiles.Profile | scores.Scored], str] = source, alert: HandAlert | None = None, threaded: bool = True):
        """*machine*: what a series does on the handheld; tests pass their own, and *threaded* False."""
        super().__init__(gamepad)
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.log = applog.logger(APP_ID)
        self.log_path, self.battery, self.source, self.threaded = log_path, battery, source, threaded
        self.machine = machine or scores.Machine(Path.home())
        self.alert = alert or HandAlert(self)
        self.series: list[Series] = []
        self.picks: list[str] = []              # the series for Compare, the first one first
        self.worker: runner.Series | None = None
        self.hand_box = None                    # the box with the steps for a run by hand, while it shows
        self.full = False                       # whether the window filled the screen before the game came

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
        cards.setSpacing(px(14))
        self.games_pane = list_pane("Games", GAMES_INFO, glyphs.play)
        self.run_pane = RunPane()
        self.results_pane = list_pane("Results", RESULTS_INFO, glyphs.gauge)
        self.compare_pane = ComparePane()
        self.cards: dict[Pane, Card] = {}
        self.panes = QStackedWidget()
        for pane, title, glyph in ((self.games_pane, "Games", glyphs.controller), (self.run_pane, "Run", glyphs.gauge),
                                   (self.results_pane, "Results", glyphs.log), (self.compare_pane, "Compare", glyphs.transfer)):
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

        self.games_pane.list.chosen.connect(self.open_game)
        self.results_pane.list.chosen.connect(self.open_result)
        self.bind("x", self.on_x)
        self.bind("y", self.refresh)
        self.back.connect(self.go_back)
        self.restart = restarts.Reader(self)
        self.status_timer = QTimer(self)
        self.status_timer.setInterval(STATUS_MS)
        self.status_timer.timeout.connect(self.update_status)

    def start(self) -> None:
        """After the window is shown: the controller, the status line, the focus on the first card, and what there is."""
        self.start_gamepad()
        self.update_status()
        places.running().unlink(missing_ok=True)            # from an app that ended in the middle of a series
        found = history.load(places.runs())
        since = {series.id: history.saved_at(places.runs(), series) for series in found if series.busy}
        broken = history.stopped(places.runs(), found, self.machine.boot())
        self.refresh()
        self.cards[self.games_pane].setFocus()
        self.show_pane(self.games_pane)
        self.status_timer.start()
        if broken:
            text = f"{broken.game}: {broken.outcome.lower()} during a series. A on the game goes on with it."
            self.games_pane.status.warn(text)
            if broken.outcome == history.RESTARTED:
                self.restart.done.connect(lambda lines: self.restart_read(text, lines))
                self.restart.start(places.runs(), broken, since[broken.id], self.threaded, self.machine.restart_events)

    def restart_read(self, text: str, lines: list[str]) -> None:
        """What Windows logged about the restart, behind the Info of Games, unless something newer is there."""
        applog.result(f"The handheld restarted during a series. {lines[-1]}")
        if self.games_pane.status.text() == text:
            self.games_pane.status.warn("\n".join([text, "", "What Windows logged:", *lines]))

    def update_status(self) -> None:
        self.header.set_status([*status_clock(), power.text(self.battery())])   # the battery last (owner, 30-10-2026)

    # --- What there is ------------------------------------------------------------------------------------------

    def refresh(self) -> None:
        self.series = history.load(places.runs())
        there = {series.id for series in self.series}
        self.picks = [pick for pick in self.picks if pick in there]
        self.fill_games()
        self.fill_run()
        self.fill_results()
        self.fill_compare()
        self.update_legend()

    def fill_games(self) -> None:
        rows, marks, found = [], {}, 0
        for profile in (*profiles.PROFILES, *scores.SCORED):
            place, halfway = self.source(profile), history.to_go_on(self.series, profile.title)
            there = place != games.NOT_INSTALLED
            found += there
            rows.append((profile.title, profile.title + (f"   {place}" if there else "")
                         + (f"   {len(halfway.counted)} of {COUNTED}" if halfway else "")))
            marks[profile.title] = ((glyphs.play, AMBER) if halfway and there else (glyphs.check, AMBER) if there
                                    else (glyphs.save, DIM))
        self.games_pane.list.set_items(rows, marks)
        self.cards[self.games_pane].set_status(glyphs.check if found else glyphs.save, str(found), f"{found} games and tests are installed",
                                               AMBER if found else DIM)

    def fill_run(self) -> None:
        now = self.worker.saved if self.worker else (self.series[0] if self.series else None)
        self.run_pane.show_series(now)
        if self.worker:
            self.cards[self.run_pane].set_status(glyphs.play, f"{len(now.counted)} of {COUNTED}", "The runs that count", AMBER)
        elif now:
            self.cards[self.run_pane].set_status(glyphs.warn if now.left else glyphs.check, now.headline,
                                                 "The last series", DOT if now.left else AMBER)
        else:
            self.cards[self.run_pane].set_status(glyphs.clock, "", "No series yet", DIM)

    def fill_results(self) -> None:
        shown = [series for series in self.series if series.runs][:MOST]
        self.results_pane.list.set_items([
            (series.id, f"{datetime.fromtimestamp(series.started):%d-%m %H:%M}   {series.game}   "
                        f"{series.headline}   {series.label}") for series in shown],
            {series.id: (glyphs.check, AMBER) if series.id in self.picks else (glyphs.warn, DOT) if series.left
             else (glyphs.gauge, DIM) for series in shown})
        self.cards[self.results_pane].set_status(glyphs.log, str(len(shown)), "series")

    def pair(self) -> tuple[Series, Series] | None:
        """The two chosen series, or the two newest of the game of the newest one, the older one first."""
        chosen = [next(series for series in self.series if series.id == pick) for pick in self.picks]
        if len(chosen) == 2:
            return (chosen[0], chosen[1])
        useful = [series for series in self.series if series.counted]
        same = [series for series in useful if series.game == useful[0].game] if useful else []
        if chosen:
            other = next((series for series in useful if series.game == chosen[0].game and series.id != chosen[0].id), None)
            return (chosen[0], other) if other and chosen[0].counted else None
        return (same[1], same[0]) if len(same) > 1 else None

    def fill_compare(self) -> None:
        found = self.pair()
        self.compare_pane.show_pair(found)
        apart = history.differences(*found).get("score" if found[0].scored else "avg") if found else None
        self.cards[self.compare_pane].set_status(glyphs.transfer, report.verdict(apart), "The difference of the average",
                                                 AMBER if apart and apart[1] else DIM)
        if found is None:
            self.compare_pane.status.warn("There are no two series of the same game yet.")
        elif len(versions := {series.handheld.get(VERSION, NONE) for series in found}) > 1:
            self.compare_pane.status.warn(f"These are two versions of {found[0].game}: {' and '.join(sorted(versions))}. They do not "
                                          "always give the same score.", "Two versions")
        else:
            self.compare_pane.status.clear()

    # --- A series -----------------------------------------------------------------------------------------------

    def open_game(self, title: str) -> None:
        """What is not right first, then Start, or the series that stopped."""
        profile = profiles.for_title(title) or scores.for_title(title)
        scored = isinstance(profile, scores.Scored)
        if self.worker:
            self.games_pane.status.problem("A series runs already.")
            return
        if self.source(profile) == games.NOT_INSTALLED:
            self.games_pane.status.problem(f"{title} is not installed. Install it from {profile.store if scored else games.store(profile)}, and start it once.")
            return
        wrong, halfway = self.machine.check(not scored), history.to_go_on(self.series, title)
        rows = [("on", f"Go on: {halfway.left} left", glyphs.play)] if halfway else []
        rows += [("new", "Start a new series" if halfway else "Start", glyphs.record if halfway else glyphs.play)]
        box = Choices(rows)

        def act(key: str) -> None:
            self.popup.dismiss()
            if key == "new" and halfway:
                halfway.open = False
                history.save(places.runs(), halfway)
            self.run(profile, halfway if key == "on" else None, wrong)
        box.chosen.connect(act)
        self.show_popup(title, "\n".join([*(f"• {line}" for line in wrong), *([""] if wrong else []), profile.how if scored else HOW]), self.focusWidget(), box,
                        [("A", "Start anyway" if wrong else "Start")])

    def run(self, profile: profiles.Profile | scores.Scored, saved: Series | None, wrong: list[str]) -> None:
        applog.action(f"{'Go on' if saved else 'Start'}: {profile.title}")
        self.worker = scores.series(profile, self.machine, places.runs(), saved, wrong)
        self.worker.ran.connect(self.fill_run)
        self.worker.said.connect(self.said)
        self.worker.hand.connect(self.ask_hand)
        self.worker.starting.connect(self.step_aside)
        self.worker.done.connect(self.finished)
        self.cards[self.run_pane].setFocus()
        self.show_pane(self.run_pane)
        self.run_pane.status.busy("Starting")
        self.worker.start(self.threaded)

    def said(self, text: str) -> None:
        self.hand_done()
        self.run_pane.status.busy(text, text if text.startswith("Run ") or text == runner.WARMING else "")

    def ask_hand(self, text: str) -> None:
        """The steps are in a box, for who comes back to this window: it does not come over the game."""
        self.run_pane.status.warn(text, HAND)
        self.hand_box = self.show_popup(HAND, text, self.focusWidget())
        self.alert.start()

    def hand_done(self) -> None:
        self.alert.stop()
        if self.hand_box is not None and self.popup is self.hand_box:
            self.popup.dismiss()
        self.hand_box = None

    def step_aside(self) -> None:
        self.full = self.isFullScreen()
        self.showMinimized()

    def finished(self, whole: bool, text: str) -> None:
        self.worker = None
        self.hand_done()
        if self.isMinimized():
            if self.full:
                self.showFullScreen()
            else:
                self.showNormal()
            self.raise_()
            self.activateWindow()
        self.refresh()
        if whole:
            self.run_pane.status.done(text)
        else:
            self.run_pane.status.problem(text)

    def ask_stop(self) -> None:
        box = Choices([("after", "After this run", glyphs.stop), ("now", "Now, and end it", glyphs.close)])

        def act(key: str) -> None:
            self.popup.dismiss()
            if not self.worker:
                return
            applog.action(f"Stop the series: {'after this run' if key == 'after' else 'now'}")
            if key == "after":
                self.worker.stopping = True
            else:
                self.worker.abandoned = True
        box.chosen.connect(act)
        self.show_popup("Stop?", "The runs that count stay. You can go on with the series later.", self.focusWidget(), box,
                        [("A", "Stop")])

    # --- The results --------------------------------------------------------------------------------------------

    def _found(self, key: str) -> Series | None:
        return next((series for series in self.series if series.id == key), None)

    def pick(self, key: str) -> None:
        """In or out of Compare. A third one takes the place of the first; a series of another game begins anew."""
        series = self._found(key)
        if series is None:
            return
        if key in self.picks:
            self.picks.remove(key)
        elif not series.counted:
            self.results_pane.status.problem("No run of this series counts.")
            return
        else:
            self.picks = [pick for pick in self.picks if self._found(pick).game == series.game][-1:] + [key]
        self.fill_results()
        self.fill_compare()

    def open_result(self, key: str) -> None:
        series = self._found(key)
        if series is None:
            return
        rows = [("pick", "Out of Compare" if key in self.picks else "To Compare", glyphs.transfer)]
        if not (self.worker and self.worker.saved.id == key):
            rows.append(("delete", "Delete", glyphs.delete))
        box = Choices(rows)

        def act(what: str) -> None:
            self.popup.dismiss()
            if what == "pick":
                self.pick(key)
            else:
                self.ask_delete(series)
        box.chosen.connect(act)
        self.show_popup(series.game, detail(series, restarts.read(places.runs(), series)), self.focusWidget(), box, [("A", "Choose")])

    def ask_delete(self, series: Series) -> None:
        box = Choices([("yes", "Delete", glyphs.delete)])

        def act(_key: str) -> None:
            self.popup.dismiss()
            try:
                history.delete(places.runs(), series)
            except OSError as error:
                self.results_pane.status.problem(f"It was not deleted: {private(str(error))}")
                return
            applog.change(f"A series of {series.game} was deleted.")
            self.refresh()
            self.enter_pane(self.results_pane)
        box.chosen.connect(act)
        self.show_popup("Delete?", f"{series.game}, {report.when(series)}, {series.label}. Its runs and readings go too.",
                        self.focusWidget(), box, [("A", "Delete")])

    def ask_share(self) -> None:
        """X on Compare: the comparison as a picture, on the clipboard or as a web page."""
        if self.pair() is None:
            return
        box = Choices([("picture", "Picture", glyphs.picture), ("copy", "Copy", glyphs.layers), ("page", "Web page", glyphs.log)])

        def act(key: str) -> None:
            self.popup.dismiss()
            if (found := self.pair()) is None:
                return
            if key == "copy":
                QApplication.clipboard().setPixmap(picture(found))
                self.compare_pane.status.done("The picture is on the clipboard. Paste it where you want it.")
            else:
                self.save(found, ".png" if key == "picture" else ".html")
        box.chosen.connect(act)
        self.show_popup("Share", "", self.focusWidget(), box, [("A", "Choose")])

    def save(self, found: tuple[Series, Series], kind: str) -> None:
        """The comparison on the Desktop, and Explorer with it."""
        desktop = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DesktopLocation))
        target = desktop / f"Benchmark-{datetime.now():%Y%m%d-%H%M%S}{kind}"
        try:
            if kind == ".html":
                target.write_text(report.page(*found), encoding="utf-8")
            elif not picture(found).save(str(target), "PNG"):
                raise OSError(f"{target} could not be written")
        except OSError as error:
            self.compare_pane.status.problem(f"The comparison was not saved: {private(str(error))}")
            return
        applog.result("The comparison is on the Desktop.")
        self.compare_pane.status.done(f"{target.name} is on the Desktop.", target.name)
        show_in_folder(target)

    # --- The panes and the buttons ------------------------------------------------------------------------------

    def show_pane(self, pane: Pane) -> None:
        self.panes.setCurrentWidget(pane)
        self.update_legend()

    def enter_pane(self, pane: Pane) -> None:
        if pane is self.run_pane:
            if self.worker:
                self.ask_stop()
            else:
                self.cards[self.games_pane].setFocus()
                self.enter_pane(self.games_pane)
        elif pane in (self.games_pane, self.results_pane) and (first := pane.list.first()):
            first.setFocus()

    def on_x(self) -> None:
        if self.panes.currentWidget() is self.compare_pane:
            self.ask_share()
        elif self.panes.currentWidget() is self.results_pane and (key := self.results_pane.list.focused()):
            self.pick(key)

    def update_legend(self) -> None:
        """The pane's buttons, then core's Menu Info, B Back and View Exit (the suite's rule)."""
        if not hasattr(self, "legend"):
            return
        pane, inside, items = self.panes.currentWidget(), self.can_go_back(), []
        if pane is self.games_pane:
            items = [("A", "Start" if inside else "Open")]
        elif pane is self.run_pane:
            items = [("A", "Stop" if self.worker else "Games")]
        elif pane is self.results_pane:
            items = [("A", "Open"), *([("X", "Compare")] if inside else [])]
        elif self.pair():
            items = [("X", "Share")]
        self.legend.set_items([*items, ("Y", "Refresh"), *self.common_items()])

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt override)
        self.status_timer.stop()
        self.alert.stop()
        if self.worker:
            self.worker.cancelled = True
            places.running().unlink(missing_ok=True)        # its thread ends with the app
        super().closeEvent(event)
