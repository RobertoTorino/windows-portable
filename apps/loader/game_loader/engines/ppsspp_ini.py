# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app sets in PPSSPP's settings: memstick\\PSP\\SYSTEM\\ppsspp.ini in PPSSPP's folder (ppsspp_install.py). The user
has no page for them (owner, 26-12-2026: the app sets the most important ones itself). OWN is the whole list. A key that
is not in it keeps PPSSPP's own default: Vulkan, a picture as sharp as the screen, VSync on.

Never while PPSSPP runs: it keeps its settings in memory and writes the whole file back when it closes. It reads a missing
key as its default. It writes "Key = Value" under [Section], booleans as True and False, with a UTF-8 byte order mark
first and CRLF line ends on Windows. The file is changed line by line: every other line stays as PPSSPP wrote it.

The controller needs nothing: PPSSPP maps an XBOX controller (XInput), the handheld's own, at its first start."""

from __future__ import annotations

from pathlib import Path

from . import inifile, ppsspp_install

# (section, key, value, what it does), as PPSSPP 1.20.4 names them (Core\Config.cpp)
OWN = (("General", "CheckForNewVersion", "False", "its notice of a newer release off"),)


def settings_path(home: Path) -> Path:
    """ppsspp.ini in the PPSSPP folder *home*."""
    return ppsspp_install.memstick(home) / "PSP" / "SYSTEM" / "ppsspp.ini"


def prepare(home: Path) -> list[str]:
    """Brings ppsspp.ini to OWN; what changed, [] when nothing did. OSError is the caller's, who makes sure that PPSSPP
    does not run."""
    path = settings_path(home)
    ini = inifile.read(path)
    done = []
    for section, key, value, what in OWN:
        if (ini.get(section, key) or "").lower() != value.lower():
            ini.set(section, key, value)
            done.append(what)
    if done:
        inifile.write(path, ini)
    return done
