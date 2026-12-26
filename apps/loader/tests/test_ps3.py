# SPDX-License-Identifier: GPL-3.0-or-later
"""PS3 games and RPCS3: disc games and packages, the firmware and the licenses, a package installed before its game starts,
what removing takes, and RPCS3's settings. RPCS3 itself is a stand-in here."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from conftest import game_pictures, make_ps3_disc, make_ps3_firmware, make_ps3_game, make_ps3_pkg, make_pup
from game_loader.engines import EngineError, Rpcs3, ps3_packages, rpcs3_config, rpcs3_install, runtime

HEADS = Path(__file__).parent / "fixtures"


class Fake:
    """RPCS3 as the app sees it: what it writes when it gets a file, and its log."""

    def __init__(self, engine):
        self.engine, self.calls, self.refuses = engine, [], ()

    def __call__(self, home, what, file):
        path = Path(file)
        self.calls.append((what, path.name))
        if path.name in self.refuses:
            return "·E 0:00:00.1 GUI: Error while installing firmware: provided file is not a PUP file.\n"
        if what == "--installfw":
            make_ps3_firmware(home, "04.9200")
            return "·S 0:01:40.9 GUI: Successfully installed PS3 firmware version 4.92.\n"
        if path.suffix == ".rap":
            exdata = self.engine.hdd0 / "home" / "00000001" / "exdata"
            exdata.mkdir(parents=True, exist_ok=True)
            (exdata / path.name).write_bytes(path.read_bytes())
            return f"·S 0:00:00.1 GUI: Successfully copied rap file: {path.name}\n"
        package = ps3_packages.read_package(path)
        folder = self.engine.hdd0 / "game" / package.title_id
        if not folder.exists():
            make_ps3_game(folder, "Packed", package.title_id, "GD" if package.extra else "HG")
        return f"·S 0:01:03.1 GUI: Successfully installed {path} (title_id={package.title_id}, title=Packed, version=01.00).\n"


@pytest.fixture
def ps3(tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "missing", lambda names: [])
    engine = Rpcs3(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [tmp_path / "card"])
    (tmp_path / "emulator").mkdir()
    engine.fake = Fake(engine)
    monkeypatch.setattr(rpcs3_install, "run_quiet", engine.fake)
    return engine


def home_of(tmp_path) -> Path:
    return tmp_path / "me" / "Games" / "PS3"


def quiet(text: str) -> None:
    pass


# The games

def test_the_games_and_the_packages_that_wait(tmp_path, ps3):
    home = home_of(tmp_path)
    disc = make_ps3_disc(home / "discs" / "Demon", "Demon", "BLUS30443")
    make_ps3_disc(tmp_path / "card" / "Games" / "PS3" / "Card", "Card", "BLES00001")
    own = make_ps3_game(ps3.hdd0 / "game" / "NPUB30001", "Flow", "NPUB30001")
    make_ps3_game(ps3.hdd0 / "game" / "BLUS30443", "Demon", "BLUS30443", "GD")                  # its update: no game
    make_ps3_pkg(home / "Echo.pkg", "?", "NPUB30002")
    make_ps3_pkg(home / "patch.pkg", "?", "BLUS30443", 4, 0x10)
    make_ps3_pkg(home / "more.pkg", "?", "NPUB30001", 4)
    (home / "broken.pkg").write_bytes(b"\0" * 0x200)
    games = {game.title: game for game in ps3.games()}
    assert list(games) == ["Card", "Demon", "Demon (update)", "Echo", "Flow", "Flow (add-on)"]
    assert games["Demon"].file == disc and games["Flow"].file == own and games["Flow"].version == "1.00"
    assert [title for title, game in games.items() if ps3.waits(game)] == ["Demon (update)", "Echo", "Flow (add-on)"]
    assert ps3.command(games["Demon"]) == [str(ps3.program()), "--no-gui", "--fullscreen", str(disc)]


def test_real_packages(tmp_path):
    """The heads of three real packages (RPCS3 Manager's): a game, its update and an add-on."""
    read = [ps3_packages.read_package(HEADS / f"{name}.pkg.head") for name in ("game", "update", "dlc")]
    assert [(package.title_id, package.extra) for package in read] == [
        ("NPUB30048", ""), ("NPUB30048", "update"), ("NPUB30048", "add-on")]


def test_the_games_own_pictures(tmp_path, ps3):
    icon = game_pictures()["ICON0.PNG"]
    disc = make_ps3_disc(home_of(tmp_path) / "Demon", "Demon", "BLUS30443")
    (disc.parent.parent / "ICON0.PNG").write_bytes(icon)
    make_ps3_pkg(home_of(tmp_path) / "Echo.pkg", "?", "NPUB30002")
    assert [ps3.pictures(game) for game in ps3.games()] == [(icon, None), (None, None)]


# What a game needs

def test_the_firmware(tmp_path, ps3, monkeypatch):
    make_ps3_disc(home_of(tmp_path) / "Demon", "Demon", "BLUS30443")
    game, = ps3.games()
    assert ps3.needs() == "firmware" and "PS3UPDAT.PUP" in ps3.needs_help
    pup = make_pup(home_of(tmp_path) / "Firmware" / "PS3UPDAT.PUP", "4.92")
    assert ps3.needs() == "" and ps3.to_add(game)
    assert ps3.add(game, quiet) == game and ps3.fake.calls == [("--installfw", "PS3UPDAT.PUP")]
    assert not ps3.to_add(game) and ps3.needs() == ""
    make_pup(pup, "4.93")
    os.utime(pup, (1, 1))                                                           # another time than the first
    assert ps3.to_add(game)                                                         # another version
    make_pup(pup.with_name("same.pup"), "4.92")
    pup.unlink()
    assert not ps3.to_add(game)                                                     # what is installed already
    monkeypatch.setattr(runtime, "missing", lambda names: ["msvcp140.dll"])
    assert ps3.needs() == runtime.NAME and ps3.needs_help == runtime.HELP


def test_firmware_that_is_none(tmp_path, ps3):
    make_ps3_disc(home_of(tmp_path) / "Demon", "Demon", "BLUS30443")
    game, = ps3.games()
    (home_of(tmp_path) / "Firmware" / "a.pup").write_bytes(b"x")
    ps3.fake.refuses = ("a.pup",)
    with pytest.raises(EngineError, match=r"a.pup \(Error while installing firmware: provided file is not a PUP file\)"):
        ps3.add(game, quiet)
    assert ps3.needs() == "firmware" and not ps3.to_add(game)                       # said once, not tried again


@pytest.mark.parametrize("text, version", [("release:04.9200:", "4.92"), ("release:04.9210:", "4.921"),
                                           ("release:03.0000:", "3.00"), ("nothing", "")])
def test_the_installed_firmware(tmp_path, text, version):
    (tmp_path / "vsh" / "etc").mkdir(parents=True)
    (tmp_path / "vsh" / "etc" / "version.txt").write_text(text + "\n")
    assert ps3_packages.firmware_version(tmp_path) == version


def test_a_disc_game_without_its_sfb(tmp_path, ps3):
    make_ps3_disc(home_of(tmp_path) / "Demon", "Demon", "BLUS30443", sfb=b"")
    assert "no valid PS3_DISC.SFB" in ps3.problem(ps3.games()[0], str)
    make_ps3_disc(home_of(tmp_path) / "Echo", "Echo", "BLUS30444")
    assert ps3.problem(ps3.games()[1], str) == ""


# Installing

def test_a_package_is_installed_after_its_license(tmp_path, ps3):
    make_ps3_firmware(ps3.home)
    path = make_ps3_pkg(home_of(tmp_path) / "Echo.pkg", "?", "NPUB30002")
    (home_of(tmp_path) / "Echo.rap").write_bytes(b"x" * 16)
    said = []
    made = ps3.add(ps3.games()[0], said.append)
    assert ps3.fake.calls == [("--installpkg", "Echo.rap"), ("--installpkg", "Echo.pkg")] and len(said) == 2
    assert made.title == "Packed" and made.file == ps3.hdd0 / "game" / "NPUB30002" / "USRDIR" / "EBOOT.BIN"
    assert ps3.games() == [made] and not ps3.to_add(made)
    assert ps3.leftovers(made) == [path] and path.is_file()                         # the user's file stays
    assert ps3.removal(made, []) == ([ps3.hdd0 / "game" / "NPUB30002", path], "")


def test_an_update_needs_its_game_and_is_installed_once(tmp_path, ps3):
    make_ps3_firmware(ps3.home)
    patch = make_ps3_pkg(home_of(tmp_path) / "patch.pkg", "?", "BLUS30443", 4, 0x10)
    update, = ps3.games()
    assert "Install its game first" in ps3.problem(update, str)
    disc = make_ps3_disc(home_of(tmp_path) / "Demon", "Demon", "BLUS30443")
    game, update = ps3.games()
    assert ps3.problem(update, str) == "" and ps3.leftovers(game) == []
    assert ps3.add(update, quiet) is None and ps3.games() == [game]
    assert ps3.leftovers(game) == [patch]
    assert ps3.removal(game, [game]) == ([disc.parents[2], ps3.hdd0 / "game" / "BLUS30443", patch], "")


def test_a_package_that_rpcs3_does_not_take(tmp_path, ps3):
    make_ps3_firmware(ps3.home)
    make_ps3_pkg(home_of(tmp_path) / "Echo.pkg", "?", "NPUB30002")
    ps3.fake.refuses = ("Echo.pkg",)
    with pytest.raises(EngineError, match="damaged"):
        ps3.add(ps3.games()[0], quiet)
    game, = ps3.games()
    assert ps3.waits(game) and ps3.removal(game, []) == ([game.file], "")


def test_a_package_in_parts_goes_as_one(tmp_path, ps3):
    first = make_ps3_pkg(home_of(tmp_path) / "Echo_00.pkg", "?", "NPUB30002")
    second = first.with_name("Echo_01.pkg")
    second.write_bytes(b"the rest")
    game, = ps3.games()
    assert ps3.removal(game, []) == ([first, second], "")


# Removing

def test_what_removing_leaves(tmp_path, ps3):
    home = home_of(tmp_path)
    make_ps3_disc(home / "Both" / "One", "One", "BLUS00001")
    make_ps3_disc(home / "Both" / "Two", "Two", "BLUS00002")
    make_ps3_disc(tmp_path / "card" / "Games" / "PS3", "Loose", "BLUS00003")        # its files right in the game folder
    games = ps3.games()
    loose = next(game for game in games if game.title == "Loose")
    assert ps3.removal(loose, games)[0] == [] and "by hand" in ps3.removal(loose, games)[1]
    one = next(game for game in games if game.title == "One")
    assert ps3.removal(one, games) == ([home / "Both" / "One"], "")


def test_the_saves_are_counted(ps3):
    assert ps3.saves() == [("Saves", "0")]
    for user, name in (("00000001", "BLUS30443-1"), ("00000001", "BLUS30443-2"), ("00000002", "A")):
        (ps3.hdd0 / "home" / user / "savedata" / name).mkdir(parents=True)
    assert ps3.saves() == [("Saves", "3")]


# The settings

def test_the_settings(tmp_path):
    done = rpcs3_config.prepare(tmp_path)
    assert done == ["its welcome window off", "no question before a game closes", "its own updates off",
                    "no message to Discord about the game you play", "the first controller as player 1"]
    assert (tmp_path / rpcs3_config.GUI).read_text() == (
        "[main_window]\ninfoBoxEnabledWelcome=false\nconfirmationBoxExitGame=false\n\n"
        "[Meta]\ncheckUpdateStart=false\nuseRichPresence=false\n")
    pads = (tmp_path / rpcs3_config.PADS).read_text()
    assert "Player 1 Input:\n  Handler: XInput\n  Device: \"XInput Pad #1\"\n  Config:\n    Left Stick Left: LS X-\n" in pads
    assert '    PS Button: "Guide,Back&Start"\n' in pads and pads.endswith('  Buddy Device: ""\n')
    assert rpcs3_config.prepare(tmp_path) == []


def test_what_the_user_set_stays(tmp_path):
    gui, pads = tmp_path / rpcs3_config.GUI, tmp_path / rpcs3_config.PADS
    gui.parent.mkdir(parents=True)
    pads.parent.mkdir(parents=True)
    gui.write_bytes(b"[main_window]\r\ngeometry=\xff\r\nconfirmationBoxExitGame=true\r\n\r\n[Meta]\r\nuseRichPresence=false\r\n")
    pads.write_text("Player 1 Input:\n  Handler: DualSense\n")
    rpcs3_config.prepare(tmp_path)
    assert gui.read_bytes() == (b"[main_window]\r\ngeometry=\xff\r\nconfirmationBoxExitGame=false\r\n"
                                b"infoBoxEnabledWelcome=false\r\n\r\n[Meta]\r\nuseRichPresence=false\r\n"
                                b"checkUpdateStart=false\r\n")
    assert "DualSense" in pads.read_text()


def test_the_same_rpcs3_as_the_manager():
    """Both use one RPCS3 folder while RPCS3 Manager is still there: another build in one would undo the other's."""
    manager = Path(__file__).resolve().parents[2] / "rpcs3" / "rpcs3_manager" / "emulator.py"
    if not manager.is_file():
        pytest.skip("RPCS3 Manager is gone")
    text = manager.read_text(encoding="utf-8")
    assert f"BUILD = {rpcs3_install.BUILD} " in text and rpcs3_install.SHA256 in text
