# SPDX-License-Identifier: GPL-3.0-or-later
"""Nexus Website: an article that presents the portal and every app in it, as the suite's website. It is written from
the checkout, so it keeps up with the suite. A Nexus app (dev/), run from the checkout and never released."""

from pathlib import Path

from bc250_core import AppInfo

APP_NAME = "Nexus Website"
APP_ID = "nexus-website"
__version__ = "0.1.0"

ROOT = Path(__file__).resolve().parent.parent
CHECKOUT = ROOT.parents[1]                  # the repository, dev/website/ in it
LOGO_PATH = ROOT / "images" / f"{APP_ID}.webp"

# Settings in %APPDATA%\nexus-website\nexus-website.ini, as every Nexus app's
INFO = AppInfo(app_id=APP_ID, name=APP_NAME, version=__version__, logo=LOGO_PATH, settings_ini=True)

__all__ = ["APP_ID", "APP_NAME", "CHECKOUT", "INFO", "LOGO_PATH", "ROOT", "__version__"]
