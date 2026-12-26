# SPDX-License-Identifier: GPL-3.0-or-later
"""PS Vita games and Vita3K: the scan of both places, the firmware, a game installed before it starts, what removing takes,
Vita3K's settings, and its library window. Vita3K itself is a stand-in here."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from bc250_core import play
from conftest import (game_pictures, make_dump, make_firmware, make_pkg, make_vita_game, make_vpk, vita_sfo)
from game_loader.engines import EngineError, Game, Vita3k, runtime, vita3k_config, vita3k_install, vita3k_storage, vita_games

KEY = "KO5ifR1dQ+d7BQDZk0Jk="


class Fake:
    """Vita3K as the app sees it: what it writes when it gets a file."""

    def __init__(self, engine):
        self.engine, self.calls, self.refuses = engine, [], False

    def quiet(self, home, *args):
        self.calls.append(args)
        if self.refuses:
            return
        if args[0] == "--firmware":
            make_firmware(self.engine.storage, "sa0" if "font" in args[1].lower() else "vs0")
        else:
            make_vita_game(self.engine.storage, "Packed", "PCSB00003")

    def take(self, home, content):
        self.calls.append(("take", content.name))
        if self.refuses:
            return
        game = vita_games._read(content)
        if game.extra:                              # as build 4282 does: in the game's folder, with the archive's times
            sfo = self.engine.storage / "ux0" / "app" / game.title_id / "sce_sys" / "param.sfo"
            sfo.write_bytes(vita_sfo(game.title, game.title_id, "gp") + b"\0")
            os.utime(sfo, (1, 1))
        else:
            make_vita_game(self.engine.storage, game.title, game.title_id)


@pytest.fixture
def vita(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "missing", lambda names: [])
    engine = Vita3k(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [tmp_path / "card"])
    (tmp_path / "emulator").mkdir()
    engine.fake = Fake(engine)
    monkeypatch.setattr(vita3k_install, "run_quiet", engine.fake.quiet)
    monkeypatch.setattr(vita3k_install, "take", engine.fake.take)
    return engine


def home_of(tmp_path) -> Path:
    return tmp_path / "me" / "Games" / "Vita"


def put_firmware(tmp_path) -> None:
    for name, size in (("PSP2UPDAT.PUP", 100), ("fonts/PSP2UPDAT.PUP", 50)):
        path = home_of(tmp_path) / "Firmware" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x" * size)


def titles(engine) -> list[str]:
    return [game.title for game in engine.games()]


# The games

def test_the_games_in_the_storage_and_those_that_wait(tmp_path, vita):
    make_vita_game(vita.storage, "Lumines", "PCSB00001")
    home = home_of(tmp_path)
    make_vpk(home / "lumines.vpk", "Lumines", "PCSB00001")                          # installed: does not wait
    make_vpk(home / "packs" / "Tearaway.zip", "Tearaway", "PCSF00214")
    make_dump(home / "Gravity", "Gravity Rush", "PCSF00024")
    make_pkg(tmp_path / "card" / "Games" / "Vita" / "x.pkg", "PCSB00003", vita_sfo("Packed", "PCSB00003"))
    make_vpk(home / "patch.vpk", "Lumines", "PCSB00001", "gp")
    make_vpk(home / "Firmware" / "no.vpk", "Hidden", "PCSB00009")
    (home / "broken.vpk").write_bytes(b"no zip")
    games = {game.title: game for game in vita.games()}
    assert list(games) == ["Gravity Rush", "Lumines", "Lumines (update)", "Packed", "Tearaway"]
    assert not vita.waits(games["Lumines"]) and vita.waits(games["Tearaway"]) and games["Lumines"].version == "1.00"
    assert games["Packed"].code == "PCSB00003" and vita.takes_key(games["Packed"]) and not vita.takes_key(games["Tearaway"])


def test_a_package_that_does_not_name_its_game(tmp_path, vita):
    make_vita_game(vita.storage, "Lumines", "PCSB00001")
    make_pkg(home_of(tmp_path) / "thing.pkg", "PCSB00001")
    (home_of(tmp_path) / "ps3.pkg").write_bytes(b"\x7fPKG")
    assert titles(vita) == ["Lumines", "thing (package)"]


def test_the_games_own_pictures(tmp_path, vita):
    icon = game_pictures()["ICON0.PNG"]
    packed = make_vpk(home_of(tmp_path) / "a.vpk", "A", "PCSB00001", icon=icon)
    folder = make_dump(home_of(tmp_path) / "B", "B", "PCSB00002")
    (folder / "sce_sys" / "pic0.png").write_bytes(icon)
    assert vita.pictures(Game("vita", packed, "A")) == (icon, None)
    assert vita.pictures(Game("vita", folder, "B")) == (None, icon)


# The firmware

def test_what_a_game_needs(tmp_path, vita, monkeypatch):
    assert vita.needs() == "firmware" and "Firmware" in vita.needs_help and (home_of(tmp_path) / "Firmware").is_dir()
    put_firmware(tmp_path)
    assert vita.needs() == ""                                                       # both wait there
    (home_of(tmp_path) / "Firmware" / "PSP2UPDAT.PUP").unlink()
    assert vita.needs() == "firmware"
    make_firmware(vita.storage)
    assert vita.needs() == ""
    monkeypatch.setattr(runtime, "missing", lambda names: ["vcruntime140.dll"])
    assert vita.needs() == runtime.NAME and vita.needs_help == runtime.HELP


def test_the_firmware_goes_first_and_once(tmp_path, vita):
    put_firmware(tmp_path)
    game = make_vita_game(vita.storage, "Lumines", "PCSB00001")
    own, said = vita.games()[0], []
    assert vita.to_add(own) and vita.add(own, said.append) == own
    assert [Path(call[1]).parent.name for call in vita.fake.calls] == ["Firmware", "fonts"]     # the largest first
    assert "file 1 of 2" in said[0] and "file 2 of 2" in said[1]
    assert not vita.to_add(own) and vita3k_config.get(vita3k_config.config_path(vita.home), "show-welcome") == "false"
    (home_of(tmp_path) / "Firmware" / "PSP2UPDAT.PUP").write_bytes(b"another one")
    assert vita.to_add(own) and game.is_dir()


def test_firmware_that_is_none(tmp_path, vita):
    put_firmware(tmp_path)
    make_vpk(home_of(tmp_path) / "a.vpk", "A", "PCSB00001")
    vita.fake.refuses = True
    with pytest.raises(EngineError, match="system software and font package"):
        vita.add(vita.games()[0], lambda text: None)
    assert vita.needs() == "firmware" and len(vita.fake.calls) == 2                 # said once, not tried again


# Installing

def test_a_game_is_installed_and_no_longer_waits(tmp_path, vita):
    make_firmware(vita.storage)
    path = make_vpk(home_of(tmp_path) / "a.vpk", "Lumines", "PCSB00001")
    made = vita.add(vita.games()[0], lambda text: None)
    assert made.file == vita.storage / "ux0" / "app" / "PCSB00001" and vita.games() == [made]
    assert vita.command(made) == [str(vita.program()), "-r", "PCSB00001"]
    assert vita.leftovers(made) == [path] and path.is_file()                        # the user's file stays


def test_an_update_is_installed_once_and_starts_nothing(tmp_path, vita):
    make_firmware(vita.storage)
    game = make_vita_game(vita.storage, "Lumines", "PCSB00001")
    make_vita_game(vita.storage, "Lumines", "PCSB00001", "patch")
    path = make_vpk(home_of(tmp_path) / "patch.vpk", "Lumines", "PCSB00001", "gp")
    own, update = vita.games()
    assert vita.leftovers(own) == []                                                # it still waits
    assert vita.add(update, lambda text: None) is None and titles(vita) == ["Lumines"]
    assert vita.leftovers(own) == [path]
    assert vita.removal(own, []) == ([game, vita.storage / "ux0" / "patch" / "PCSB00001", path], "")


def test_a_package_takes_the_copied_key(tmp_path, vita):
    make_firmware(vita.storage)
    make_pkg(home_of(tmp_path) / "x.pkg", "PCSB00003", vita_sfo("Packed", "PCSB00003"))
    game = vita.games()[0]
    assert "KO5i" in vita.key_problem(game, lambda: "something else") and vita.key_problem(game, lambda: f" {KEY}\n") == ""
    made = vita.add(game, lambda text: None, f" {KEY}\n")
    assert vita.fake.calls == [("--pkg", str(game.file), "--zrif", KEY)] and made.title == "Packed"
    assert vita.key_problem(made, lambda: pytest.fail("the clipboard is read for a package only")) == ""


def test_what_vita3k_does_not_take(tmp_path, vita):
    make_firmware(vita.storage)
    make_vpk(home_of(tmp_path) / "a.vpk", "A", "PCSB00001")
    vita.fake.refuses = True
    with pytest.raises(EngineError, match="damaged"):
        vita.add(vita.games()[0], lambda text: None)
    waiting, = vita.games()
    assert vita.removal(waiting, []) == ([waiting.file], "")                        # it waits, and can be tried again


@pytest.mark.parametrize("window, ends", [(True, False), (False, True), (False, False)])
def test_vita3k_is_closed_once_its_window_shows(tmp_path, window, ends):
    code = "pass" if ends else "import time; time.sleep(30)"
    made = []

    def popen(command, **more):
        made.append(subprocess.Popen([sys.executable, "-c", code], **{**more, "cwd": tmp_path}))
        return made[-1]
    began = time.monotonic()
    if window or ends:
        vita3k_install.take(tmp_path, tmp_path / "a.vpk", has_window=lambda pid: window, popen=popen)
    else:
        with pytest.raises(EngineError, match="did not finish"):
            vita3k_install.take(tmp_path, tmp_path / "a.vpk", timeout=0.3, has_window=lambda pid: False, popen=popen)
    assert made[0].poll() is not None and time.monotonic() - began < 20


# The settings

def test_the_settings(tmp_path):
    done = vita3k_config.prepare(tmp_path)
    assert done == ["games full screen", "its welcome window off", "its own updates off",
                    "no message to Discord about the game you play", "the resolution at 2x", "no question before it closes"]
    assert vita3k_config.config_path(tmp_path).read_text().splitlines()[0::6] == ["---", "..."]
    assert vita3k_config.gui_path(tmp_path).read_bytes() == b"[MainWindow]\r\nconfirmExitApp=false\r\n"
    assert vita3k_config.prepare(tmp_path) == []


def test_what_the_user_set_stays(tmp_path):
    path, gui = vita3k_config.config_path(tmp_path), vita3k_config.gui_path(tmp_path)
    gui.parent.mkdir(parents=True)
    path.write_text("---\nsys-lang: 4\nresolution-multiplier: 1.5\nshow-welcome: true\nlist:\n  - a: 1\n...\n")
    gui.write_bytes(b"[MainWindow]\r\ngeometry=@ByteArray(\xff)\r\nconfirmExitApp=true\r\n\r\n[Other]\r\na=1\r\n")
    vita3k_config.prepare(tmp_path)
    text = path.read_text()
    assert "sys-lang: 4\nresolution-multiplier: 1.5\nshow-welcome: false\nlist:\n  - a: 1\n" in text and text.endswith("...\n")
    assert gui.read_bytes() == (b"[MainWindow]\r\ngeometry=@ByteArray(\xff)\r\nconfirmExitApp=false\r\n\r\n"
                                b"[Other]\r\na=1\r\n")


# Beside a game

def test_the_saves_are_counted(vita):
    assert vita.saves() == [("Games with saves", "0")]
    (vita.storage / "ux0" / "user" / "00" / "savedata" / "PCSB00001").mkdir(parents=True)
    assert vita.saves() == [("Games with saves", "1")]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' windows")
def test_the_library_window_is_minimized_once_the_game_shows():
    pytest.importorskip("tkinter")
    script = ("import tkinter; root = tkinter.Tk(); root.title('Vita3K v0.2.1 4282-4b3addb3'); "
              "root.after(1500, lambda: tkinter.Toplevel(root).title('Lumines | Vulkan')); "
              "root.after(20000, root.destroy); root.mainloop()")
    process = subprocess.Popen([sys.executable, "-c", script])
    try:
        end = time.monotonic() + 10
        while time.monotonic() < end and not play.main_windows(process.pid):
            time.sleep(0.1)
        assert Vita3k.windows(process.pid) == ""                                    # the game is not up yet
        while time.monotonic() < end and len(play.main_windows(process.pid)) < 2:
            time.sleep(0.1)
        assert Vita3k.windows(process.pid) == "Vita3K's library window minimized."
        assert Vita3k.windows(process.pid) == ""
    finally:
        process.kill()


def test_the_same_vita3k_as_the_manager():
    """Both use one Vita3K folder while Vita3K Manager is still there: another build in one would undo the other's."""
    manager = Path(__file__).resolve().parents[2] / "vita3k" / "vita3k_manager" / "emulator.py"
    if not manager.is_file():
        pytest.skip("Vita3K Manager is gone")
    text = manager.read_text(encoding="utf-8")
    assert f'VERSION = "{vita3k_install.VERSION}"' in text and vita3k_install.SHA256 in text
