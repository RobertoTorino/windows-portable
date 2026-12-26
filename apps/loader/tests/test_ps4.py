# SPDX-License-Identifier: GPL-3.0-or-later
"""PS4 games and shadPS4: unpacked games and packages, the unpacking of a game and its update, the system modules, what
removing takes, and the quit hotkeys. shadPS4 itself is not started here."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from bc250_core import play
from conftest import make_ps4_game, make_ps4_pkg
from game_loader.engines import EngineError, ShadPs4, ps4_packages, runtime, shadps4_install, shadps4_user


@pytest.fixture
def ps4(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "missing", lambda names: [])
    engine = ShadPs4(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [tmp_path / "card"])
    engine.user.mkdir(parents=True)
    return engine


def home_of(tmp_path) -> Path:
    return tmp_path / "me" / "Games" / "PS4"


def quiet(text: str) -> None:
    pass


# The games

def test_the_games_and_the_packages_that_wait(tmp_path, ps4):
    home = home_of(tmp_path)
    galaga = make_ps4_game(home / "Galaga", "Galaga", "CUSA00001")
    make_ps4_game(home / "Galaga-UPDATE", "Galaga", "CUSA00001", "01.05", "gp")
    make_ps4_game(home / "Galaga-mods", "Galaga", "CUSA00001")
    make_ps4_game(tmp_path / "card" / "Games" / "PS4" / "Dumped", "Dumped", "CUSA00002", "01.02", "gp")    # update in it
    make_ps4_game(home / ".CUSA00009.new", "Half", "CUSA00009")
    make_ps4_pkg(home / "flow.pkg", "Flow", "CUSA00003")
    make_ps4_pkg(home / "same.pkg", "Galaga", "CUSA00001", "gp", "01.05")
    make_ps4_pkg(home / "old.pkg", "Galaga", "CUSA00001", "gp", "01.03")
    make_ps4_pkg(home / "new.pkg", "Galaga", "CUSA00001", "gp", "01.10")
    make_ps4_pkg(home / "more.pkg", "Galaga", "CUSA00001", "ac")
    (home / "broken.pkg").write_bytes(b"\x7fCNT")
    games = ps4.games()
    assert [(game.title, game.version, ps4.waits(game)) for game in games] == [
        ("Dumped", "1.02", False), ("Flow", "1.00", True), ("Galaga", "1.05", False), ("Galaga (update)", "1.10", True)]
    assert ps4.command(games[2]) == [str(ps4.program()), "-f", "true", "-g", str(galaga)]
    assert ps4.leftovers(games[2]) == [home / "old.pkg", home / "same.pkg"]


def test_the_pictures(tmp_path, ps4):
    make_ps4_pkg(home_of(tmp_path) / "flow.pkg", "Flow", "CUSA00003")
    game, = ps4.games()
    icon, background = ps4.pictures(game)
    assert icon.startswith(b"\x89PNG") and background is None
    made = ps4.add(game, quiet)
    assert ps4.pictures(made) == (icon, None)


# Unpacking

def test_a_game_is_unpacked_and_starts(tmp_path, ps4):
    path = make_ps4_pkg(home_of(tmp_path) / "sub" / "flow.pkg", "Flow", "CUSA00003")
    waiting, = ps4.games()
    said = []
    assert ps4.to_add(waiting)
    made = ps4.add(waiting, said.append)
    folder = path.parent / "CUSA00003"
    assert made.file == folder / "eboot.bin" and ps4.games() == [made] and not ps4.to_add(made)
    assert (folder / "data" / "empty.bin").is_file() and (folder / "data" / "zeros.dat").stat().st_size == 0x10000 + 123
    assert said[0] == "Unpacking Flow…" and "files…" in said[1]
    assert sorted(p.name for p in path.parent.iterdir()) == ["CUSA00003", "flow.pkg"]
    assert ps4.leftovers(made) == [path] and ps4.removal(made, [made]) == ([folder, path], "")


def test_an_update_goes_beside_its_game(tmp_path, ps4):
    home = home_of(tmp_path)
    make_ps4_game(home / "Galaga", "Galaga", "CUSA00001")
    make_ps4_game(home / "Galaga-UPDATE", "Galaga", "CUSA00001", "01.02", "gp")
    (home / "Galaga-UPDATE" / "old.txt").write_text("old")
    path = make_ps4_pkg(home / "new.pkg", "Galaga", "CUSA00001", "gp", "01.05")
    update = next(game for game in ps4.games() if ps4.waits(game))
    assert ps4.add(update, quiet) is None
    game, = ps4.games()
    assert game.version == "1.05" and not (home / "Galaga-UPDATE" / "old.txt").exists()
    assert ps4.removal(game, [game]) == ([home / "Galaga", home / "Galaga-UPDATE", path], "")


def test_an_update_waits_for_its_game(tmp_path, ps4):
    home = home_of(tmp_path)
    make_ps4_pkg(home / "a.pkg", "Galaga", "CUSA00001", "gp", "01.05")
    make_ps4_pkg(home / "b.pkg", "Galaga", "CUSA00001")
    game, update = ps4.games()
    assert (game.title, update.title) == ("Galaga", "Galaga (update)")
    assert ps4.problem(update, str) == "This is an update. Unpack its game first." and ps4.problem(game, str) == ""
    ps4.add(game, quiet)
    made, update = ps4.games()
    assert ps4.problem(update, str) == "" and ps4.leftovers(made) == [home / "b.pkg"]
    assert ps4.add(update, quiet) is None and [game.version for game in ps4.games()] == ["1.05"]


def test_a_game_that_comes_after_its_update(tmp_path, ps4):
    """An update that was unpacked alone does not hide its game's package, and that package is no leftover."""
    home = home_of(tmp_path)
    make_ps4_game(home / "Patch", "Galaga", "CUSA00001", "01.05", "gp")
    make_ps4_pkg(home / "b.pkg", "Galaga", "CUSA00001")
    waiting = next(game for game in ps4.games() if ps4.waits(game))
    assert not any(ps4.leftovers(game) for game in ps4.games())
    made = ps4.add(waiting, quiet)
    assert made.file == home / "CUSA00001" / "eboot.bin" and ps4.games() == [made]


