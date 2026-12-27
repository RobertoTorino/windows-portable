# SPDX-License-Identifier: GPL-3.0-or-later
"""The window on made results: a row's symbol, version and buttons, the words behind Info, the counts in the header, and
Fix, which asks first and never moves a pin. Nothing here reads the machine or the network."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialogButtonBox, QLabel

from nexus_deps.dependencies import (
    CheckResult, DependencyStatus, EnvironmentVersion, ToolStatus, Vulnerability, load_apps, load_catalog, load_tools,
)
from nexus_deps.fix_dialog import ConfirmDialog, FixDialog, confirm_text
from nexus_deps.fixes import Plan, Step
from nexus_deps.main_window import MainWindow
from nexus_deps.system import Source, Update
from nexus_deps.words import package_text, source_text, tool_text

SAMPLE = Path(__file__).with_name("sample_catalog.toml")
HERE = r"C:\Suite\venv"
PACKAGES = {item.name: item for item in load_catalog(SAMPLE)}
TOOLS = {item.name: item for item in load_tools(SAMPLE)}
APPS = load_apps(SAMPLE)
NOTHING = CheckResult([], [], frozenset())


def wait_for(done, seconds: float = 8.0) -> bool:
    from PyQt6.QtWidgets import QApplication
    end = time.monotonic() + seconds
    while not done() and time.monotonic() < end:
        QApplication.processEvents()
        time.sleep(0.01)
    return done()


@pytest.fixture
def make(qapp):
    """The window on a result and the machine's sources. Fix's question is answered No unless a test passes *ask*."""
    windows = []

    def window(result=NOTHING, system=(), ask=lambda plan: None, **how) -> MainWindow:
        made = MainWindow(list(PACKAGES.values()), list(TOOLS.values()), APPS, check=lambda: result,
                          system=lambda: tuple(system), ask=ask, **how)
        windows.append(made)
        assert wait_for(lambda: not made.checking and made.refresh_button.isEnabled())
        return made
    yield window
    for made in windows:
        if made.fix_dialog is not None:
            wait_for(lambda made=made: not made.fix_dialog.running)
            made.fix_dialog.reject()
        wait_for(lambda made=made: not made.checking)
        made.close()


def package(name: str, version: str, latest: str, **how) -> DependencyStatus:
    return DependencyStatus(PACKAGES[name], (EnvironmentVersion(HERE, ("xenia",), version, **how),), latest)


def says(command: str) -> tuple[str, ...]:
    return sys.executable, "-c", command


def test_a_row_for_every_package_and_program(make):
    window = make()
    assert list(window.package_rows) == list(PACKAGES) and list(window.tool_rows) == list(TOOLS)
    row = window.package_rows["PyQt6"]
    assert row.info.toolTip() == "About PyQt6" and row.step_button.isHidden() and row.move_button.isHidden()


def test_a_packages_symbol_and_version(make):
    cve = Vulnerability("CVE-2027-1", "A leak", "47", "https://example.com/cve")
    window = make(CheckResult([
        package("PyQt6", "6.11.0", "6.12.0"), package("pygame-ce", "", "2.5.8"),
        DependencyStatus(PACKAGES["cryptography"], (EnvironmentVersion(HERE, ("xenia",), "46.0.0", (), (cve,)),), "46.0.0"),
        DependencyStatus(PACKAGES["tzdata"], (), "2025.2")], [], frozenset({"xenia"})))
    rows = window.package_rows
    assert [(rows[name].kind, rows[name].version.text()) for name in ("PyQt6", "pygame-ce", "cryptography", "tzdata")] == [
        ("update", "6.11.0 → 6.12.0"), ("bad", ""), ("bad", "46.0.0"), ("off", "2025.2")]
    assert "CVE-2027-1" in rows["cryptography"].info.text_ and "fixed in 47" in rows["cryptography"].info.text_
    assert rows["PyQt6"].state.toolTip() == "PyPI has 6.12.0"
    assert (window.bad.number.text(), window.newer.number.text()) == ("2", "1")
    assert window.bad.symbol.toolTip() == "pygame-ce, cryptography"


def test_a_program_that_is_missing_and_one_nobody_needs(make):
    window = make(CheckResult([], [ToolStatus(TOOLS["Visual C++ Redistributable"]), ToolStatus(TOOLS["PowerShell"], r"C:\ps.exe"),
                                   ToolStatus(TOOLS["pnputil"])], frozenset({"xenia"})))
    rows = window.tool_rows
    assert [rows[name].kind for name in ("Visual C++ Redistributable", "PowerShell", "pnputil")] == ["bad", "ok", "off"]
    assert "needs it" in rows["Visual C++ Redistributable"].state.toolTip()
    assert "Advice:" in rows["Visual C++ Redistributable"].info.text_ and "ps.exe" in rows["PowerShell"].info.text_


def test_the_users_name_is_not_in_the_words(monkeypatch):
    monkeypatch.setenv("USERPROFILE", r"C:\Users\someone")
    monkeypatch.setenv("LOCALAPPDATA", r"C:\Users\someone\AppData\Local")
    assert "someone" not in tool_text(TOOLS["PowerShell"], r"C:\Users\someone\AppData\Local\x\ps.exe", frozenset(), APPS)


def test_the_rows_of_this_pc_the_emulators_and_the_pins(make):
    move = Step("pin", "Xenia's pin", says("pass"))
    window = make(system=(
        Source("rust", "Rust", (Update("rustup", "1.29.2", "1.29.3"),), step=Step("rustup", "Rust", says("pass"))),
        Source("venv", "Python venv", error="offline", step=Step("pip", "x", says("pass"))),
        Source("upstream-xenia", "Xenia", (Update("Xenia", "54386cb", "b85977e"),), group="emulators", move=move),
        Source("upstream-pcsx2", "PCSX2", detail="2.8.2", group="emulators"),
        Source("firmware", "Firmware", problem="The file is gone.", group="pins")))
    rows = window.system_rows
    assert {key: (row.kind, row.version.text()) for key, row in rows.items()} == {
        "rust": ("update", "1"), "venv": ("error", ""), "upstream-xenia": ("update", "54386cb → b85977e"),
        "upstream-pcsx2": ("ok", "2.8.2"), "firmware": ("bad", "")}
    assert [key for key, row in rows.items() if not row.step_button.isHidden()] == ["rust"]
    assert [key for key, row in rows.items() if not row.move_button.isHidden()] == ["upstream-xenia"]
    assert window.groups["emulators"].count() == 2 and window.groups["pins"].count() == 1
    assert [step.kind for step in window.plan.steps] == ["rustup"]                 # Fix never moves a pin
    assert "The file is gone." in rows["firmware"].info.text_ and "offline" in rows["venv"].info.text_


def test_checking_again_replaces_the_rows(make):
    sources = [Source("rust", "Rust", (Update("rustup", "1", "2"),))]
    window = make(system=sources)
    window._system = lambda: (Source("rust", "Rust"),)
    window.refresh_button.click()
    assert window.newer.symbol.toolTip() == "Checking" and not window.refresh_button.isEnabled()
    assert wait_for(lambda: window.refresh_button.isEnabled())
    assert window.system_rows["rust"].kind == "ok" and window.groups["system"].count() == 1


def test_a_check_that_fails_leaves_the_window(qapp, make):
    def broken():
        raise RuntimeError("boom")
    window = make()
    window._check = window._system = broken
    window.refresh_button.click()
    assert wait_for(lambda: window.refresh_button.isEnabled())
    assert {row.kind for row in (*window.package_rows.values(), *window.system_rows.values())} == {"error"}


def test_a_rows_button_asks_for_its_own_step(make):
    asked: list[Plan] = []
    pin = Step("pin", "Xenia's pin", says("pass"))
    rust = Step("rustup", "Rust", says("pass"))
    window = make(system=(Source("rust", "Rust", (Update("rustup", "1", "2"),), step=rust),
                          Source("upstream-xenia", "Xenia", (Update("Xenia", "a", "b"),), group="emulators", move=pin)),
                  ask=lambda plan: asked.append(plan))
    window.system_rows["rust"].step_button.click()
    window.system_rows["upstream-xenia"].move_button.click()
    assert asked == [Plan((rust,)), Plan((pin,))] and window.fix_dialog is None      # answered No


def test_a_release_above_the_apps_cap_can_be_taken(make):
    asked: list[Plan] = []
    owners = tuple(source.owner for source in PACKAGES["cryptography"].sources)
    status = DependencyStatus(PACKAGES["cryptography"], (EnvironmentVersion(HERE, owners, "46.0.0"),), "999.0")
    window = make(CheckResult([status], [], frozenset(owners)), ask=lambda plan: asked.append(plan))
    row = window.package_rows["cryptography"]
    assert row.kind == "update" and not row.move_button.isHidden() and "Move cap" in row.info.text_
    row.move_button.click()
    assert asked[0].steps[0].command[-2:] == (asked[0].steps[0].command[-2], "cryptography")
    assert asked[0].steps[0].command[-2].endswith("move_requirement.py") and not window.plan


def test_fix_runs_the_plan_and_checks_again(make):
    step = Step("rustup", "Rust", says("print('done it')"))
    window = make(system=(Source("rust", "Rust", (Update("rustup", "1", "2"),), step=step),), ask=lambda plan: plan)
    assert window.fix_button.isEnabled() and window.fix_button.toolTip() == "Fix: Rust"
    window._system = lambda: (Source("rust", "Rust"),)
    window.fix_button.click()
    assert wait_for(lambda: not window.fix_dialog.running and window.refresh_button.isEnabled())
    assert window.system_rows["rust"].kind == "ok"
    window.fix_dialog.reject()
    assert not window.fix_button.isEnabled() and window.fix_button.toolTip() == "Nothing to fix"


def test_fix_is_offered_at_once_when_asked_for(make):
    asked: list[Plan] = []
    step = Step("rustup", "Rust", says("pass"))
    make(system=(Source("rust", "Rust", (Update("rustup", "1", "2"),), step=step),), offer_fix=True,
         ask=lambda plan: asked.append(plan))
    assert asked == [Plan((step,))]


def test_the_steps_stop_at_the_first_that_fails(qapp):
    dialog = FixDialog(Plan((Step("pip", "first", says("raise SystemExit(3)")), Step("pip", "second", says("print('x')")))))
    ended = []
    dialog.ended.connect(lambda *_: ended.append(True))
    dialog.start()
    assert wait_for(lambda: bool(ended)) and not dialog.running
    text = " ".join(label.text() for label in dialog.findChildren(QLabel))
    assert "second" not in text or "3" in text
    dialog.reject()


def test_the_question_names_every_command_and_has_a_box_per_package(qapp):
    plan = Plan((Step("rustup", "Rust", ("rustup", "update")),
                 Step("pip", "2 packages", ("python", "-m", "pip", "install", "mkdocs", "pytest"), packages=("mkdocs", "pytest"))))
    assert "rustup update" in confirm_text(plan)
    dialog = ConfirmDialog(plan)
    assert [box.text() for box in dialog.boxes[1]] == ["mkdocs", "pytest"] and dialog.chosen() == plan
    dialog.boxes[1][0].setChecked(False)
    assert dialog.chosen().steps[1].command[-2:] == ("install", "pytest")
    assert dialog.all_boxes[1].checkState() == Qt.CheckState.PartiallyChecked
    dialog.boxes[1][1].setChecked(False)
    assert len(dialog.chosen().steps) == 1 and dialog.buttons.button(QDialogButtonBox.StandardButton.Yes).isEnabled()
    dialog.close()


def test_the_words_escape_what_comes_from_outside():
    text = source_text(Source("x", "X", (Update("<b>x</b>", "1", "2"),), links=(("a & b", "https://x.y/?a='b'"),)))
    assert "<li>&lt;b&gt;x&lt;/b&gt; 1 → 2</li>" in text and "a &amp; b" in text and "='b'" not in text
    bad = Vulnerability("CVE-1", "<script>", "", "https://x.y")
    status = DependencyStatus(PACKAGES["PyQt6"], (EnvironmentVersion(HERE, ("xenia",), "6.11", (), (bad,)),), "6.12")
    assert "<script>" not in package_text(status, frozenset({"xenia"}), APPS)


def test_the_window_fits_the_ally(make):
    window = make(system=[Source(f"s{n}", "Source", group=group) for n, group in enumerate(["system", "emulators", "pins"] * 4)])
    hint = window.minimumSizeHint()
    assert hint.width() <= 1280 and hint.height() <= 720


def test_a_second_launch_opens_no_window(qapp, monkeypatch):
    import nexus_deps.__main__ as entry
    asked = []
    monkeypatch.setattr("bc250_core.app.create_app", lambda *a, **k: qapp)
    monkeypatch.setattr(entry.instance, "already_running", lambda app_id: asked.append(app_id) or True)
    monkeypatch.setattr("sys.argv", ["nexus_deps"])
    assert entry.main() == 0 and asked == [entry.INSTANCE]
