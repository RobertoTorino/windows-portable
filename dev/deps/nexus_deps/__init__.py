# SPDX-License-Identifier: GPL-3.0-or-later
"""Nexus Dependencies: what the suite's apps need on this machine (Python packages and programs), what is missing or
outdated, and a fix for it. Taken over from bc250-windows' Nexus Dependencies (owner, 27-12-2026). A Nexus app (dev/),
run from the checkout and never released."""

from pathlib import Path

from bc250_core import AppInfo

APP_NAME = "Nexus Dependencies"
APP_ID = "nexus-deps"
__version__ = "0.1.0"
SUITE = "windows-portable"                  # the suite the repository is: its catalog, catalogs/<suite>.toml
INSTANCE = f"{APP_ID}-{SUITE}"              # bc250-windows has its own Nexus Dependencies: both can be open

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent
CHECKOUT = ROOT.parents[1]                  # the repository, dev/deps/ in it
CATALOG = PACKAGE / "catalogs" / f"{SUITE}.toml"
LOGO_PATH = ROOT / "images" / f"{APP_ID}.webp"

# Settings in %APPDATA%\nexus-deps\nexus-deps.ini, as every Nexus app's
INFO = AppInfo(app_id=APP_ID, name=APP_NAME, version=__version__, logo=LOGO_PATH, settings_ini=True)

__all__ = ["APP_ID", "APP_NAME", "CATALOG", "CHECKOUT", "INFO", "INSTANCE", "LOGO_PATH", "ROOT", "SUITE", "__version__"]
