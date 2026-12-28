# SPDX-License-Identifier: GPL-3.0-or-later
"""A game's files on Windows: where it is installed, the settings written into it, and the results of its own benchmark."""

from __future__ import annotations

import json
import os

import pytest
from fake_game import FC6_FILE, FakeRegistry, cyberpunk_settings, farcry6_report, settings

from game_benchmark import games, gog as gog_games
from game_benchmark.profiles import CYBERPUNK, FARCRY6, PROFILES, SOTTR, for_title


@pytest.fixture(autouse=True)
def gog(monkeypatch):
    """The games GOG's installers registered: none, until a test adds one."""
    entries = []
    monkeypatch.setattr(gog_games, "registered", lambda: entries)
    return entries


@pytest.fixture(autouse=True)
def steam(tmp_path, monkeypatch):
    monkeypatch.setattr(games, "windows_steam", lambda: tmp_path / "Steam")
    return tmp_path / "Steam"


@pytest.fixture(autouse=True)
def ubisoft(monkeypatch):
    monkeypatch.setattr(games, "_ubisoft_folder", lambda _number: "")


def gog_cyberpunk(tmp_path, gog):
    """Cyberpunk 2077 as GOG installs it; its registered program is the launcher. Its game program."""
    folder = tmp_path / "Games/Cyberpunk 2077"
    program = folder / "bin/x64/Cyberpunk2077.exe"
    program.parent.mkdir(parents=True)
    program.write_bytes(b"MZ")
    (folder / f"goggame-{CYBERPUNK.gog}.info").write_text(json.dumps({"name": "Cyberpunk 2077", "playTasks": [
        {"category": "launcher", "isPrimary": True, "path": "REDprelauncher.exe", "type": "FileTask"},
        {"category": "game", "path": "bin\\x64\\Cyberpunk2077.exe", "type": "FileTask"}]}), encoding="utf-8")
    gog.append({"gameid": CYBERPUNK.gog, "path": str(folder), "exe": str(folder / "REDprelauncher.exe")})
    return program


def test_a_gog_game_comes_before_steams(tmp_path, gog, steam):
    assert games.source(CYBERPUNK) == "Not installed" and games.place(CYBERPUNK) is None
    program = gog_cyberpunk(tmp_path, gog)
    game = games.gog_game(CYBERPUNK)
    assert game.program == program and game.arguments == ["--launcher-skip"]
    assert games.source(CYBERPUNK) == "GOG" and games.place(CYBERPUNK) == program.parents[2]


def test_the_game_is_installed_in_one_of_steams_libraries(tmp_path, steam):
    other = tmp_path / "disk"
    (steam / "steamapps").mkdir(parents=True)
    (steam / "steamapps/libraryfolders.vdf").write_text(f'"0" {{ "path" "{other.as_posix()}" }}', encoding="utf-8")
    assert not games.steam_library(SOTTR)
    (other / "steamapps").mkdir(parents=True)
    (other / "steamapps/appmanifest_750920.acf").write_text('"AppState"\n{\n}\n', encoding="utf-8")
    assert games.steam_library(SOTTR)
    assert games.launch_address(SOTTR) == "steam://rungameid/750920"


def test_values_are_written_once():
    registry = FakeRegistry({SOTTR.registry: {"AA": (2, 4), "VSync": (1, 4)}})
    assert games.write_values(SOTTR, registry) == len(SOTTR.values) - 1   # AA was right already
    assert games.write_values(SOTTR, registry) == 0
    assert registry.keys[SOTTR.registry]["VSync"] == (0, 4)


def test_a_result_and_its_frame_times(tmp_path):
    result = tmp_path / "SOTTR_ALLY_2026-12-17_11.24.31.txt"
    result.write_text("Raw Benchmark Statistics for 1 run:\r\n\t\tAverage FPS: 76.6\r\n\t\tNum Frames: 12051\r\n"
                      f"\r\nSettings:\r\n\r\n{settings(VSync='true')}\x00", encoding="utf-8")
    twin = tmp_path / "SOTTR_ALLY_frametimes_2026-12-17_11.24.31.txt"
    twin.write_text("Frame, Time (ms), Delta (ms) , Memory (mb)\r\n", encoding="utf-8")
    read = games.read_result(result)
    assert (read.average, read.frames, read.frametimes) == (76.6, 12051, twin)
    assert games.differences(read, SOTTR) == ["VSync"]
    os.utime(result, (100, 100))
    assert games.results(tmp_path, 50) == [result] and games.results(tmp_path, 200) == []


def test_the_profile_is_found_by_its_title():
    assert for_title("shadow of the tomb raider") is SOTTR and for_title("Other") is None
    assert SOTTR.values["FullscreenWidth"] == 1920 and SOTTR.checked["VSync"] == "false"


