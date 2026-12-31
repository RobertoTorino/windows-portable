# SPDX-License-Identifier: GPL-3.0-or-later
"""The window: its cards and panes with the series on the disk, a whole series on the fake handheld, stop, compare and delete;
it fits the handheld's screen, B goes back and View exits."""

from __future__ import annotations

import re

import pytest
from fake_game import FakeMachine

from PyQt6.QtGui import QImage
from PyQt6.QtWidgets import QApplication

from bc250_core import portable
from bc250_core.gamepad import Gamepad
from bc250_core.portable import EXIT
from game_benchmark import APP_ID, APP_NAME, EXE_NAME, INFO, LOGO_PATH, ROOT, __version__, games, history, panes, places
from game_benchmark.main_window import MainWindow
from game_benchmark.profiles import SOTTR
from test_numbers import made


RESTART = ('[{"time":1790000000,"provider":'
           '"Microsoft-Windows-Kernel-Power","id":41,"values":["278","0","0","0","0","0","0","0"]}]')


class FakePad:
    def events(self):
        return []

    def close(self):
        pass

    def names(self):
        return []


class Alert:
    def __init__(self) -> None:
        self.rings, self.on = 0, False

    def start(self) -> None:
        self.rings, self.on = self.rings + 1, True

    def stop(self) -> None:
        self.on = False


@pytest.fixture
def machine(tmp_path):
    return FakeMachine(tmp_path / "handheld")


@pytest.fixture
def two():
    """A series on Silent and one on Turbo."""
    found = [made("2026-12-28_10.00.00", "Silent", [50, 51, 52, 53], 13), made("2026-12-28_11.00.00", "Turbo", [70, 71, 72, 73])]
    for series in found:
        history.save(places.runs(), series)
    return found


def make(qapp, machine=None, there=(SOTTR.title,)):
    window = MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: (82, False), machine=machine or FakeMachineless(),
                        source=lambda profile: "GOG" if profile.title in there else games.NOT_INSTALLED, alert=Alert(), threaded=False)
    portable.scale((1280, 720))
    window.resize(1280, 720)
    window.show()
    qapp.processEvents()
    window.start()
    return window


class FakeMachineless:
    def restart_events(self, since):
        return RESTART

    def boot(self):
        return "boot-0"

    def check(self, sized=True):
        return []


def test_the_window_opens_with_the_suites_header(qapp):
    window = make(qapp)
    assert window.header.title.text() == APP_NAME and window.header.version.text() == __version__
    assert re.fullmatch(r"\w+day \d\d/\d\d/\d{4}  \|  \d\d:\d\d  \|  82%", window.header.status.text())
    assert window.legend.items[0] == ("A", "Open") and window.legend.items[-1] == EXIT
    window.close()


def test_the_window_fits_the_handhelds_screen(qapp):
    window = make(qapp)
    assert window.minimumSizeHint().height() <= 720 and window.height() == 720
    window.close()


def test_b_goes_back_and_view_exits(qapp, monkeypatch):
    """The suite's buttons: B goes back (with nowhere to go, nothing happens) and View exits the app."""
    window = make(qapp)
    closed = []
    monkeypatch.setattr(window, "close", lambda: closed.append(True))
    monkeypatch.setattr(window, "isActiveWindow", lambda: True)
    window.on_action("back")
    qapp.processEvents()
    assert closed == []
    window.on_action("view")
    assert closed == [True]


def test_a_whole_series_from_the_games_to_the_results(qapp, machine):
    window = make(qapp, machine)
    machine.not_right = ["The screen is 1280 x 720."]
    assert window.games_pane.list.pills[SOTTR.title].text() == f"{SOTTR.title}   GOG"
    window.open_game(SOTTR.title)
    assert "• The screen is 1280 x 720." in window.popup.text.toPlainText()
    window.popup.content.chosen.emit("new")
    assert window.worker is None and window.run_pane.status.text() == "5 runs count." and machine.runs == 6
    assert window.panes.currentWidget() is window.run_pane and not window.isMinimized()
    assert "74.5 FPS   Turbo, charger" in next(iter(window.results_pane.list.pills.values())).text()
    assert not window.run_pane.rows[4][0].isHidden() and window.run_pane.rows[5][0].isHidden()
    window.close()


def test_a_series_that_stopped_goes_on(qapp, machine):
    machine.frozen_run = 3
    window = make(qapp, machine)
    window.open_game(SOTTR.title)
    assert list(window.popup.content.rows) == ["new"]
    window.popup.content.chosen.emit("new")
    assert "Run 2 hung" in window.run_pane.status.text()
    machine.frozen_run = None
    window.open_game(SOTTR.title)
    assert list(window.popup.content.rows) == ["on", "new"] and window.games_pane.list.pills[SOTTR.title].text().endswith("1 of 5")
    window.popup.content.chosen.emit("on")
    assert len(window.series) == 1 and window.series[0].left == 0
    window.close()


def test_a_new_series_leaves_the_one_that_stopped(qapp, machine):
    machine.frozen_run = 3
    window = make(qapp, machine)
    window.open_game(SOTTR.title)
    window.popup.content.chosen.emit("new")
    machine.frozen_run, machine.clock = None, machine.clock + 100
    window.open_game(SOTTR.title)
    window.popup.content.chosen.emit("new")
    assert len(window.series) == 2 and not window.series[1].open
    window.close()


