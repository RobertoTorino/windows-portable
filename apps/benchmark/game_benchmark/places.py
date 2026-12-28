# SPDX-License-Identifier: GPL-3.0-or-later
"""Where the series are. Logwatch looks at running(): while that file is there, it reads as little as it can."""

from __future__ import annotations

from pathlib import Path

from bc250_core.platform import suite_data

from . import APP_ID, SUITE


def data() -> Path:
    return suite_data(SUITE) / APP_ID


def runs() -> Path:
    return data() / "runs"


def running() -> Path:
    return data() / "running"
