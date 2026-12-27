# SPDX-License-Identifier: GPL-3.0-or-later
"""bc250_core and nexus_shared from the checkout, as run.ps1 puts them on the path, and the app's package."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
APP = Path(__file__).resolve().parents[1]
CORE = APP.parents[1] / "core"
for path in (CORE, APP.parent / "shared", APP):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


@pytest.fixture(scope="session", autouse=True)
def qapp():
    """The application with Nexus's theme, as create_app() sets it for this app."""
    from bc250_core import widgets
    from bc250_core.nexus import NEXUS
    from PyQt6.QtWidgets import QApplication
    widgets.set_theme(NEXUS)
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def settings_in_a_temp_folder(tmp_path, monkeypatch):
    """The .ini settings in a temp folder: no test reads the user's own.
    The suite's folders on Windows (%LOCALAPPDATA%, and %APPDATA% with the Start menu) are there too, and a
    QSettings without a format is an .ini there, never the registry."""
    from PyQt6.QtCore import QSettings
    QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(tmp_path / "config"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    before = QSettings.defaultFormat()
    if sys.platform == "win32":                     # Qt's own format is the registry there
        QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    yield
    QSettings.setDefaultFormat(before)


@pytest.fixture(autouse=True)
def no_tooltip_left():
    """The rounded tooltip lets go of the app after each test (create_app() is not called here)."""
    yield
    from bc250_core.widgets import RoundedToolTip
    RoundedToolTip.uninstall()


@pytest.fixture(autouse=True)
def nothing_is_asked(tmp_path, monkeypatch):
    """No test asks the network or a gh login, and "~" is a temp folder."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "home"))
    from nexus_deps import upstreams
    monkeypatch.setattr(upstreams, "github_token", lambda: "")
