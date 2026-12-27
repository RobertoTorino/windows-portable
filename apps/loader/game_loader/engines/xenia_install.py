# SPDX-License-Identifier: GPL-3.0-or-later
"""The Xenia this version of the app installs (release.py): the Windows build of one Xenia Canary build on GitHub. Xenia
Canary has no stable releases. It publishes a build for almost every change, tagged with the commit it was built from.

Xenia on Windows keeps its settings, the profiles and the saves (content\\) beside its program by itself. The archive is a
.7z, which Windows' own tar.exe unpacks. Xenia needs Microsoft's Visual C++ runtime (runtime.py)."""

from __future__ import annotations

from .release import Release, tar_extract

VERSION = "9f27f98"                     # the build's tag: the commit it was built from
TAG = VERSION
ASSET = "xenia_canary_windows.7z"       # the same name in every build's release
SHA256 = "1488a97b1120285320ee687b6ec6c8df50046992385f643dcc256315b385058c"
SIZE = 4_055_320                        # bytes
REPO = "xenia-canary/xenia-canary"
CADENCE = "daily"                       # a build for almost every change (tools/check_upstream.py)
PUBLISHED = "2026-12-24T20:49:32Z"      # when GitHub published it: a later release is a newer build
RELEASE = Release("Xenia", "windows-portable-xenia", VERSION,
                  f"https://github.com/{REPO}/releases/download/{TAG}/{ASSET}", SHA256, SIZE, "xenia_canary.exe",
                  tar_extract)
RUNTIME_DLLS = ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_atomic_wait.dll")   # its imports

# A game full screen. Xenia does not write a value from the command line into its settings.
GAME_ARGS = ("--fullscreen=true",)
