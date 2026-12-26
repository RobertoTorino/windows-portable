# SPDX-License-Identifier: GPL-3.0-or-later
"""The bash the tools' tests run. On Windows a bare "bash" starts C:\\Windows\\System32\\bash.exe (WSL) wherever PATH has
Git's, since Windows looks in its own folder first (CI's Windows runner has it), so there it is Git's by its path."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path


def find_bash() -> str | None:
    if sys.platform == "win32" and (git := shutil.which("git")):
        for folder in Path(git).resolve().parents:
            if (folder / "bin" / "bash.exe").is_file() and (folder / "usr").is_dir():
                return str(folder / "bin" / "bash.exe")
    return shutil.which("bash")


BASH = find_bash()
