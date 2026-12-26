# SPDX-License-Identifier: GPL-3.0-or-later
"""The shadPS4 this version of the app installs (release.py): the Windows build of a tagged release on GitHub, shadPS4.exe
alone in a zip. It needs Microsoft's Visual C++ runtime (runtime.py).

A folder user\\ beside shadPS4.exe is its portable mode, when it starts in its own folder: its settings (config.json), the
saves (home\\), the system modules (sys_modules\\), the hotkeys (input_config\\) and its log are in there. The parts are
shadPS4 Manager's (its emulator.py)."""

from __future__ import annotations

from pathlib import Path

from .release import Release

VERSION = "0.21.0"
TAG = f"v.{VERSION}"                    # shadPS4 tags its releases "v.0.21.0"
ASSET = "shadps4-win64-sdl-0.21.0.zip"
SHA256 = "95295b8f109663f70c2dac685e6232aa97be1353f6ed0a5d5e0c5dd24a797d88"
SIZE = 31_725_856                       # bytes
REPO = "shadps4-emu/shadPS4"
RELEASE = Release("shadPS4", "windows-portable-shadps4", VERSION,
                  f"https://github.com/{REPO}/releases/download/{TAG}/{ASSET}", SHA256, SIZE, "shadPS4.exe")
RUNTIME_DLLS = ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_atomic_wait.dll")   # its imports
USER = "user"
GAME_ARGS = ("-f", "true", "-g")        # full screen, then the game's eboot.bin; shadPS4 ends with the game


def install(home: Path, **more) -> str:
    """The release in portable mode; its version. *more* goes to Release.install."""
    version = RELEASE.install(home, **more)
    (home / USER).mkdir(exist_ok=True)
    return version