def test_a_game_that_is_not_there_says_how_to_get_it(qapp):
    window = make(qapp, there=())
    window.open_game(SOTTR.title)
    assert "Install it from GOG or Steam" in window.games_pane.status.text() and window.worker is None
    window.close()


def test_your_hand_and_the_stop(qapp, machine):
    window = make(qapp, machine)
    machine.by_hand_after = 10**9
    seen = []

    def stop() -> None:
        window.enter_pane(window.run_pane)
        seen.append((window.alert.rings, window.run_pane.status.short.text(), window.legend.items[0]))
        window.popup.content.chosen.emit("now")
    window.alert.start = lambda: (setattr(window.alert, "rings", 1), stop())
    window.open_game(SOTTR.title)
    window.popup.content.chosen.emit("new")
    assert seen == [(1, "Your hand is needed", ("A", "Stop"))] and window.run_pane.status.text().startswith("Stopped by hand")
    window.close()


def test_the_sound_goes_on_until_the_run_starts(qapp, machine):
    window = make(qapp, machine)
    machine.by_hand_after = 10**9
    seen, wait = [], machine.sleep

    def sleep(seconds: float) -> None:
        if window.alert.on and len(seen) < 3:
            seen.append(window.popup.text.toPlainText().splitlines()[1])
            machine.by_hand_after = machine.waits + 5
        wait(seconds)
    machine.sleep = sleep
    window.open_game(SOTTR.title)
    window.popup.content.chosen.emit("new")
    assert len(seen) == 3 and seen[0].startswith("1. ") and window.popup is None and not window.alert.on
    assert window.run_pane.status.text() == "5 runs count."
    window.close()


def test_compare_takes_the_two_newest_or_the_two_chosen(qapp, two, tmp_path, monkeypatch):
    window = make(qapp)
    assert [series.id for series in window.pair()] == [series.id for series in two]
    assert window.compare_pane.bars.names == ["avg", "low1", "per_watt"]
    for series in reversed(two):
        window.pick(series.id)
    assert [series.id for series in window.pair()] == [series.id for series in reversed(two)]
    window.pick(two[0].id)
    assert window.picks == [two[1].id]
    window.cards[window.compare_pane].setFocus()
    window.panes.grab()                                                 # the bars are painted
    from game_benchmark import main_window
    monkeypatch.setattr(main_window.QStandardPaths, "writableLocation", lambda *_a: str(tmp_path))
    monkeypatch.setattr(main_window, "show_in_folder", lambda _path: True)
    monkeypatch.setattr(window, "isActiveWindow", lambda: True)
    for key in ("page", "picture", "copy"):
        window.on_action("x")
        window.popup.content.chosen.emit(key)
    assert len(list(tmp_path.glob("Benchmark-*.html"))) == 1
    saved = QImage(str(next(tmp_path.glob("Benchmark-*.png"))))
    assert saved.width() == portable.px(panes.WIDE) and saved.height() > 200
    assert QApplication.clipboard().image().size() == saved.size() and "clipboard" in window.compare_pane.status.text()
    window.close()


def test_without_a_pair_there_is_nothing_to_share(qapp):
    window = make(qapp)
    window.ask_share()
    assert window.popup is None
    window.close()


def test_a_series_is_deleted_after_a_question(qapp, two):
    window = make(qapp)
    window.open_result(two[0].id)
    told = window.popup.text.toPlainText()
    assert "Mode: Silent" in told and "GPU: 70 °C" in told
    window.popup.content.chosen.emit("delete")
    assert len(window.series) == 2 and "Its runs and readings go too." in window.popup.text.toPlainText()
    window.popup.content.chosen.emit("yes")
    assert [series.id for series in window.series] == [two[1].id] and window.pair() is None
    window.close()


def test_a_series_the_app_was_closed_in_is_told(qapp, two):
    two[1].busy, two[1].boot, two[1].runs[-1].counts, two[1].runs[-1].state = True, "boot-9", False, history.RUNNING
    history.save(places.runs(), two[1])
    window = make(qapp)
    told = window.games_pane.status.text()
    assert "the handheld restarted during a series" in told and "blue screen 0x116" in told
    file, = places.runs().glob(f"{two[1].id}-restart-*.txt")
    window.open_result(two[1].id)
    assert "blue screen 0x116" in window.popup.text.toPlainText()
    window.popup.dismiss()
    history.delete(places.runs(), two[1])
    assert not file.exists()
    window.close()


def test_a_series_the_app_was_closed_in_has_no_restart(qapp, two):
    two[1].busy, two[1].boot = True, "boot-0"
    history.save(places.runs(), two[1])
    window = make(qapp)
    assert "the app closed during a series" in window.games_pane.status.text() and not list(places.runs().glob("*-restart-*"))
    window.close()


def test_version_is_the_single_source():
    assert (ROOT / "VERSION").read_text(encoding="utf-8").strip() == __version__ == INFO.version


def test_icons_are_beside_the_package():
    assert LOGO_PATH.is_file() and LOGO_PATH.name == f"{APP_ID}.webp"
    assert (ROOT / "images" / f"{APP_ID}-128.png").is_file()
    assert re.fullmatch(r"[A-Za-z0-9-]+", EXE_NAME)
