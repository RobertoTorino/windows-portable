# SPDX-License-Identifier: GPL-3.0-or-later
"""The window (main_window.py): it fits the handheld's screen, shows what was recorded, searches it, turns the recorder on
and off, leaves lines out, and changes the settings the recorder follows."""

from __future__ import annotations

import re
import time
import zipfile

import pytest
from PyQt6.QtCore import QStandardPaths

from bc250_core import portable
from bc250_core.gamepad import Gamepad
from bc250_core.portable import BACK, EXIT
from bc250_core.portable import INFO as MENU_INFO
from logwatch_manager import APP_ID, APP_NAME, EXE_NAME, INFO, LOGO_PATH, ROOT, __version__, ignored, main_window, options, places, store
from logwatch_manager.records import CRITICAL, ERROR, INFO as PLAIN, WARNING, Record, own


class FakePad:
    def events(self):
        return []

    def close(self):
        pass

    def names(self):
        return []


class FakeRecorder:
    def __init__(self):
        self.on, self.told, self.problem = False, [], ""

    def running(self):
        return self.on

    def turn_on(self):
        self.on = not self.problem
        return self.problem

    def turn_off(self):
        self.on = False
        return ""

    def tell(self, word):
        self.told.append(word)
        return self.on


@pytest.fixture
def recorded():
    now = time.time() - 30
    store.Store(places.days()).add([
        Record(now - 60, ERROR, "system", "game.exe", "Application Error 1000: game.exe", "Crashed in d3d12.dll"),
        Record(now, ERROR, "system", "game.exe", "Application Error 1000: game.exe", "Crashed in d3d12.dll"),
        Record(now - 5, CRITICAL, "system", "Windows", "Kernel-Power 41: ", "Stopped without a normal shutdown"),
        *[Record(now - n, PLAIN, "system", "Service", "Service 1: the same line") for n in range(7)],
        Record(now - 2, WARNING, "games", "RPCS3", "E 0:00 no shader"),
        own("Game Loader", PLAIN, "ACTION | Play: a game", now - 1)])
    return now


@pytest.fixture
def window(qapp, recorded):
    made = MainWindow = main_window.MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: (82, False),
                                               recorder=FakeRecorder(), threaded=False)
    portable.scale((1280, 720))
    made.show_keyboard = lambda: None
    made.resize(1280, 720)
    made.show()
    made.activateWindow()
    qapp.processEvents()
    made.start()
    qapp.processEvents()
    yield made
    MainWindow.close()


def texts(pane):
    return [row.text() for row in pane.list.pills.values()]


def pane_of(window, name, qapp):
    pane = getattr(window, f"{name}_pane")
    window.cards[pane].setFocus()
    qapp.processEvents()
    assert window.panes.currentWidget() is pane
    return pane


def test_it_fits_the_screen_on_every_card(window, qapp):
    assert window.minimumSizeHint().height() <= 720 and window.minimumSizeHint().width() <= 1280
    for name in ("findings", "search", "recorder", "ignored", "settings"):
        pane_of(window, name, qapp)
        assert window.size().width() == 1280 and window.size().height() == 720
        assert MENU_INFO in window.legend.items and window.legend.items[-1] == EXIT


def test_the_findings_once_with_their_times(window, qapp):
    found = texts(window.findings_pane)
    assert len(found) == 2 and any("Crashed in d3d12.dll" in text and text.endswith("×2") for text in found)
    window.enter_pane(window.findings_pane)
    assert BACK in window.legend.items and ("A", "Lines around it") in window.legend.items
    window.act("accept")
    qapp.processEvents()
    assert window.panes.currentWidget() is window.search_pane and "± 1 min" in window.search_pane.summary.short.text()
    assert len(window.lines) == 12


def test_a_search_groups_filters_and_counts(window, qapp):
    pane = pane_of(window, "search", qapp)
    assert len(texts(pane)) == 5 and any(text.endswith("×7") for text in texts(pane))
    pane.type()
    assert pane.editing
    pane.field.setText("same line")
    pane.field.returnPressed.emit()
    assert not pane.editing and pane.row.text() == "same line" and len(texts(pane)) == 1 and pane.status.short.text() == "7"
    pane.type()
    window.on_back()                                                    # B leaves the field and searches nothing
    assert not pane.editing and pane.words == "same line"
    pane.words = ""
    window.act("next")
    assert window.source == "system" and len(texts(pane)) == 3
    window.act("x")
    rows = window.popup.content.rows
    rows["least"].activated.emit()
    rows["group"].activated.emit()
    assert rows["least"].text() == "From WARNING up" and rows["group"].text().endswith("off")
    window.act("back")
    assert window.least == WARNING and len(texts(pane)) == 3 and not any("×" in text for text in texts(pane))