def test_a_game_with_its_update_in_one_package(tmp_path, ps4):
    make_ps4_pkg(home_of(tmp_path) / "all.pkg", "Flow", "CUSA00003", "gp", "01.04")
    made = ps4.add(ps4.games()[0], quiet)
    assert made.file.parent.name == "CUSA00003" and ps4.games() == [made]


def test_a_damaged_package_leaves_nothing(tmp_path, ps4):
    home = home_of(tmp_path)
    path = make_ps4_pkg(home / "flow.pkg", "Flow", "CUSA00003")
    path.write_bytes(path.read_bytes()[:-0x30000])
    waiting, = ps4.games()
    with pytest.raises(EngineError, match="damaged"):
        ps4.add(waiting, quiet)
    assert sorted(p.name for p in home.iterdir()) == ["Modules", "flow.pkg"] and ps4.waits(ps4.games()[0])


def test_a_failed_update_keeps_the_old_one(tmp_path, ps4):
    home = home_of(tmp_path)
    make_ps4_game(home / "Galaga", "Galaga", "CUSA00001")
    make_ps4_game(home / "Galaga-UPDATE", "Galaga", "CUSA00001", "01.02", "gp")
    path = make_ps4_pkg(home / "new.pkg", "Galaga", "CUSA00001", "gp", "01.05")
    path.write_bytes(path.read_bytes()[:-0x30000])
    with pytest.raises(EngineError):
        ps4.add(next(game for game in ps4.games() if ps4.waits(game)), quiet)
    assert ps4.games()[0].version == "1.02" and (home / "Galaga-UPDATE" / "eboot.bin").is_file()


def test_a_folder_in_the_way_and_a_full_disk(tmp_path, ps4, monkeypatch):
    home = home_of(tmp_path)
    make_ps4_pkg(home / "flow.pkg", "Flow", "CUSA00003")
    (home / "CUSA00003").mkdir()
    (home / "CUSA00003" / "mine.txt").write_text("mine")
    with pytest.raises(EngineError, match="CUSA00003 is already in PS4"):
        ps4.add(ps4.games()[0], quiet)
    (home / "CUSA00003" / "mine.txt").unlink()
    monkeypatch.setattr(ps4_packages.shutil, "disk_usage", lambda path: type("Usage", (), {"free": 10})())
    with pytest.raises(EngineError, match="0.0 GB free"):
        ps4.add(ps4.games()[0], quiet)


