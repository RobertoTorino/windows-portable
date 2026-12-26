# SPDX-License-Identifier: GPL-3.0-or-later
"""Microsoft's Visual C++ runtime, which some emulators need in Windows itself. Steam and most games install it."""

from __future__ import annotations

import os
import sys
from pathlib import Path

NAME = "Visual C++ runtime"
HELP = "Install it from Microsoft: aka.ms/vs/17/release/vc_redist.x64.exe"


def missing(dlls: tuple[str, ...], system32: Path | None = None) -> list[str]:
    """Which of *dlls* are not in System32; [] when all are there, and off Windows."""
    if system32 is None:
        if sys.platform != "win32":
            return []
        system32 = Path(os.environ.get("SystemRoot") or r"C:\Windows") / "System32"
    return [name for name in dlls if not (system32 / name).is_file()]
