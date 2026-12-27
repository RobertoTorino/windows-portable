# SPDX-License-Identifier: GPL-3.0-or-later
"""XBOX 360 games and Xenia: the scan, Xenia's settings file, the profile a game saves to, and the engine."""

from __future__ import annotations

import random
import struct
from pathlib import Path

import pytest

from conftest import make_package, make_x360_disc, make_xex, package_bytes, xex_bytes
from game_loader.engines import Game, Xenia, runtime, x360_games, xenia, xenia_config, xenia_install, xenia_profiles
from game_loader.engines.x360_games import GAME_PARTITIONS

SLOT = "\t# XUID of the profile to load on boot in slot 0"


@pytest.fixture
def x360(tmp_path):
    return Xenia(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [tmp_path / "card"])


def games_home(tmp_path) -> Path:
    return tmp_path / "me" / "Games" / "XBOX360"


def config(home: Path, text: str) -> None:
    home.mkdir(parents=True, exist_ok=True)
    xenia_config.settings_path(home).write_text(text, encoding="utf-8")


# The games

@pytest.mark.parametrize("partition", GAME_PARTITIONS)
def test_a_disc_image_at_each_place(tmp_path, partition):
    assert x360_games.read_game(make_x360_disc(tmp_path / "Halo 3.iso", partition)).title == "Halo 3"


def test_what_is_no_game(tmp_path):
    (tmp_path / "linux.iso").write_bytes(b"\0" * 0x20000)
    make_package(tmp_path, "Map Pack", 0x00000002)
    loose = tmp_path / "00007000" / "notes"
    loose.parent.mkdir()
    loose.write_bytes(b"\0" * 0x2000)
    assert x360_games.scan([tmp_path, tmp_path / "gone"]) == []
    assert x360_games.package(package_bytes(content_type=0x000B0000)) is None       # a title update
    assert x360_games.package(package_bytes(magic=b"NOPE")) is None


def test_the_title_id_of_an_xex():
    assert x360_games.xex_title_id(xex_bytes(0x4D5307E6)) == "4D5307E6"
    assert x360_games.xex_title_id(xex_bytes()[:0x20]) == ""                        # the execution info cut off
    assert x360_games.xex_title_id(b"MZ" + b"\0" * 0x100) is None


def test_the_games_of_the_folder_and_the_card(tmp_path, x360):
    home = games_home(tmp_path)
    make_x360_disc(home / "Halo 3.iso")
    make_xex(home / "Gears of War" / "default.xex", 0x4D5307D5)
    make_xex(home / "Gears of War" / "module.xex")
    make_package(home, "Braid", 0x000D0000, 0x58410954)
    (tmp_path / "card" / "Games" / "XBOX360").mkdir(parents=True)
    (tmp_path / "card" / "Games" / "XBOX360" / "Forza.zar").write_bytes(b"\0" * 64)
    games = x360.games()
    assert [(g.title, g.code) for g in games] == [("Braid", "58410954"), ("Forza", ""), ("Gears of War", "4D5307D5"),
                                                  ("Halo 3", "")]
    assert x360.pictures(games[0]) == (None, None)


# Xenia's settings file

def test_a_value_is_set_in_place():
    lines = ["[Profiles]", "slot = ''" + " " * 41 + SLOT, "other = 1", "", "[GPU]", 'gpu = "any"' + " " * 39 + "\t# slot = 5"]
    xenia_config.put(lines, "Profiles", "slot", "'A'")
    assert lines[1] == "slot = 'A'" + " " * 40 + SLOT and xenia_config.get(lines, "Profiles", "slot") == "A"
    assert xenia_config.get(lines, "GPU", "gpu") == "any" and xenia_config.get(lines, "GPU", "slot") == ""
    xenia_config.put(lines, "Profiles", "new", "true")
    xenia_config.put(lines, "UI", "last", "0")
    assert lines[2:5] == ["other = 1", "new = true", ""] and lines[-3:] == ["", "[UI]", "last = 0"]


def test_a_settings_file_that_cannot_be_read_is_not_replaced(tmp_path):
    xenia_config.settings_path(tmp_path).mkdir()                                    # there, but no file
    with pytest.raises(OSError):
        xenia_config.read(tmp_path)
    assert xenia_config.read(tmp_path / "gone") == []


def test_bytes_that_are_no_utf8_stay(tmp_path):
    xenia_config.settings_path(tmp_path).write_bytes(b"[A]\nname = 'caf\xe9'\n")
    xenia_config.write(tmp_path, xenia_config.read(tmp_path))
    assert xenia_config.settings_path(tmp_path).read_bytes() == b"[A]\nname = 'caf\xe9'\n"


# The profile

def test_the_account_as_xenia_reads_it():
    data = xenia_profiles.account_bytes("Player")
    assert len(data) == 0x194 and xenia_profiles.read_account(data) == "Player"
    assert xenia_profiles.read_account(bytes(16) + data[16:]) is None               # the hash does not match
    assert xenia_profiles.read_account(data[:0x100]) is None
    devkit = xenia_profiles.account_bytes("Dev", xenia_profiles.KEY_0X19_DEVKIT)
    assert xenia_profiles.read_account(devkit) == "Dev"


