# SPDX-License-Identifier: GPL-3.0-or-later
"""The window (main_window.py): the games in tabs and pages, a game started with its helper, the emulator installed first,
Recent, the details and Remove on a second press, the Emulators page, and what every app of the suite has."""

from __future__ import annotations

import re
import threading
import time
from pathlib import Path

import pytest

from PyQt6.QtWidgets import QLabel

from bc250_core import portable
from bc250_core.gamepad import Gamepad
from bc250_core.portable import BACK, EXIT, INFO as INFO_ITEM
from conftest import make_bios, make_disc, make_firmware, make_memstick, make_ps3_disc, make_ps3_firmware, make_ps3_pkg, make_ps4_pkg, make_ps2_disc, make_vita_game, make_vpk
from bc250_core import glyphs
from game_loader import APP_ID, APP_NAME, EXE_NAME, INFO, LOGO_PATH, ROOT, __version__
from game_loader.engines import EngineError, Pcsx2, Ppsspp, Rpcs3, ShadPs4, Vita3k, ps2_titles, runtime, vita3k_storage, ppsspp_install
from game_loader.main_window import MainWindow


class FakePad:
    def events(self):
        return []

    def close(self):
        pass

    def names(self):
        return []


class Psp(Ppsspp):
    """PPSSPP without a download and without a program: *there* is the version installed."""

    there, open, fails, needed = ppsspp_install.VERSION, False, "", ""

    def installed(self):
        return self.there

    def running(self):
        return self.open

    def needs(self):
        return self.needed

    def install(self, progress, say):
        progress(12_000_000)
        if self.fails:
            raise EngineError(self.fails)
        make_memstick(self.stick)
        self.there = self.version
        return self.version

    def remove(self):
        self.there = ""


class Process:
    pid = 4242
    code = None

    def poll(self):
        return self.code


class Bench:
    """The window with its engine, and what it started."""

    def __init__(self, qapp, tmp_path, games=1):
        self.qapp, self.home = qapp, tmp_path / "me" / "Games" / "PSP"
        for n in range(games):
            make_disc(self.home / f"g{n:02}.iso", f"Game {n:02}", f"ULUS{n:05}", pictures=n == 0)
        self.psp = Psp(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [])
        self.process, self.started, self.helpers, self.app = Process(), [], [], tmp_path / "app"
        self.window = self.open()

    def open(self):
        window = MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: (82, False), engines=[self.psp],
                            home=self.app, start=lambda command, cwd: self.started.append(command) or self.process,
                            beside=lambda system, pid: self.helpers.append((system, pid)),
                            chip_parts=lambda: ["CPU 12% 48°", "GPU 7% 47°"])
        portable.scale((1280, 720))
        window.resize(1280, 720)
        window.show()
        window.activateWindow()
        self.qapp.processEvents()
        window.start()
        self.window = window
        self.settle()
        return window

    def settle(self):
        end = time.monotonic() + 10
        while time.monotonic() < end:
            # A worker is no longer busy just before it hands over its result, so its thread (_Worker._run) must end too
            working = any(thread.name.endswith("(_run)") for thread in threading.enumerate())
            self.qapp.processEvents()
            if not (working or self.window.looker.busy or self.window.worker.busy):
                return
            time.sleep(0.005)
        raise AssertionError("the work did not end")

    def press(self, *actions):
        for action in actions:
            self.window.act(action)
            self.settle()

    def end(self, code=0, seconds=60):
        self.window.playing[1].began -= seconds
        self.process.code = code
        self.window.check_game()
        self.settle()

    def box(self):
        """The words of the box that opened by itself, closed again."""
        text = self.window.popup.text.toPlainText()
        self.press("back")
        assert self.window.popup is None
        return text

    def titles(self):
        return [tile.entry.game.title for tile in self.window.tiles if not tile.isHidden()]


@pytest.fixture
def bench(qapp, tmp_path):
    made = []

    def make(**more):
        made.append(Bench(qapp, tmp_path, **more))
        return made[-1]
    yield make
    for one in made:
        one.window.close()


