# SPDX-License-Identifier: GPL-3.0-or-later
"""The warning sound when a series needs your hand, and the processes of a game."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from game_benchmark import hand, processes


def test_the_sound_repeats_until_somebody_is_there(qapp):
    rung, there = [], [False]
    alert = hand.HandAlert(used=lambda: there[0], sound=lambda: rung.append(1))
    alert.start()
    for _ in range(hand.REPEAT * 5 * 2):
        alert.tick()
    assert len(rung) == 3
    there[0] = True
    alert.tick()
    assert not alert.timer.isActive() and len(rung) == 3


def test_the_steps_are_numbered():
    assert hand.todo("Run 2 of 5", ("Press B.", "Choose Options.")).splitlines()[1:] == ["1. Press B.", "2. Choose Options."]
    assert isinstance(hand.pressed(), bool)


def test_a_process_is_found_and_ended():
    waits = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        assert waits.pid in processes.find(Path(sys.executable).name.upper()) and processes.find("no-such-program.exe") == []
        processes.end([waits.pid])
        assert waits.wait(10) == 1
    finally:
        waits.kill()
