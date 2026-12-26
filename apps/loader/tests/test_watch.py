# SPDX-License-Identifier: GPL-3.0-or-later
"""The helper beside a game (watch.py), on a real process: it follows one that something else started, closes it on View, LB
and RB held, and ends with its exit code."""

from __future__ import annotations

import subprocess
import sys

import pytest

from game_loader import __main__ as entry, watch

windows_only = pytest.mark.skipif(sys.platform != "win32", reason="Windows' processes")


class Pad:
    """View, LB and RB held from the start."""

    def __init__(self, held=True):
        self.left = [("button", name, True) for name in ("back", "leftshoulder", "rightshoulder")] if held else []

    def events(self):
        now, self.left = self.left, []
        return now

    def close(self):
        pass


def sleeper(code="import time; time.sleep(60)"):
    return subprocess.Popen([sys.executable, "-c", code])


@windows_only
def test_it_follows_a_process_to_its_exit_code():
    process = sleeper("import sys, time; time.sleep(0.3); sys.exit(7)")
    running = watch.Running(process.pid)
    assert running.poll() is None
    assert running.wait() == 7 and running.poll() == 7
    process.wait()


@windows_only
def test_the_buttons_end_a_game_that_does_not_close():
    process = sleeper()
    code = watch.main(["psp", str(process.pid)], pad=Pad, hold=0.1, grace=0.2, heat=lambda log: None, notice=lambda: None)
    assert process.wait(5) == 1 and code == 1


@windows_only
def test_a_game_that_is_gone_already():
    process = sleeper("")
    process.wait()

    def gone(pid):
        raise OSError("gone")
    assert watch.main(["psp", str(process.pid)], attach=gone) == 1


def test_what_it_does_not_know():
    assert watch.main([]) == 2 and watch.main(["psx", "1"]) == 2 and watch.main(["psp", "x"]) == 2


def test_the_program_has_the_helper(monkeypatch):
    asked = []
    monkeypatch.setattr(watch, "main", lambda args: asked.append(args) or 5)
    monkeypatch.setattr(sys, "argv", ["game_loader", *watch.helper_command("psp", 12)[-3:]])
    assert entry.main() == 5 and asked == [["psp", "12"]]
    assert watch.helper_command("psp", 12)[1:3] == ["-m", "game_loader"]
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert watch.helper_command("psp", 12) == [sys.executable, "--watch", "psp", "12"]
