# SPDX-License-Identifier: GPL-3.0-or-later
"""Game Loader: plays the games of your emulators from one place: PS2, PSP, PS3, PS4, PS Vita and XBOX 360."""

APP_NAME = "Game Loader"
APP_ID = "windows-portable-loader"
EXE_NAME = "Game-Loader"   # the program's file name in a release
SUITE = "windows-portable-suite"
__version__ = "0.17.1"

from pathlib import Path

from bc250_core import AppInfo

ROOT = Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT / "images" / f"{APP_ID}.webp"

# Settings in %APPDATA%\windows-portable-suite\windows-portable-loader.ini, the log in %LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\ (bc250_core.applog)
INFO = AppInfo(app_id=APP_ID, name=APP_NAME, version=__version__, logo=LOGO_PATH, tag_prefix="wp-loader-v",
               settings_org=SUITE, settings_ini=True)

__all__ = ["APP_ID", "APP_NAME", "EXE_NAME", "INFO", "LOGO_PATH", "ROOT", "SUITE", "__version__"]
