# SPDX-License-Identifier: GPL-3.0-or-later
"""Logwatch: keeps the logs of Windows, the apps and the emulators, and finds what went wrong. bc250-windows' Logwatch
made for a handheld: the recorder runs as the user, without an administrator, and reads as little as it can."""

APP_NAME = "Logwatch"
APP_ID = "windows-portable-logwatch"
EXE_NAME = "Logwatch"   # the program's file name in a release
SUITE = "windows-portable-suite"
__version__ = "0.2.0"

from pathlib import Path

from bc250_core import AppInfo

ROOT = Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT / "images" / f"{APP_ID}.webp"

# Settings in %APPDATA%\windows-portable-suite\windows-portable-logwatch.ini, the log in %LOCALAPPDATA%\windows-portable-suite\windows-portable-logwatch\ (bc250_core.applog)
INFO = AppInfo(app_id=APP_ID, name=APP_NAME, version=__version__, logo=LOGO_PATH, tag_prefix="wp-logwatch-v",
               settings_org=SUITE, settings_ini=True)

__all__ = ["APP_ID", "APP_NAME", "EXE_NAME", "INFO", "LOGO_PATH", "ROOT", "SUITE", "__version__"]
