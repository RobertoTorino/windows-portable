# SPDX-License-Identifier: GPL-3.0-or-later
"""The PPSSPP this version of the app installs (release.py): the Windows build of one release on GitHub.

In its portable mode PPSSPP keeps its memory stick in memstick\\ beside PPSSPPWindows64.exe, with its settings, the saves,
the save states and the memory stick games. An installed.txt beside the program would move it to Documents
(Windows\\main.cpp, InitMemstickDirectory). PPSSPP on Windows does not update itself."""

from __future__ import annotations

from pathlib import Path

from .release import Release

VERSION = "2.0.2"
TAG = f"v{VERSION}"
ASSET = f"PPSSPP-{TAG}-Windows-x64.zip"
SHA256 = "2daea2ef643667d199978168d4a45d15dea50a37d0136a6f5283a68855250b0c"
SIZE = 20_742_586                       # bytes
REPO = "hrydgard/ppsspp"
RELEASE = Release("PPSSPP", "windows-portable-ppsspp", VERSION,
                  f"https://github.com/{REPO}/releases/download/{TAG}/{ASSET}", SHA256, SIZE, "PPSSPPWindows64.exe")
PORTABLE_OFF = "installed.txt"

# A game alone and full screen, PPSSPP's own window never shown: with a game on its command line PPSSPP goes straight to
# the game, and --pause-menu-exit makes its pause menu's Exit end PPSSPP (Core\CmdLine.cpp)
GAME_ARGS = ("--fullscreen", "--pause-menu-exit")


def memstick(home: Path) -> Path:
    return home / "memstick"


def install(home: Path, **more) -> str:
    """The release in portable mode; its version. *more* goes to Release.install."""
    version = RELEASE.install(home, **more)
    (home / PORTABLE_OFF).unlink(missing_ok=True)
    memstick(home).mkdir(exist_ok=True)
    return version