def test_nothing_that_was_searched_is_in_the_log(window, qapp, caplog):
    with caplog.at_level("INFO", APP_ID):
        pane = pane_of(window, "search", qapp)
        pane.type()
        pane.field.setText("my secret")
        pane.field.returnPressed.emit()
    assert "0 lines found" in caplog.text and "secret" not in caplog.text


def test_a_line_is_left_out_and_recorded_again(window, qapp):
    pane = pane_of(window, "search", qapp)
    key = next(key for key, row in pane.list.pills.items() if "no shader" in row.text())
    window.open_line(key)
    assert "RPCS3" in window.popup.findChildren(portable.QLabel)[0].text() and "no shader" in window.popup.text.toPlainText()
    window.popup.content.rows["known"].activated.emit()
    [entry] = ignored.read(window.ignored_file)
    assert entry.why == ignored.KNOWN and window.recorder.told == ["changed"]
    window.open_line(key)
    assert "again" in window.popup.content.rows
    window.act("back")
    pane = pane_of(window, "ignored", qapp)
    assert len(texts(pane)) == 1
    window.enter_pane(pane)
    window.act("accept")
    assert ignored.read(window.ignored_file) == [] and texts(pane) == []


def test_the_recorder_goes_on_and_off(window, qapp):
    pane = pane_of(window, "recorder", qapp)
    assert pane.values["Recorder"].text() == "Off" and pane.values["CRITICAL"].text() == "1"
    assert ("A", "Turn on") in window.legend.items
    window.act("accept")
    assert pane.values["Recorder"].text() == "On" and ("A", "Turn off") in window.legend.items
    window.act("accept")
    window.recorder.problem = "It did not start."
    window.act("accept")
    assert window.popup is not None and "did not start" in pane.status.text() and pane.values["Recorder"].text() == "Off"


def test_the_zip_is_on_the_desktop(window, qapp, tmp_path, monkeypatch):
    shown = []
    monkeypatch.setattr(QStandardPaths, "writableLocation", lambda _place: str(tmp_path))
    monkeypatch.setattr(main_window, "show_in_folder", shown.append)
    pane = pane_of(window, "recorder", qapp)
    window.act("x")
    [made] = tmp_path.glob("Logwatch-*.zip")
    assert shown == [made] and pane.status.short.text() == made.name
    with zipfile.ZipFile(made) as archive:
        assert "findings.txt" in archive.namelist() and any(name.endswith(".jsonl") for name in archive.namelist())


def test_the_settings_are_what_the_recorder_reads(window, qapp):
    pane = pane_of(window, "settings", qapp)
    window.enter_pane(pane)
    window.act("accept")                                                # Logging
    pane.list.pills["network"].activated.emit()
    pane.list.pills["notify"].activated.emit()
    read = options.read(main_window.Path(window.settings.fileName()))
    assert not read.full and "network" not in read.sources and not read.notify and window.recorder.told == ["changed"] * 3
    pane.list.pills["weeks"].activated.emit()                           # 4 weeks, and then 1: that deletes, so it asks
    assert options.read(main_window.Path(window.settings.fileName())).weeks == 4
    window.popup.content.rows["yes"].activated.emit()
    assert options.read(main_window.Path(window.settings.fileName())).weeks == 1


def test_purge_asks_and_works_without_a_recorder(window, qapp):
    pane = pane_of(window, "settings", qapp)
    pane.list.pills["purge"].activated.emit()
    assert store.totals(places.days()).lines == 12
    window.popup.content.rows["yes"].activated.emit()
    assert store.totals(places.days()).lines == 0 and texts(window.findings_pane) == []


def test_the_name_the_version_and_the_icons(window):
    assert INFO.app_id == APP_ID and INFO.name == APP_NAME and INFO.tag_prefix == "wp-logwatch-v"
    assert (ROOT / "VERSION").read_text(encoding="utf-8").strip() == __version__ and re.fullmatch(r"[\w-]+", EXE_NAME)
    assert LOGO_PATH.is_file() and (ROOT / "images" / f"{APP_ID}-128.png").is_file()
    assert window.header.version.text() == __version__
