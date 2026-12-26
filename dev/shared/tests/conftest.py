# SPDX-License-Identifier: GPL-3.0-or-later
"""bc250_core and nexus_shared from the checkout, as a Nexus app's run.ps1 puts them on the path."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
SHARED = Path(__file__).resolve().parents[1]
for path in (SHARED.parents[1] / "core", SHARED):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


@pytest.fixture(scope="session")
def qapp():
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])
