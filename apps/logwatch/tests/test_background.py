# SPDX-License-Identifier: GPL-3.0-or-later
"""The recorder as a program of its own: what it is told, a full disk, the end of Windows, and the real one started and
stopped."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

from logwatch_manager import ROOT, background, notify, store
from logwatch_manager.records import CRITICAL, Record


def made(steps=(5.0,)):
    calls, waits = [], iter(steps)

    def step(_now):
        calls.append("step")
        value = next(waits, 5.0)
        if isinstance(value, Exception):
            raise value
        return value
    recorder = SimpleNamespace(start=lambda _now: calls.append("start"), step=step, stop=lambda _now, why: calls.append("stop"),
                               changed=lambda _now: calls.append("changed"), purge=lambda _now: calls.append("purge"))
    return recorder, calls


def test_it_does_what_it_is_told():
    recorder, calls = made()
    words = iter(["", background.CHANGED, background.PURGE, background.STOP])
    background.run(recorder, lambda _seconds: next(words), lambda: False, background.Watchdog(lambda: None))
    assert calls == ["start", "step", "step", "changed", "step", "purge", "step", "stop"]


def test_a_full_disk_is_tried_again_later():
    recorder, calls = made((OSError(28, "No space left"),))
    asked, words = [], iter(["", background.STOP])

    def wait(seconds):
        asked.append(seconds)
        return next(words)
    background.run(recorder, wait, lambda: False, background.Watchdog(lambda: None))
    assert asked == [background.AGAIN, 5.0] and calls[-1] == "stop"


def test_when_windows_ends_it_makes_no_step_more():
    recorder, calls = made()
    background.run(recorder, lambda _seconds: "", iter([False, True]).__next__, background.Watchdog(lambda: None))
    assert calls == ["start", "step"]                                   # stop() is the hidden window's: Host


def test_the_watchdog_counts_looks_without_a_step():
    dog = background.Watchdog(lambda: None)
    dog.steps = 1
    assert not dog.look() and not any(dog.look() for _ in range(background.STUCK - 1))
    dog.steps = 2
    assert not dog.look() and [dog.look() for _ in range(background.STUCK)][-1]


def test_from_the_checkout_it_gets_no_shortcut(monkeypatch):
    started = []
    monkeypatch.setattr(background, "running", lambda: bool(started))
    monkeypatch.setattr(background.platform, "start_program", started.append)
    assert background.turn_on() == "" and started[0][1:] == ["-m", "logwatch_manager", "--record"]
    assert not background.link().exists()


def test_the_message_is_for_what_is_new():
    lines = [Record(300.0, CRITICAL, "system", "Windows", "a", "Stopped"), Record(200.0, CRITICAL, "system", "Windows", "a", "Stopped"),
             Record(250.0, 2, "system", "x.exe", "a", "Crashed")]
    assert [r.time for r in notify.news(100.0, lambda: lines)] == [300.0, 200.0]
    assert [r.time for r in notify.news(200.0, lambda: lines)] == [300.0]


def test_a_game_is_never_disturbed():
    home = r"C:\Users\x\AppData\Local"
    ours = home + r"\windows-portable-suite"
    assert notify.is_ours(ours + r"\portal\app\Windows-Portable-Suite.exe", home)
    assert not notify.is_ours(ours + r"\windows-portable-rplay\app\Remote-Play.exe", home)
    assert not notify.is_ours(ours + r"\windows-portable-rpcs3\emulator\rpcs3.exe", home)
    assert not notify.is_ours(r"D:\Games\game.exe", home)


def test_the_message_is_drawn(qapp):
    message = notify.Message("Windows", "Stopped without a normal shutdown " * 20)
    message.show()
    qapp.processEvents()
    assert message.labels[0].text() == "Windows" and message.labels[1].text().endswith("…")
    message.close()


@pytest.mark.skipif(sys.platform != "win32", reason="the recorder is Windows'")
def test_the_real_one_starts_records_and_stops(tmp_path, monkeypatch):
    """Under a name of its own, so a recorder that runs on this machine is left alone."""
    monkeypatch.setattr(background, "APP_ID", f"logwatch-test-{os.getpid()}")
    ini = tmp_path / "Roaming" / "windows-portable-suite" / "windows-portable-logwatch.ini"
    ini.parent.mkdir(parents=True)
    ini.write_text("[General]\nsystem=false\nnetwork=false\n")
    code = (f"import sys; sys.path[:0] = {[str(ROOT), str(ROOT.parents[1] / 'core')]!r}; "
            f"from logwatch_manager import background; background.APP_ID = {background.APP_ID!r}; sys.exit(background.main())")
    process = subprocess.Popen([sys.executable, "-c", code])
    try:
        assert background._until(background.running)
        days = tmp_path / "Local" / "windows-portable-suite" / "windows-portable-logwatch" / "days"
        assert background._until(lambda: store.totals(days).lines >= 2)
        assert background.tell(background.CHANGED)
        assert background._until(lambda: any("settings changed" in r.text for r in store.last(days)))
        time.sleep(0.2)
        assert background.tell(background.STOP) and process.wait(10) == 0
        assert not background.running() and "Recording stopped" in store.last(days)[0].text
    finally:
        process.kill()
