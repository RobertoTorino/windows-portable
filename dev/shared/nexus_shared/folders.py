# SPDX-License-Identifier: GPL-3.0-or-later
"""A Nexus app's own data folder, and the environment for a Windows PowerShell it starts."""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path

from bc250_core.platform import local_data


def app_data(app_id: str) -> Path:
    """A Nexus app's own data folder, where its install.ps1 writes the icon too: %LOCALAPPDATA%\\<app id>."""
    return local_data() / app_id


def powershell_env(env: Mapping[str, str] | None = None) -> dict[str, str]:
    """*env* (this process's environment when not given) for a Windows PowerShell it starts: without PSModulePath,
    so Windows PowerShell makes its own. A Python started from the Microsoft Store's PowerShell 7 has that
    PowerShell's modules in it, and Windows PowerShell keeps a Store path: it loaded PowerShell 7's Utility and
    Archive, so Get-FileHash was missing and Expand-Archive failed."""
    found = dict(os.environ if env is None else env)
    for name in [name for name in found if name.upper() == "PSMODULEPATH"]:
        del found[name]
    return found


__all__ = ["app_data", "powershell_env"]
