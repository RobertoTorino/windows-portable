# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app remembers (shelf.py): the games and when they were played, and their pictures as files."""

from __future__ import annotations

import time

from conftest import make_disc
from game_loader import shelf
from game_loader.engines import Ppsspp


def psp(tmp_path):
    return Ppsspp(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [])


def test_the_list_and_the_play_time_come_back(tmp_path):
    make_disc(tmp_path / "me" / "Games" / "PSP" / "a.iso", "Daxter", pictures=True)
    make_disc(tmp_path / "me" / "Games" / "PSP" / "b.iso", "LocoRoco")
    kept = shelf.Shelf(tmp_path / "app", clock=lambda: 1000.0)
    kept.entries = shelf.look([psp(tmp_path)], kept.home)
    daxter, loco = (entry.game for entry in kept.entries)
    kept.started(loco)
    kept.ended(loco, 125)
    kept.save()
    again = shelf.Shelf(tmp_path / "app")
    again.load()
    assert again.entries == kept.entries and again.last(loco) == 1000.0 and again.seconds(loco) == 125
    assert [entry.game for entry in again.recent()] == [loco] and again.last(daxter) == 0
    assert len(list((tmp_path / "app" / "pictures").iterdir())) == 2 and again.entries[1].icon == ""


def test_a_broken_file_is_no_games(tmp_path):
    for text in ("", "[]", '{"games": [{}], "played": {}}', '{"games": 3, "played": {}}'):
        (tmp_path / shelf.FILE).write_text(text, encoding="utf-8")
        kept = shelf.Shelf(tmp_path)
        kept.load()
        assert kept.entries == [] and kept.played == {}


def test_when_and_how_long():
    now = time.mktime((2026, 12, 26, 0, 30, 0, 0, 0, -1))
    assert shelf.when(0, now) == "" and shelf.when(now - 600, now) == "today"
    assert shelf.when(now - 3600, now) == "yesterday" and shelf.when(now - 3 * 86400, now) == "3 days ago"
    assert shelf.when(now - 20 * 86400, now) == "06/12/2026"
    assert [shelf.duration(s) for s in (30, 720, 11100)] == ["less than a minute", "12 min", "3 h 5 min"]
