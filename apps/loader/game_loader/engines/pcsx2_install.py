# SPDX-License-Identifier: GPL-3.0-or-later
"""The PCSX2 this version of the app installs (release.py): the Windows build of one stable release on GitHub.

An empty portable.txt beside pcsx2-qt.exe is PCSX2's portable mode: its settings, the BIOS, the memory cards and the save
states are in its folder too, not in Documents. The archive is a .7z, which Windows' own tar.exe unpacks. PCSX2's own
updater is off (pcsx2_ini.py). Release.replaced() says when another build is there all the same."""

from __future__ import annotations

from pathlib import Path

from .release import Release, tar_extract

VERSION = "2.8.2"
TAG = f"v{VERSION}"
ASSET = f"pcsx2-{TAG}-windows-x64-Qt.7z"
SHA256 = "7dfc829ca1994cc1045ac49f05e39b6cf968b72e6a374c40e05c2a2b4ac200b4"
SIZE = 25_670_075                       # bytes
REPO = "PCSX2/pcsx2"
RELEASE = Release("PCSX2", "windows-portable-pcsx2", VERSION,
                  f"https://github.com/{REPO}/releases/download/{TAG}/{ASSET}", SHA256, SIZE, "pcsx2-qt.exe", tar_extract)
MARKER = "portable.txt"

# A game alone and full screen: -nogui hides PCSX2's main window, -batch ends PCSX2 with the game (its -help)
GAME_ARGS = ("-nogui", "-fullscreen", "-batch")


def install(home: Path, **more) -> str:
    """The release in portable mode; its version. *more* goes to Release.install."""
    version = RELEASE.install(home, **more)
    (home / MARKER).write_text("", encoding="utf-8")
    return version


def remove(home: Path) -> None:
    RELEASE.remove(home, MARKER)