def test_every_game_gets_the_same_size_and_keeps_its_refresh_rate():
    assert SOTTR.values["FullscreenWidth"] == 1920 and FARCRY6.values["RenderProfile/ResolutionScale"] == "1"
    for profile in PROFILES:
        assert not [name for name in (*profile.values, *profile.checked) if name.startswith(("RefreshRate", "Refresh Rate"))
                    or "refreshRate" in name]


def test_an_addition_to_a_game_is_no_game(tmp_path, gog):
    gog_cyberpunk(tmp_path, gog)
    gog.append({"gameid": "1", "path": str(tmp_path), "exe": "x.exe", "dependson": CYBERPUNK.gog})
    assert [game.key for game in gog_games.games()] == [f"gog:{CYBERPUNK.gog}"]


def test_the_agreed_settings_are_written_with_their_place_in_a_list(tmp_path):
    path = tmp_path / "UserSettings.json"
    path.write_text(json.dumps(cyberpunk_settings(**{"/graphics/presets/ResolutionScaling": "FSR2",
                                                    "/graphics/advanced/LODPreset": "Low"})), encoding="utf-8")
    assert games.write_settings(path, CYBERPUNK) == 2
    options = {f"{g['group_name']}/{o['name']}": o for g in json.loads(path.read_text())["data"] for o in g["options"]}
    assert options["/graphics/presets/ResolutionScaling"]["value"] == "Off"
    assert options["/graphics/advanced/LODPreset"] == {"name": "LODPreset", "type": "string_list", "value": "High",
                                                        "index": 2, "values": ["Low", "Medium", "High"]}
    assert games.write_settings(path, CYBERPUNK) == 0


def test_settings_without_an_agreed_value_are_refused(tmp_path):
    path = tmp_path / "UserSettings.json"
    data = cyberpunk_settings()
    data["data"][0]["options"].pop(0)
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(games.GameError, match="lack /graphics/presets/QuickPresets"):
        games.write_settings(path, CYBERPUNK)
    with pytest.raises(games.GameError, match="The game has no settings yet"):
        games.write_settings(tmp_path / "missing.json", CYBERPUNK)


def test_a_run_folder_is_counted_when_it_comes_and_when_it_ends(tmp_path):
    assert games.run_folders(tmp_path / "none") == (0, 0)
    (tmp_path / "benchmark_1").mkdir()
    assert games.run_folders(tmp_path) == (1, 0)
    (tmp_path / "benchmark_1" / games.SUMMARY).write_text("{}", encoding="utf-8")
    assert games.run_folders(tmp_path) == (1, 1)


def test_far_crys_settings_are_written_and_the_rest_stays(tmp_path):
    path = tmp_path / FARCRY6.settings
    path.write_bytes(FC6_FILE.replace("\n", "\r\n").encode())
    assert games.write_attributes(path, FARCRY6) == 0                    # the game's own High preset
    assert path.read_bytes().decode() == FC6_FILE.replace("\n", "\r\n")
    path.write_bytes(path.read_bytes().replace(b' Quality="high"', b' Quality="low"'))
    assert games.write_attributes(path, FARCRY6) == 1 and path.read_bytes().decode() == FC6_FILE.replace("\n", "\r\n")
    path.write_text(FC6_FILE.replace(' Quality="high"', ""), encoding="utf-8")
    with pytest.raises(games.GameError, match="lack RenderProfile/Quality"):
        games.write_attributes(path, FARCRY6)
    with pytest.raises(games.GameError, match="The game has no settings yet"):
        games.write_attributes(tmp_path / "missing.xml", FARCRY6)


def test_the_report_is_read(tmp_path):
    path = tmp_path / FARCRY6.report
    path.write_text(farcry6_report(49, 2910, [48, 50]), encoding="utf-8")
    found = games.read_result(path)
    assert (found.average, found.frames, found.seconds) == (49.0, 2910, [48.0, 50.0])
    assert games.differences(found, FARCRY6) == []
    path.write_text("<html></html>", encoding="utf-8")                  # still being written
    with pytest.raises(games.GameError):
        games.read_result(path)


def test_ubisoft_connect_installs_and_starts_it(tmp_path, monkeypatch):
    assert games.source(FARCRY6) == "Not installed" and games.place(FARCRY6) is None
    program = tmp_path / "Far Cry 6 Trial/bin/FarCry6Trial.exe"
    program.parent.mkdir(parents=True)
    program.write_bytes(b"MZ")
    monkeypatch.setattr(games, "_ubisoft_folder", lambda number: str(program.parents[1]) if number == "61402" else "")
    assert games.source(FARCRY6) == "Ubisoft" and games.place(FARCRY6) == program.parents[1]
    assert games.launch_address(FARCRY6) == "uplay://launch/61402/0"
    assert games.store(FARCRY6) == "Ubisoft Connect" and games.store(CYBERPUNK) == "GOG or Steam"
