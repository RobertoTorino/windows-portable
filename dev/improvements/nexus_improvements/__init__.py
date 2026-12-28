# SPDX-License-Identifier: GPL-3.0-or-later
"""Nexus Improvements: the issues of every app, open, done and to copy to another suite. They are in issues.json beside
the package, and each suite keeps its own. Taken over from bc250-windows' Nexus Improvements (owner, 28-12-2026). A
Nexus app (dev/), run from the checkout and never released."""

from pathlib import Path

from bc250_core import AppInfo

APP_NAME = "Nexus Improvements"
APP_ID = "nexus-improvements"
__version__ = "0.1.0"
INSTANCE = f"{APP_ID}-windows-portable"     # bc250-windows has its own Nexus Improvements: both can be open

ROOT = Path(__file__).resolve().parent.parent
CHECKOUT = ROOT.parents[1]                  # the repository, dev/improvements/ in it
LOGO_PATH = ROOT / "images" / f"{APP_ID}.webp"
ISSUES = ROOT / "issues.json"               # the suite's own issues

INFO = AppInfo(app_id=APP_ID, name=APP_NAME, version=__version__, logo=LOGO_PATH, settings_ini=True)

__all__ = ["APP_ID", "APP_NAME", "CHECKOUT", "INFO", "INSTANCE", "ISSUES", "LOGO_PATH", "ROOT", "__version__"]
