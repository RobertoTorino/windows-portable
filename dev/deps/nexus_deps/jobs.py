# SPDX-License-Identifier: GPL-3.0-or-later
"""A job for core's UpdateChecker that may fail. An error that leaves its thread aborts the app (PyQt6)."""

from __future__ import annotations

import sys
from collections.abc import Callable


def safely(job: Callable[[], object]) -> Callable[[], object]:
    """*job*, giving None when it raises; the error goes to sys.excepthook, which is the app's log."""
    def run() -> object:
        try:
            return job()
        except Exception as error:  # noqa: BLE001  (any error: logged, and the window says the check failed)
            sys.excepthook(type(error), error, error.__traceback__)
            return None
    return run
