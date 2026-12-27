# SPDX-License-Identifier: GPL-3.0-or-later
"""The hourly check in the background: silent when all is well, a message whose click opens the window, one check per
app and user, and the shortcut install.ps1 writes."""

from __future__ import annotations

import time
from pathlib import Path

from nexus_deps import APP_NAME, ROOT, hourly
from nexus_deps.hourly import Hourly, Note


def run(qapp, check) -> tuple[Hourly, list, list]:
    said, opened = [], []
    made = Hourly("Nexus Dependencies", check, opened.append, notify=lambda *text: said.append(text) or True, first_ms=0)
    end = time.monotonic() + 5
    while (made.worker.running or time.monotonic() < end - 4.7) and time.monotonic() < end:
        qapp.processEvents()
        time.sleep(0.01)
    made.timer.stop()
    return made, said, opened


def test_all_well_says_nothing(qapp):
    assert run(qapp, Note)[1] == []


def test_a_message_opens_the_window_with_fix(qapp):
    made, said, opened = run(qapp, lambda: Note("Updates: winget (1).", True))
    assert said == [("Nexus Dependencies", "Updates: winget (1).")]
    made.clicked()
    assert opened == [True]


def test_a_check_that_fails_says_nothing(qapp):
    def broken():
        raise OSError("offline")
    assert run(qapp, broken)[1] == []


def test_one_check_per_app_and_user(qapp, monkeypatch, tmp_path):
    monkeypatch.setattr(hourly.instance, "lock_path", lambda name: str(tmp_path / f"{name}.lock"))
    first = hourly.hold("deps-test")
    assert first is not None and hourly.hold("deps-test") is None
    first.unlock()
    again = hourly.hold("deps-test")
    assert again is not None
    again.unlock()


def test_the_shortcut_is_the_installers():
    name = hourly.shortcut(APP_NAME, Path("x")).name
    text = (ROOT / "install.ps1").read_text(encoding="utf-8")
    assert f"$AppName = '{APP_NAME}'" in text and '"$AppName hourly check.lnk"' in text and name == f"{APP_NAME} hourly check.lnk"
    assert "'nexus_deps', '--hourly'" in (ROOT / "run.ps1").read_text(encoding="utf-8")
