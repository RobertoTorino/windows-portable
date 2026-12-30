# SPDX-License-Identifier: GPL-3.0-or-later
"""The logs of 3DMark, the games, the stores and the installers."""

from __future__ import annotations

import os
from datetime import datetime

import pytest

from logwatch_manager import places, programs
from logwatch_manager.records import ERROR, INFO, WARNING, Record

NOW = datetime(2026, 12, 30, 14, 46).timestamp()


def put(path, text, time=NOW):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    os.utime(path, (time, time))


def test_3dmark_gets_its_day_and_its_reason(tmp_path):
    memory: dict = {}
    log = tmp_path / "3DMark" / "3DMark.log"
    night = datetime(2026, 12, 30, 0, 5).timestamp()
    put(log, "23:58:00.000 INFO  started\n23:59:00.000 ERROR could not ask the website\n"
             "00:04:00.000 INFO workload: x Message: The device was removed. More words\n"
             "00:05:00.000 ERROR BenchmarkRunError\n  a second line\n00:05:01.000 INFO half", night)
    mark = programs.ThreeDMark(tmp_path, memory)
    first, website, _why, failed = mark.poll(NOW)
    assert [datetime.fromtimestamp(r.time).day for r in (first, website, failed)] == [29, 29, 30]
    assert (website.level, website.finding) == (WARNING, "")
    assert (failed.level, failed.finding) == (ERROR, "A test failed: The device was removed")
    assert failed.text.endswith("a second line") and failed.source == "games"
    assert mark.poll(NOW) == [] == programs.ThreeDMark(tmp_path, memory).poll(NOW)
    put(log, "10:00:00.000 INFO new\n")                         # a new, shorter file
    assert [r.text for r in programs.ThreeDMark(tmp_path, memory).poll(NOW)] == ["new"]
    assert programs.ThreeDMark(tmp_path / "none", {}).poll(NOW) == []


@pytest.fixture
def last(tmp_path):
    return programs.LastLines(tmp_path / "Documents", tmp_path / "Local", tmp_path / "All", tmp_path / "Steam", tmp_path / "Ubisoft")


def failed(name, finding="Crashed in x.dll", time=NOW, text="x"):
    return Record(time, ERROR, "system", name, text, finding)


def test_the_last_lines_of_a_game_that_failed(tmp_path, last):
    folder = tmp_path / "Documents" / "Shadow of the Tomb Raider"
    put(folder / "new.log", "\n".join(f"line {n}" for n in range(100)))
    put(folder / "old.log", "an old run", NOW - 3600)
    found, = last.told([failed("SOTTR.exe")], NOW)
    assert found.level == INFO and found.source == "games" and found.name == "SOTTR.exe"
    assert found.text.splitlines()[0] == "The last lines of new.log:" and found.text.splitlines()[1] == "line 60"
    assert last.told([failed("SOTTR.exe")], NOW + 5) == []                  # the crash and the exit code are one failure
    assert len(last.told([failed("SOTTR.exe", "Ended with error 0xC0000005", NOW + 90)], NOW + 90)) == 1


def test_what_did_not_fail_is_not_read(tmp_path, last):
    put(tmp_path / "Steam" / "logs" / "console.txt", "words")
    for record in (failed("steam.exe", ""), failed("steam.exe", time=NOW - 3600), failed("other.exe")):
        assert last.told([record], NOW) == []
    assert len(last.told([failed("steam.exe", "Stopped responding")], NOW)) == 1


@pytest.mark.parametrize("code, tells", [("0", False), ("3010", False), ("1602", False), ("1", True), ("0xC0000005", True)])
def test_an_installer_that_failed(tmp_path, last, code, tells):
    put(tmp_path / "Local" / "Temp" / "setup.log", "Could not write")
    found = last.told([failed("GameSetup.exe", "", text=f"GameSetup.exe ended with code {code}.")], NOW)
    assert bool(found) is tells
    if tells:
        assert (found[0].level, found[0].finding) == (WARNING, f"The installer ended with code {code}")
        assert "Could not write" in found[1].text


def test_the_folders_are_there_without_the_stores(monkeypatch):
    monkeypatch.setattr(places, "_registry", lambda *_: "")
    assert places.documents().name == "Documents" and places.steam().name == "Steam"
    assert places.ubisoft().name == "Ubisoft Game Launcher"
