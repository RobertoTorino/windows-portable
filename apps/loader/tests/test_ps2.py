# SPDX-License-Identifier: GPL-3.0-or-later
"""PS2 games and PCSX2: the scan and its titles, the BIOS copied for PCSX2, what the app sets in PCSX2.ini, and the engine."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from conftest import make_bios, make_ps2_disc, ps2_iso_bytes, system_cnf
from game_loader.engines import Game, Pcsx2, inifile, pcsx2_bios, pcsx2_ini, pcsx2_install, ps2_games, ps2_titles

INDEX = '''# PCSX2 Game Database!
SLPM-60104:
  name: "刺青の声" # Fatal Frame
  name-en: "Zero - Shisei no Koe"
SLUS-21553:
  name: "Lumines Plus"
  compat: 5
SLUS-29999:
  name: "The \\"Quoted\\" Game"
SCUS-00000:
  region: "NTSC-U"
'''


@pytest.fixture
def ps2(tmp_path):
    return Pcsx2(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [tmp_path / "card"])


def games_home(tmp_path) -> Path:
    return tmp_path / "me" / "Games" / "PS2"


def read(home) -> inifile.IniFile:
    return inifile.read(pcsx2_ini.settings_path(home))


# The games

def test_system_cnf_and_the_serial():
    assert ps2_games.read_system_cnf(system_cnf()) == ("SLUS-12345", "1.00")
    assert ps2_games.read_system_cnf(b"boot2=cdrom0:SLPS_123.45;1\nver=2.01\n") == ("SLPS-12345", "2.01")
    assert ps2_games.read_system_cnf(b"nothing here") == ("", "")
    assert ps2_games.serial_of("DATA\\SLES_500.03") == "SLES-50003"


def test_files_that_are_no_ps2_games(tmp_path):
    for name, data in (("other", ps2_iso_bytes({"README.TXT": b"x"})), ("empty", b"\0" * 40000),
                       ("none", ps2_iso_bytes({"SYSTEM.CNF": b"VMODE = NTSC\r\n"}))):
        (tmp_path / f"{name}.iso").write_bytes(data)
        assert ps2_games.read_disc(tmp_path / f"{name}.iso") is None
    assert ps2_games.read_disc(tmp_path / "gone.iso") is None


def test_a_serial_is_cut_out_of_a_files_name():
    for name in ("SLUS_215.53.Lumines Plus", "SLUS-21553 Lumines Plus", "Lumines Plus [SLUS-21553]"):
        assert ps2_games.file_title(name) == "Lumines Plus"
    assert ps2_games.file_title("SLUS_215.53") == "SLUS_215.53"                 # nothing else left


def test_the_titles_of_pcsx2s_catalog(tmp_path):
    assert ps2_titles.titles(tmp_path) == {}
    path = ps2_titles.path_of(tmp_path)
    path.parent.mkdir()
    path.write_text(INDEX, encoding="utf-8")
    assert ps2_titles.titles(tmp_path) == {"SLPM-60104": "Zero - Shisei no Koe", "SLUS-21553": "Lumines Plus",
                                           "SLUS-29999": 'The "Quoted" Game'}
    path.write_text('SLUS-21553:\n  name: "Renamed"\n')
    os.utime(path, (1, 1))
    assert ps2_titles.titles(tmp_path) == {"SLUS-21553": "Renamed"}


def test_the_games_of_the_folder_and_the_card(tmp_path, ps2):
    make_ps2_disc(games_home(tmp_path) / "mine.iso", "SLUS_215.53")
    (tmp_path / "card" / "Games" / "PS2").mkdir(parents=True)
    (tmp_path / "card" / "Games" / "PS2" / "Gran Turismo 4.chd").write_bytes(b"MComprHD")
    assert [(g.title, g.code) for g in ps2.games()] == [("Gran Turismo 4", ""), ("mine", "SLUS-21553")]
    path = ps2_titles.path_of(ps2.home)                                         # with PCSX2 installed
    path.parent.mkdir(parents=True)
    path.write_text(INDEX, encoding="utf-8")
    game = ps2.games()[1]
    assert game.title == "Lumines Plus" and ps2.pictures(game) == (None, None)
    assert ps2.removal(game, []) == ([game.file], "")


# The BIOS

def test_the_bios_is_asked_for_and_copied(tmp_path, ps2):
    assert ps2.needs() == "BIOS" and (games_home(tmp_path) / "BIOS").is_dir()
    dump = make_bios(games_home(tmp_path) / "BIOS")
    assert ps2.needs() == ""
    assert ps2.prepare()[:2] == ["SCPH-70012.bin copied", "SCPH-70012.nvm copied"]
    assert read(ps2.home).get("Filenames", "BIOS") == dump.name and ps2.prepare() == []
    dump.write_bytes(b"\1" * 65)
    assert ps2.prepare() == ["SCPH-70012.bin copied"]
    dump.unlink()
    assert ps2.needs() == ""                                                    # PCSX2 has its copy


def test_the_bios_on_a_card(tmp_path, ps2):
    make_bios(tmp_path / "card" / "Games" / "PS2" / "BIOS", "card.bin")
    assert ps2.needs() == "" and "card.bin copied" in ps2.prepare()
    make_bios(games_home(tmp_path) / "BIOS", "own.bin")
    assert [d.name for d in pcsx2_bios.dumps(pcsx2_bios.folder(ps2.home))] == ["card.bin"]
    assert "own.bin copied" in ps2.prepare() and read(ps2.home).get("Filenames", "BIOS") == "card.bin"


# PCSX2.ini

def test_a_first_start_gets_pcsx2s_own_defaults(tmp_path):
    assert pcsx2_ini.prepare(tmp_path) == [
        "made from its own defaults", "its setup wizard skipped", "its own updates off",
        "the mouse pointer hidden in a game", "its Big Picture mode off", "no question before a game ends",
        "the resolution at 3x", "player 1 on the first controller", "Select and Start end a game"]
    ini = read(tmp_path)
    assert ini.get("UI", "SettingsVersion") == "1" and ini.get("Hotkeys", "OpenPauseMenu") == "Keyboard/Escape"
    assert ini.get("Hotkeys", "ShutdownVM") == pcsx2_ini.QUIT_CHORD and ini.get("Filenames", "BIOS") is None
    assert ini.get("Pad1", "Cross") == "SDL-0/FaceSouth" and ini.get("Pad1", "Type") == "DualShock2"
    raw = pcsx2_ini.settings_path(tmp_path).read_bytes()
    assert raw.count(b"\r\n") == raw.count(b"\n") > 600 and not raw.startswith(b"\xef\xbb\xbf")
    assert pcsx2_ini.prepare(tmp_path) == []


def test_the_resolution_is_3x_unless_the_user_chose_another(tmp_path):
    path = pcsx2_ini.settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    for before, after in (("1", "3"), ("4", "4"), ("1.25", "1.25")):
        path.write_text(f"[UI]\nSettingsVersion = 1\n\n[EmuCore/GS]\nupscale_multiplier = {before}\n")
        pcsx2_ini.prepare(tmp_path)
        assert read(tmp_path).get("EmuCore/GS", "upscale_multiplier") == after


def test_what_the_user_set_stays(tmp_path):
    path = pcsx2_ini.settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"[UI]\r\nSettingsVersion = 1\r\nTheme = blue\r\n\r\n[Pad1]\r\nType = DualShock2\r\n"
                     b"Cross = SDL-1/FaceEast\r\nStart = Keyboard/Return\r\n\r\n[Hotkeys]\r\nShutdownVM = \r\n\r\n"
                     b"[EmuCore/GS]\r\nupscale_multiplier = 2\r\n")
    pcsx2_ini.prepare(tmp_path)
    ini = read(tmp_path)
    assert ini.get("UI", "Theme") == "blue" and ini.get("EmuCore/GS", "upscale_multiplier") == "2"
    assert ini.get("Pad1", "Cross") == "SDL-1/FaceEast" and ini.get("Pad1", "Start") == "Keyboard/Return"
    assert ini.get("Hotkeys", "ShutdownVM") == "" and ini.get("UI", "ConfirmShutdown") == "false"
    assert b"\n" not in path.read_bytes().replace(b"\r\n", b"")


# The engine

def test_the_command_and_the_saves(tmp_path, ps2):
    game = Game("ps2", Path("D:/Games/PS2/A b.iso"), "A")
    assert ps2.command(game) == [str(ps2.program()), "-nogui", "-fullscreen", "-batch", "--", str(game.file)]
    assert ps2.saves() == [("Memory cards", "0"), ("Save states", "0")]
    for name in ("memcards/Mcd001.ps2", "memcards/Mcd001.ps2.20261226.bak", "sstates/a.00.p2s"):
        (ps2.home / name).parent.mkdir(parents=True, exist_ok=True)
        (ps2.home / name).write_bytes(b"x")
    assert ps2.saves() == [("Memory cards", "1"), ("Save states", "1")]


def test_the_same_pcsx2_as_the_manager():
    """Both use one PCSX2 folder while PCSX2 Manager is still there: another release in one would undo the other's."""
    manager = Path(__file__).resolve().parents[2] / "pcsx2" / "pcsx2_manager" / "emulator.py"
    if not manager.is_file():
        pytest.skip("PCSX2 Manager is gone")
    text = manager.read_text(encoding="utf-8")
    assert f'VERSION = "{pcsx2_install.VERSION}"' in text and pcsx2_install.SHA256 in text
