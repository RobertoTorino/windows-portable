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


def reports() -> Path:
    """Windows Error Reporting's folders."""
    return Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "Microsoft" / "Windows" / "WER"