def test_a_game_starts_with_its_helper_and_is_recent_after(bench):
    b = bench(games=2)
    w = b.window
    assert w.tabs.current == "psp" and b.titles() == ["Game 00", "Game 01"]      # nothing played yet: the first system
    assert w.legend.items == [("A", "Play"), ("X", "Details"), ("Y", "Look for games"), ("☰", "Emulators"), EXIT]
    b.press("right", "accept")
    assert b.started == [b.psp.command(w.shelf.entries[1].game)] and b.helpers == [("psp", 4242)]
    assert w.strip.line.status.glyph is glyphs.play and "Game 01 is starting" in w.said.text
    b.press("accept")
    assert len(b.started) == 1 and "still running" in b.box()                   # a second press starts nothing
    assert not w.can_restart()
    b.end(seconds=125)
    assert w.playing is None and w.can_restart() and w.current.title == "Game 01"
    assert w.strip.line.status.glyph is glyphs.clock and w.strip.line.short.text() == "today" and w.shelf.seconds(w.current) == 125
    w.close()
    w = b.open()
    assert w.tabs.current == "recent" and b.titles() == ["Game 01"]


def test_the_settings_are_written_before_the_game(bench):
    b = bench()
    ini = b.psp.stick / "PSP" / "SYSTEM" / "ppsspp.ini"
    b.press("accept")
    assert "CheckForNewVersion = False" in ini.read_text(encoding="utf-8-sig")


def test_a_game_that_stops_at_once_says_so(bench):
    b = bench()
    b.press("accept")
    b.end(code=1, seconds=1)
    assert "stopped right after its start" in b.box()


def test_the_emulator_is_installed_first(bench):
    b = bench()
    b.psp.there = ""
    b.window.refresh()
    b.window.update_legend()
    assert b.window.legend.items[0] == ("A", "Install and play")
    b.press("accept")
    assert b.psp.there == b.psp.version and len(b.started) == 1


def test_an_install_that_fails_starts_nothing(bench):
    b = bench()
    b.psp.there, b.psp.fails = "", "no network"
    b.press("accept")
    assert b.started == [] and "could not be installed: no network" in b.box()
    assert not b.window.busy


def test_what_keeps_a_game_from_starting(bench):
    b = bench()
    b.psp.open = True
    b.press("accept")
    assert "already open" in b.box()
    b.psp.open, b.psp.needed, b.psp.needs_help, b.psp.there = False, "BIOS", "Put it there.", ""
    b.press("accept")                                           # said before a download that would not help yet
    assert b.box() == "PSP games need the BIOS. Put it there." and not b.psp.there
    b.psp.there = b.psp.version
    b.window.show_tab()
    assert b.window.tiles[0].badge == "Needs BIOS"
    b.psp.needed = ""
    (b.home / "g00.iso").unlink()
    b.press("accept")
    assert "no longer there" in b.box() and b.started == []


def test_a_tile_shows_the_picture_or_the_title(bench):
    b = bench(games=2)
    assert [tile.has_picture() for tile in b.window.tiles[:2]] == [True, False]


def test_the_pages(bench):
    b = bench(games=14)
    w = b.window
    assert len(b.titles()) == 12 and (w.marker.page, w.marker.pages) == (0, 2) and not w.marker.isHidden()
    w.tiles[5].setFocus()
    b.press("right")                                    # past the edge of the first row
    assert w.page == 1 and b.titles() == ["Game 12", "Game 13"] and w.current.title == "Game 12"
    b.press("left")
    assert w.page == 0 and w.current.title == "Game 05"
    b.press("down")
    assert w.current.title == "Game 11"


def test_an_empty_tab_says_where_the_games_go(bench):
    b = bench(games=0)
    w = b.window
    assert not w.empty.isHidden() and w.empty.symbol.glyph is glyphs.folder and w.strip.isHidden() and w.current is None
    assert w.legend.items == [("X", "Info"), ("Y", "Look for games"), ("☰", "Emulators"), EXIT]
    b.press("accept", "x")                              # no game to start: X is Info
    assert "Games\\PSP" in b.box().replace("/", "\\") and w.stack.currentWidget() is w.games_page
    make_disc(b.home / "new.iso", "New")
    b.press("y")
    assert b.titles() == ["New"] and w.empty.isHidden()
    b.press("previous")
    assert w.tabs.current == "recent" and w.empty.symbol.glyph is glyphs.clock
    b.press("x")
    assert "played last" in b.box()


