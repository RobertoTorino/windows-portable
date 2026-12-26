# SPDX-License-Identifier: GPL-3.0-or-later
"""PPSSPP behind the calls every engine has (engines/base.py): the games of both places, their pictures, the command, what
removing a game deletes, and the saves counted."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from conftest import make_disc, make_memstick, make_pbp
from game_loader.engines import ENGINES, Game, Ppsspp, ppsspp_install


def engine(tmp_path):
    return Ppsspp(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [tmp_path / "card"])


def test_every_engine_says_what_the_window_needs():
    keys = [kind.key for kind in ENGINES]
    assert len(set(keys)) == len(keys)
    for kind in ENGINES:
        assert re.fullmatch(r"[a-z0-9]+", kind.key) and kind.system and kind.name and kind.release.version and kind.release.size > 0
        assert kind.games_home.parts[0] == "Games" and kind.saves_note


def test_the_games_of_the_folder_the_card_and_the_memory_stick(tmp_path):
    psp = engine(tmp_path)
    make_disc(tmp_path / "me" / "Games" / "PSP" / "Daxter.iso", "Daxter", "ULUS10041", pictures=True)
    make_disc(tmp_path / "card" / "Games" / "PSP" / "Loco.cso", "LocoRoco", cso=True)
    make_pbp(make_memstick(psp.stick) / "PSP" / "GAME" / "Brew", "Brew")
    games = {game.title: game for game in psp.games()}
    assert list(games) == ["Brew", "Daxter", "LocoRoco"] and games["Daxter"].code == "ULUS10041"
    assert all(data.startswith(b"\x89PNG") for data in psp.pictures(games["Daxter"]))
    assert psp.pictures(games["LocoRoco"]) == (None, None)


def test_the_games_folder_is_made(tmp_path):
    assert engine(tmp_path).games() == [] and (tmp_path / "me" / "Games" / "PSP").is_dir()


def test_the_command_is_the_game_alone_and_full_screen(tmp_path):
    psp = engine(tmp_path)
    game = Game("psp", Path("D:/Games/PSP/A b.iso"), "A")
    assert psp.command(game) == [str(psp.program()), "--fullscreen", "--pause-menu-exit", str(game.file)]


def test_removal_never_takes_a_game_folder_or_another_game(tmp_path):
    psp = engine(tmp_path)
    home = tmp_path / "me" / "Games" / "PSP"
    disc = Game("psp", make_disc(home / "Daxter.iso"), "Daxter")
    brew = Game("psp", make_pbp(home / "Brew"), "Brew")
    loose = Game("psp", make_pbp(home), "Loose")
    outer = Game("psp", make_pbp(home / "Pack"), "Outer")
    inner = Game("psp", make_pbp(home / "Pack" / "In"), "Inner")
    found = [disc, brew, loose, outer, inner]
    assert psp.removal(disc, found) == ([disc.file], "")
    assert psp.removal(brew, found) == ([home / "Brew"], "")
    assert psp.removal(loose, found)[0] == [] and psp.removal(outer, found)[0] == []
    assert "Inner" in psp.removal(outer, found)[1]
    assert psp.removal(Game("psp", Path(tmp_path.anchor) / "EBOOT.PBP", "Top"), [])[0] == []


def test_the_saves_are_counted(tmp_path):
    psp = engine(tmp_path)
    assert psp.saves() == [("Saves", "0"), ("Save states", "0")]
    stick = make_memstick(psp.stick) / "PSP"
    (stick / "SAVEDATA" / "ULUS10041DATA").mkdir()
    (stick / "PPSSPP_STATE").mkdir()
    for name in ("a_0.ppst", "a_0.jpg"):                        # a state has a picture beside it
        (stick / "PPSSPP_STATE" / name).write_bytes(b"x")
    assert psp.saves() == [("Saves", "1"), ("Save states", "1")]


def test_the_same_ppsspp_as_the_manager():
    """Both use one PPSSPP folder while PPSSPP Manager is still there: another release in one would undo the other's."""
    manager = Path(__file__).resolve().parents[2] / "ppsspp" / "ppsspp_manager" / "emulator.py"
    if not manager.is_file():
        pytest.skip("PPSSPP Manager is gone")
    text = manager.read_text(encoding="utf-8")
    assert f'VERSION = "{ppsspp_install.VERSION}"' in text and ppsspp_install.SHA256 in text
