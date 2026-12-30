# SPDX-License-Identifier: GPL-3.0-or-later
"""Where the recorder has its things: in the app's own folder, beside its log. The app's installer removes them with
--purge."""

from __future__ import annotations

import os
from pathlib import Path

from bc250_core.platform import local_data, roaming_config, suite_data

from . import APP_ID, SUITE


def data() -> Path:
    return suite_data(SUITE) / APP_ID


def days() -> Path:
    """The lines, a day at a time (store.py)."""
    return data() / "days"


def state() -> Path:
    return data() / "state.json"


def skipped() -> Path:
    """How often each ignored line was left out (ignored.py)."""
    return data() / "skipped.json"


def home() -> Path:
    """%LOCALAPPDATA%: the logs of the suite's apps are in there."""
    return local_data()


def settings() -> Path:
    """The app's .ini, where Qt keeps it (the recorder runs without Qt)."""
    return roaming_config() / SUITE / f"{APP_ID}.ini"


def everyone() -> Path:
    return Path(os.environ.get("ProgramData", r"C:\ProgramData"))


def reports() -> Path:
    """Windows Error Reporting's folders."""
    return everyone() / "Microsoft" / "Windows" / "WER"


def _registry(top: str, key: str, name: str) -> str:
    import winreg
    try:
        with winreg.OpenKey(getattr(winreg, top), key, 0, winreg.KEY_READ | winreg.KEY_WOW64_32KEY) as opened:
            return os.path.expandvars(str(winreg.QueryValueEx(opened, name)[0]))
    except OSError:
        return ""


def documents() -> Path:
    """The user's Documents, which OneDrive can have moved."""
    found = _registry("HKEY_CURRENT_USER", r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders", "Personal")
    return Path(found) if found else Path.home() / "Documents"


def _program_files() -> Path:
    return Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))


def steam() -> Path:
    found = _registry("HKEY_CURRENT_USER", r"Software\Valve\Steam", "SteamPath")
    return Path(found) if found else _program_files() / "Steam"


def ubisoft() -> Path:
    found = _registry("HKEY_LOCAL_MACHINE", r"SOFTWARE\Ubisoft\Launcher", "InstallDir")
    return Path(found) if found else _program_files() / "Ubisoft" / "Ubisoft Game Launcher"