def test_the_header_as_xenia_writes_it():
    header = xenia_profiles.header_bytes(0xE03000001A2B3C4D)
    assert len(header) == 0xA000 and header[:4] == b"CON "
    assert struct.unpack_from(">I", header, 0x344)[0] == 0x00010000
    assert struct.unpack_from(">Q", header, 0x371)[0] == 0xE03000001A2B3C4D
    assert all(0xE030000000000000 <= xenia_profiles.new_xuid(random.Random(n)) <= 0xE03000007FFFFFFF for n in range(20))


def test_a_first_start_gets_a_profile(x360):
    assert x360.prepare() == ["no message to Discord about the game you play", "the profile Player made and signed in"]
    assert xenia_config.get(xenia_config.read(x360.home), "General", "discord") == "false"
    made, = xenia_profiles.find(x360.home)
    assert made.gamertag == "Player" and xenia_profiles.signed_in(x360.home) == made.xuid
    assert xenia_profiles.header_path(x360.home / "content", made.xuid).is_file()
    assert x360.prepare() == [] and len(xenia_profiles.find(x360.home)) == 1


def test_the_users_own_profile_stays(x360):
    config(x360.home, f"[General]\ndiscord = false\n\n[Profiles]\nlogged_profile_slot_0_xuid = ''{SLOT}\nlogged_profile_slot_1_xuid = ''\n\n"
                      "[Storage]\ncontent_root = 'kept'\n")
    first, second = (xenia_profiles.create(x360.home, name) for name in ("Zoe", "Adam"))
    assert (x360.home / "kept" / f"{first.xuid:016X}").is_dir()
    xenia_profiles.sign_in(x360.home, first.xuid)
    assert x360.prepare() == [] and xenia_profiles.signed_in(x360.home) == first.xuid
    xenia_profiles.sign_in(x360.home, 0)                                            # signed out in Xenia
    assert x360.prepare() == ["the profile Adam signed in"] and xenia_profiles.signed_in(x360.home) == second.xuid
    assert SLOT in xenia_config.settings_path(x360.home).read_text(encoding="utf-8")


# The engine

def test_the_runtime_is_asked_for(tmp_path, x360, monkeypatch):
    dlls = xenia_install.RUNTIME_DLLS
    for name in dlls[1:]:
        (tmp_path / name).write_bytes(b"")
    assert runtime.missing(dlls, tmp_path) == [dlls[0]]
    monkeypatch.setattr(xenia.runtime, "missing", lambda names: ["vcruntime140.dll"])
    assert x360.needs() == "Visual C++ runtime" and "aka.ms" in x360.needs_help
    monkeypatch.setattr(xenia.runtime, "missing", lambda names: [])
    assert x360.needs() == ""


def test_the_command(x360):
    game = Game("xbox360", Path("D:/Games/XBOX360/A b.iso"), "A")
    assert x360.command(game) == [str(x360.program()), "--fullscreen=true", str(game.file)]


def test_xenia_closes_when_its_game_has_quit(x360, monkeypatch):
    bar, closed, now = {7: "Xenia-canary (canary_experimental@9f27f985e)"}, [], [100.0]
    monkeypatch.setattr(xenia.play, "main_windows", lambda pid: list(bar))
    monkeypatch.setattr(xenia.play, "close_windows", closed.append)
    monkeypatch.setattr(xenia, "title", bar.__getitem__)
    monkeypatch.setattr(xenia.time, "monotonic", lambda: now[0])

    def look(text: str, seconds: float = 0.5) -> str:
        bar[7], now[0] = f"Xenia-canary (canary_experimental@9f27f985e) {text}", now[0] + seconds
        return x360.windows(42)
    assert look("<Direct3D 12>", 60) == ""                                          # no game was there yet
    assert look("| [4D5307E6 v1.0] Halo 3 <Direct3D 12> | 60.00 FPS") == ""
    assert look("<Direct3D 12>") == "" and look("| [4D5307E6] Halo 3 <Direct3D 12>") == ""      # its next part
    assert look("<Direct3D 12>") == "" and closed == []
    assert "asked to close" in look("<Direct3D 12>", 2) and closed == [42]
    assert look("<Direct3D 12>", 60) == "" and closed == [42]                       # asked once


def test_removal_leaves_the_updates_and_add_ons(tmp_path, x360):
    home = games_home(tmp_path)
    package = make_package(home, "Halo 3")
    make_package(home, "Map Pack", 0x00000002)
    package.with_name(package.name + ".data").mkdir()
    disc = Game("xbox360", make_x360_disc(home / "Forza.iso"), "Forza")
    unpacked = Game("xbox360", make_xex(home / "Gears" / "default.xex"), "Gears")
    loose = Game("xbox360", make_xex(home / "default.xex"), "XBOX360")
    found = [disc, unpacked, loose]
    assert x360.removal(Game("xbox360", package, "Halo 3"), found) == ([package, package.with_name(package.name + ".data")], "")
    assert x360.removal(disc, found) == ([disc.file], "") and x360.removal(unpacked, found) == ([home / "Gears"], "")
    assert x360.removal(loose, found)[0] == [] and "by hand" in x360.removal(loose, found)[1]


def test_the_saves_are_counted(x360):
    assert x360.saves() == [("Profile", "none yet"), ("Games with saves", "0")]
    x360.prepare()
    profile, = xenia_profiles.find(x360.home)
    own = x360.home / "content" / f"{profile.xuid:016X}"
    for name in ("4D5307E6/00000001/save1", "4D5307E6/00000001/save2", "58410954/00000001/a", "58410999/00000002/b"):
        (own / name).mkdir(parents=True)
    assert x360.saves() == [("Profile", "Player"), ("Games with saves", "2")]
