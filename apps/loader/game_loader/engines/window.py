# SPDX-License-Identifier: GPL-3.0-or-later
"""What an engine reads from an emulator's own windows while a game runs."""

from __future__ import annotations

import ctypes


def title(hwnd: int) -> str:
    """The text in the window's title bar."""
    buffer = ctypes.create_unicode_buffer(256)
    ctypes.windll.user32.GetWindowTextW(hwnd, buffer, len(buffer))  # type: ignore[attr-defined]
    return buffer.value
