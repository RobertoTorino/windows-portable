# SPDX-License-Identifier: GPL-3.0-or-later
"""What Windows logged about a restart: its numbers and values, never its words."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest

from game_benchmark import history, restarts

POWER, WER = "Microsoft-Windows-Kernel-Power", "Microsoft-Windows-WER-SystemErrorReporting"


@pytest.mark.parametrize("provider, number, values, told", [
    (POWER, 41, ["278", "0", "0", "0", "0", "0", "0"], "Windows stopped without a normal shutdown, after blue screen 0x116"),
    (POWER, 41, ["0", "0", "0", "0", "0", "0", "134411816976337210"],
     "Windows stopped without a normal shutdown, the power button was held"),
    (POWER, 41, ["0", "0", "0", "0", "0", "4", "0"], "Windows stopped without a normal shutdown, while it went to sleep or woke"),
    (POWER, 41, ["0"], "Windows stopped without a normal shutdown"),
    (POWER, 524, ["0", "1", "5", "false"], "The battery was at 5 %"),
    (WER, 1001, ["0x00000116 (0x1, 0x2)", "C:\\x.dmp"], "Blue screen 0x116"),
    (WER, 1001, [], "Blue screen"),
    ("User32", 1074, [r"C:\WINDOWS\uus\MoUsoCoreWorker.exe (PC-NAME)", "PC-NAME"],
     "The handheld was restarted or switched off by MoUsoCoreWorker.exe"),
    ("EventLog", 6008, ["6:16:34", "8-12-2026"], "The shutdown before was not expected"),
    ("Display", 4101, ["amdwddmg"], "The graphics driver did not answer and started again"),
    ("Microsoft-Windows-WHEA-Logger", 18, [], "The hardware reported an error")])
def test_an_event_in_our_words(provider, number, values, told):
    assert restarts.words(provider, number, values) == told


def test_the_file_beside_the_series(tmp_path):
    series, asked = history.new("A game", 1_790_000_000.0), []

    def answer(since):
        asked.append(since)
        return json.dumps([{"time": 1_790_000_100, "provider": POWER, "id": 41, "values": ["0"]}])
    line, = restarts.write(tmp_path, series, 1_790_000_050.0, answer)
    assert asked == [1_790_000_050.0 - restarts.BEFORE] and line.endswith("(Kernel-Power 41)")
    assert restarts.read(tmp_path, series) == [line]


@pytest.mark.parametrize("answer, told", [("[]", restarts.NOTHING), ("", restarts.NOTHING), ("no JSON", restarts.UNREAD),
                                          (subprocess.TimeoutExpired("x", 1), restarts.UNREAD), (OSError(1, "x"), restarts.UNREAD)])
def test_without_an_event_the_file_says_so(tmp_path, answer, told):
    def asked(_since):
        if isinstance(answer, Exception):
            raise answer
        return answer
    assert restarts.write(tmp_path, history.new("A game", 1_790_000_000.0), 0, asked) == [told]


@pytest.mark.skipif(sys.platform != "win32", reason="the events are Windows'")
def test_the_real_question_is_understood():
    import time
    assert json.loads(restarts.ask(time.time() + 3600) or "[]") == []