def test_the_details_and_remove_on_the_second_press(bench):
    b = bench(games=2)
    w = b.window
    b.press("x")
    assert w.stack.currentWidget() is w.details and w.details.name.text() == "Game 00"
    assert dict(w.details.rows)["Number"] == "ULUS00000" and dict(w.details.rows)["Last played"] == "not yet"
    b.press("y")
    assert w.details.status.status.glyph is glyphs.delete and w.details.status.short.text().startswith("g00.iso (")
    assert ("Y", "Press again to delete") in w.legend.items and (b.home / "g00.iso").is_file()
    b.press("back")                                     # B is no second press
    assert w.stack.currentWidget() is w.games_page and w.asked == "" and w.current.title == "Game 00"
    b.press("x", "y", "y")
    assert not (b.home / "g00.iso").exists() and b.titles() == ["Game 01"]
    assert w.strip.line.status.glyph is glyphs.delete and w.strip.line.short.text() == "Game 00"


def test_play_from_the_details(bench):
    b = bench()
    b.press("x", "accept")
    assert len(b.started) == 1 and b.window.details.status.status.glyph is glyphs.play


def test_the_emulators_page(bench):
    b = bench()
    w = b.window
    b.press("menu")
    card = w.cards["psp"]
    assert w.stack.currentWidget() is w.emulators_page and card.hasFocus() and card.state == "Ready"
    assert card.line.status.glyph is glyphs.check and card.line.short.text() == b.psp.version
    assert w.legend.items == [("X", "Saves"), ("Y", "Remove"), INFO_ITEM, BACK, EXIT]
    b.press("menu")
    assert "PPSSPP plays your PSP games." in b.box()
    b.press("x")
    assert w.popup is not None
    b.press("back")
    assert w.popup is None and w.stack.currentWidget() is w.emulators_page
    b.press("y")
    assert b.psp.there and w.asked == "psp"
    b.press("y")
    assert b.psp.there == "" and card.state == "Not installed" and card.line.status.glyph is glyphs.save and w.legend.items[0] == ("A", "Install")
    b.press("accept")
    assert b.psp.there == b.psp.version and card.state == "Ready" and b.started == []
    b.psp.there = "1.19"
    w.refresh()
    assert card.state == "Update" and card.line.status.glyph is glyphs.refresh and w.legend.items[0] == ("A", "Update")
    b.press("back")
    assert w.stack.currentWidget() is w.games_page and w.current is not None


def test_nothing_is_removed_while_a_game_runs(bench):
    b = bench()
    b.press("accept", "x", "y")
    assert (b.home / "g00.iso").is_file() and "still running" in b.box()
    b.press("back", "menu", "y")
    assert b.psp.there and "still running" in b.box()


def test_the_window_fits_the_handhelds_screen(bench):
    b = bench(games=14)
    for actions in ((), ("x",), ("back", "menu")):
        b.press(*actions)
        assert b.window.minimumSizeHint().height() <= 720 and b.window.height() == 720


def test_the_window_opens_with_the_suites_header(bench):
    window = bench().window
    assert window.header.title.text() == APP_NAME and window.header.version.text() == __version__
    assert re.fullmatch(r"\w+day \d\d/\d\d/\d{4}  \|  \d\d:\d\d", window.header.status.text())
    assert window.header.second.text() == "CPU 12% 48°  |  GPU 7% 47°  |  82%"


def test_view_exits_and_asks_while_busy(bench, monkeypatch):
    window = bench().window
    closed = []
    monkeypatch.setattr(window, "close", lambda: closed.append(True))
    window.act("back")
    assert closed == []
    window.job = "install"
    window.job_engine = window.engines["psp"]
    window.act("view")
    assert closed == [] and window.strip.line.status.glyph is glyphs.leave
    assert window.legend.items[-1] == ("⧉", "Press again to exit")
    window.act("view")
    assert closed == [True]
    window.job = ""
    monkeypatch.undo()