@pytest.mark.parametrize("one, two, newer", [("01.10", "01.09", True), ("01.00", "01.00", False), ("", "01.00", False),
                                             ("01.05", "", True), ("02.00", "01.99", True)])
def test_which_version_is_newer(one, two, newer):
    assert ps4_packages.newer(one, two) is newer


# shadPS4's folder

def test_the_system_modules(tmp_path, ps4):
    make_ps4_game(home_of(tmp_path) / "Galaga", "Galaga", "CUSA00001")
    game, = ps4.games()
    assert not ps4.to_add(game) and ps4.saves()[1] == ("System modules", "0 of 25")
    source = home_of(tmp_path) / "Modules"
    for name in ("libSceUlt.sprx", "libSceRtc.sprx", "readme.txt"):
        (source / name).write_bytes(b"x")
    assert ps4.to_add(game) and ps4.add(game, quiet) == game and not ps4.to_add(game)
    assert sorted(p.name for p in (ps4.user / "sys_modules").iterdir()) == ["libSceRtc.sprx", "libSceUlt.sprx"]
    assert ps4.saves()[1] == ("System modules", "1 of 25")
    os.utime(source / "libSceUlt.sprx", (1, 1))
    assert shadps4_user.new_modules(source, ps4.user) == [source / "libSceUlt.sprx"]
    (ps4.user / "config.json").write_text(json.dumps({"General": {"sys_modules_dir": str(tmp_path / "other")}}))
    assert shadps4_user.modules(ps4.user) == tmp_path / "other"


def test_the_saves_are_counted(ps4):
    assert ps4.saves()[0] == ("Games with saves", "0")
    for user, name in (("1000", "CUSA00001"), ("1001", "CUSA00001"), ("1000", "CUSA00002")):
        (ps4.user / "home" / user / "savedata" / name / "SAVE").mkdir(parents=True)
    assert ps4.saves()[0] == ("Games with saves", "2")


def test_the_quit_hotkeys(ps4):
    path = ps4.user / "input_config" / "global.ini"
    assert ps4.prepare() == ["no question about older saves", "View and Menu open its quit window"] and ps4.prepare() == []
    assert path.read_text().endswith("hotkey_quit = lctrl, lshift, end\nhotkey_quit = lctrl, lshift, kp1\n"
                                     "hotkey_quit = back, options\n")
    path.write_text("hotkey_quit=back,options\nhotkey_fullscreen = f11")
    ps4.prepare()
    assert path.read_text().splitlines()[:2] == ["hotkey_quit=back,options", "hotkey_fullscreen = f11"]
    assert path.read_text().count("back") == 1


def test_older_saves_are_the_users_to_move(ps4):
    """shadPS4 asks what to do with the saves of an older version only when there are some."""
    (ps4.user / "savedata" / "1" / "CUSA00001").mkdir(parents=True)
    ps4.prepare()
    assert not (ps4.user / "home").exists()
    (ps4.user / "savedata" / "1" / "CUSA00001").rmdir()
    ps4.prepare()
    assert (ps4.user / "home" / "1000" / "savedata").is_dir()


def test_its_quit_question_is_answered():
    assert ShadPs4.confirm is play.press_enter


def test_the_runtime(ps4, monkeypatch):
    assert ps4.needs() == ""
    monkeypatch.setattr(runtime, "missing", lambda names: ["msvcp140.dll"])
    assert ps4.needs() == runtime.NAME and ps4.needs_help == runtime.HELP


def test_the_same_shadps4_as_the_manager():
    """Both use one shadPS4 folder while shadPS4 Manager is still there: another version in one would undo the other's."""
    manager = Path(__file__).resolve().parents[2] / "shadps4" / "shadps4_manager" / "emulator.py"
    if not manager.is_file():
        pytest.skip("shadPS4 Manager is gone")
    text = manager.read_text(encoding="utf-8")
    assert f'VERSION = "{shadps4_install.VERSION}"' in text and shadps4_install.SHA256 in text
