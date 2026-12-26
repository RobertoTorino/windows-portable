# SPDX-License-Identifier: GPL-3.0-or-later
"""tools/text_check.py: a hint in a window is one or two short lines (writing.md; owner, 01-11-2026), what a script
prints is text, a button's name is no article, and podman and Vale may be the ones in WSL."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import text_check  # noqa: E402


def test_a_long_hint_is_listed_and_a_short_one_is_not():
    long = "word " * 40
    source = f'a = hint_label("Short and clear.")\nb = widgets.hint_label("{long}")\nc = QLabel("{long}")\n'
    assert [(p.line, p.kind) for p in text_check.check_hints("apps/x/window.py", source)] == [(2, "long hint")]


def test_a_list_in_a_window_is_no_long_sentence():
    """An info window has plain text: its lists are lines that start with "• " (26-12-2026)."""
    items = "".join(f"\n• The Y button of this card: it reads the list again, number {n}." for n in range(6))
    assert text_check.check_rules("apps/x/panes.py", 1, f"The card does all of this for you:{items}\n\nThat is all.") == []
    chained = text_check.check_rules("apps/x/panes.py", 1, "This is a list:\n• Read: it reads one; it writes one.")
    assert [p.kind for p in chained] == ["semicolon"]


def test_only_python_files_have_hints():
    assert text_check.check_hints("docs/apps/ssd.md", "hint_label") == []


def test_what_a_powershell_script_prints_is_text():
    source = """# Info "a comment is not text at all"
Info "Installing $AppName in $(Join-Path $Home 'x') for you"
Die 'You can''t do this as administrator.'
Info 'Done'
$env:NAME = "$a\\b"
Write-Host "Say `"yes`" to go on now"
"""
    assert text_check.passages("apps/x/install.ps1", source) == [
        (2, "Installing thing in thing for you"), (3, "You can't do this as administrator."),
        (6, 'Say "yes" to go on now')]
    assert text_check.wanted("apps/x/install.ps1") and not text_check.wanted("tools/x.ps1")


def match(text: str, marked: str, kind: str = "grammar") -> dict:
    return {"rule": {"id": "SOME_RULE", "issueType": kind},
            "context": {"text": text, "offset": text.index(marked), "length": len(marked)}}


def test_a_button_is_no_article():
    assert not text_check._lt_wanted(match("The A button opens it.", "The A"), set())
    assert not text_check._lt_wanted(match("Not yet: A marks it.", "A marks"), set())
    assert not text_check._lt_wanted(match("**A** on the Your games card", "the Your"), set())
    assert text_check._lt_wanted(match("It has an cards.", "an cards"), set())


def test_the_portals_texts_are_read():
    source = '[apps.x]\nname = "X Check"\nsummary = "Checks the x."\ntag = "wp-x-v1.0.0"\n'
    assert text_check.passages("portal/apps.toml", source) == [(2, "X Check"), (3, "Checks the x.")]


def test_a_program_that_is_only_in_wsl_runs_there(monkeypatch):
    class Done:
        returncode = 0

    monkeypatch.setattr(text_check.shutil, "which", lambda name: "wsl.exe" if name == "wsl" else None)
    monkeypatch.setattr(text_check.sys, "platform", "win32")
    monkeypatch.setattr(text_check.subprocess, "run", lambda *a, **k: Done())
    text_check.command_for.cache_clear()
    try:
        assert text_check.command_for("vale") == ("wsl", "-e", "vale")
        Done.returncode = 1
        text_check.command_for.cache_clear()
        assert text_check.command_for("vale") is None
    finally:
        text_check.command_for.cache_clear()


def test_vales_lines_are_the_files_lines(monkeypatch):
    """Vale names the copy with its own path (WSL's, on Windows), and its line is the passage's in the file."""
    import json

    class Done:
        stderr = ""
        stdout = json.dumps({"/mnt/c/tmp/0.md": [{"Check": "write-good.Passive", "Match": "was made", "Line": 3,
                                                  "Message": "passive"}]})

    monkeypatch.setattr(text_check, "command_for", lambda name: (name,))
    monkeypatch.setattr(text_check.subprocess, "run", lambda *a, **k: Done())
    found = text_check.check_vale({"docs/x.md": [(4, "One."), (9, "It was made.")]})
    assert [(p.path, p.line, p.kind) for p in found] == [("docs/x.md", 9, "advice")]