def test_the_window_holds_no_sentences(bench):
    """Only names and numbers beside the symbols; the words are behind Info (owner, 27-12-2026)."""
    b = bench(games=2)
    w = b.window
    seen = []
    for actions in ((), ("x",), ("y",), ("back", "menu"), ("y",), ("back", "previous")):
        b.press(*actions)
        seen += [label.text() for label in w.findChildren(QLabel) if label.isVisible() and not w.legend.isAncestorOf(label)]
    assert seen and [text for text in seen if re.search(r"[a-z]{2}\. |[a-z]\.$", text)] == []


def test_a_download_shows_how_far_it_is(bench):
    w = bench().window
    w.job, w.job_engine, w.got = "install", w.engines["psp"], 12_000_000
    w.refresh()
    size = w.engines["psp"].release.size
    line = w.strip.line
    assert line.status.glyph is glyphs.save and line.short.text() == f"PPSSPP  12 / {size / 1e6:.0f} MB"
    assert not line.bar.isHidden() and line.bar.part == pytest.approx(12e6 / size)
    w.job, w.job_engine = "", None
    w.refresh()
    assert line.bar.isHidden()


def test_version_is_the_single_source():
    assert (ROOT / "VERSION").read_text(encoding="utf-8").strip() == __version__ == INFO.version


def test_icons_are_beside_the_package():
    assert LOGO_PATH.is_file() and LOGO_PATH.name == f"{APP_ID}.webp"
    assert (ROOT / "images" / f"{APP_ID}-128.png").is_file()
    assert re.fullmatch(r"[A-Za-z0-9-]+", EXE_NAME) and Path(ROOT).name == "loader"


class Ps2(Pcsx2):
    """PCSX2 without a download and without a program."""

    there = ""

    def installed(self):
        return self.there

    def running(self):
        return False

    def install(self, progress, say):
        path = ps2_titles.path_of(self.home)
        path.parent.mkdir(parents=True)
        path.write_text('SLUS-21553:\n  name: "Lumines Plus"\n', encoding="utf-8")
        self.there = self.version
        return self.version


def test_a_ps2_game_from_no_bios_to_its_title(qapp, tmp_path):
    """The first look opens a system that has games; the BIOS is asked for before the download; PCSX2 brings the title."""
    started, me = [], tmp_path / "me"
    make_ps2_disc(me / "Games" / "PS2" / "disc.iso", "SLUS_215.53")
    engines = [Psp(tmp_path / "psp", user_home=me, drives=lambda: []), Ps2(tmp_path / "ps2", user_home=me, drives=lambda: [])]
    b = Bench.__new__(Bench)
    b.qapp = qapp
    b.window = MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: None, engines=engines,
                          home=tmp_path / "app", start=lambda command, cwd: started.append(command) or Process(),
                          beside=lambda system, pid: None, chip_parts=lambda: [])
    b.window.show()
    b.window.start()
    b.settle()
    assert b.window.tabs.current == "ps2" and b.titles() == ["disc"] and b.window.tiles[0].badge == "Needs BIOS"
    b.press("accept")
    assert "Games\\PS2\\BIOS" in b.box() and not engines[1].there and not started
    make_bios(me / "Games" / "PS2" / "BIOS")
    b.press("accept")
    b.settle()
    assert started[0][-1].endswith("disc.iso") and b.titles() == ["Lumines Plus"]
    assert (tmp_path / "ps2" / "bios" / "SCPH-70012.bin").is_file()
    b.window.close()


class Vita(Vita3k):
    """Vita3K without a download and without a program."""

    there, fails = Vita3k.release.version, ""

    def installed(self):
        return self.there

    def running(self):
        return False

    def add(self, game, say, key=""):
        if self.fails:
            raise EngineError(self.fails)
        vita3k_storage.remember(self.home, game.file)
        folder = make_vita_game(self.storage, game.title, game.code)
        return next(own for own in self.games() if own.file == folder)


def test_a_vita_game_is_installed_and_starts(qapp, tmp_path, monkeypatch):
    """A new game says so; A installs it and starts it; its install file goes on a second press and the game stays."""
    monkeypatch.setattr(runtime, "missing", lambda names: [])
    started, me = [], tmp_path / "me"
    path = make_vpk(me / "Games" / "Vita" / "a.vpk", "Lumines", "PCSB00001")
    vita = Vita(tmp_path / "vita", user_home=me, drives=lambda: [])
    make_firmware(vita.storage)
    b = Bench.__new__(Bench)
    b.qapp, b.process = qapp, Process()
    b.window = w = MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: None, engines=[vita],
                              home=tmp_path / "app", start=lambda command, cwd: started.append(command) or b.process,
                              beside=lambda system, pid: None, chip_parts=lambda: [], copied=lambda: "")
    w.show()
    w.start()
    b.settle()
    assert w.tiles[0].badge == "New" and w.legend.items[0] == ("A", "Install and play")
    vita.fails = "it may be damaged"
    b.press("accept")
    assert started == [] and "could not be installed: it may be damaged." in b.box() and not w.busy
    vita.fails = ""
    b.press("accept")
    b.settle()
    assert started == [[str(vita.program()), "-r", "PCSB00001"]] and w.tiles[0].badge == ""
    b.end()
    assert b.titles() == ["Lumines"] and w.current.file.name == "PCSB00001"
    b.press("x")
    assert ("X", "Delete install files") in w.legend.items
    b.press("x")
    assert path.is_file() and w.details.status.short.text().startswith("a.vpk (")
    b.press("x")
    assert not path.exists() and w.details.status.status.glyph is glyphs.check and w.current.file.is_dir()
    assert not any(button == "X" for button, _text in w.legend.items)
    b.press("y", "y")
    assert not w.shelf.entries and not (vita.storage / "ux0" / "app" / "PCSB00001").exists()
    w.close()


class Ps3(Rpcs3):
    """RPCS3 without a download and without a program."""

    def installed(self):
        return self.version

    def running(self):
        return False


def test_a_ps3_game_that_cannot_start_says_why(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "missing", lambda names: [])
    started, home = [], tmp_path / "me" / "Games" / "PS3"
    ps3 = Ps3(tmp_path / "ps3", user_home=tmp_path / "me", drives=lambda: [])
    make_ps3_firmware(ps3.home)
    make_ps3_disc(home / "Demon", "Demon", "BLUS30443", sfb=b"")
    make_ps3_pkg(home / "patch.pkg", "?", "BLUS30444", 4, 0x10)
    b = Bench.__new__(Bench)
    b.qapp, b.process = qapp, Process()
    b.window = w = MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: None, engines=[ps3],
                              home=tmp_path / "app", start=lambda command, cwd: started.append(command) or b.process,
                              beside=lambda system, pid: None, chip_parts=lambda: [], copied=lambda: "")
    w.show()
    w.start()
    b.settle()
    assert b.titles() == ["Demon", "patch (update)"] and [tile.badge for tile in w.tiles[:2]] == ["", "New"]
    b.press("accept")
    assert "no valid PS3_DISC.SFB" in b.box()
    (home / "Demon" / "PS3_DISC.SFB").write_bytes(b".SFB")
    b.press("right", "accept")
    assert "Install its game first" in b.box() and started == []
    b.press("left", "accept")
    assert started and started[0][1:3] == ["--no-gui", "--fullscreen"]
    w.close()


class Ps4(ShadPs4):
    """shadPS4 without a download and without a program."""

    def installed(self):
        return self.version

    def running(self):
        return False


def test_a_ps4_package_is_unpacked_and_starts(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "missing", lambda names: [])
    started, home = [], tmp_path / "me" / "Games" / "PS4"
    make_ps4_pkg(home / "flow.pkg", "Flow", "CUSA00003")
    ps4 = Ps4(tmp_path / "ps4", user_home=tmp_path / "me", drives=lambda: [])
    b = Bench.__new__(Bench)
    b.qapp, b.process = qapp, Process()
    b.window = w = MainWindow(gamepad=Gamepad(source_factory=FakePad), battery=lambda: None, engines=[ps4],
                              home=tmp_path / "app", start=lambda command, cwd: started.append(command) or b.process,
                              beside=lambda system, pid: None, chip_parts=lambda: [], copied=lambda: "")
    w.show()
    w.start()
    b.settle()
    assert b.titles() == ["Flow"] and w.tiles[0].badge == "New" and w.tiles[0].has_picture()
    b.press("accept")
    b.settle()
    assert started == [[str(ps4.program()), "-f", "true", "-g", str(home / "CUSA00003" / "eboot.bin")]]
    assert w.tiles[0].badge == ""
    w.close()
