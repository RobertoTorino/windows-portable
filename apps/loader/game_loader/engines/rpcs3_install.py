# SPDX-License-Identifier: GPL-3.0-or-later
"""The RPCS3 this version of the app installs (release.py): one of its Windows builds. RPCS3 has no stable releases. It
publishes a build for every change (RPCS3/rpcs3-binaries-win, a release per build) and now and then tags a version
(v0.0.44, in RPCS3/rpcs3). A tagged build is no better than another: 20681 has a graphics fault that 20690 repairs. The archive is a .7z, which Windows' own tar.exe unpacks. RPCS3 needs Microsoft's Visual
C++ runtime (runtime.py), and does not run from a temporary folder.

RPCS3 keeps everything beside rpcs3.exe: its settings (config\\, GuiConfigs\\), the PS3's drives with the installed games and
the saves (dev_hdd0\\) and with the firmware (dev_flash\\), and its log (log\\RPCS3.log)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from bc250_core.platform import NO_WINDOW

from .base import EngineError
from .release import Release, tar_extract

LANDMARK = "0.0.44"                     # the tagged version before the build
BUILD = 20783                           # RPCS3's build number
VERSION = f"{LANDMARK}-{BUILD}"         # as RPCS3 names its builds
COMMIT = "127867be7ace3eb40b2bdc0ac0b2e75bfedce18b"
CADENCE = "daily"                       # compared as a build (tools/check_upstream.py)
REPO = "RPCS3/rpcs3"                    # the tagged versions
TAG = f"v{LANDMARK}"
BUILDS = "RPCS3/rpcs3-binaries-win"     # the Windows builds: where the archive is
BUILD_TAG = f"build-{COMMIT}"
ASSET = "rpcs3-v0.0.44-20783-127867be_win64_msvc.7z"
SHA256 = "86704603ad1889da591bed5cfa05b57631681e931db2b3482f176e7be6fde79d"
SIZE = 36_659_823                       # bytes
RELEASE = Release("RPCS3", "windows-portable-rpcs3", VERSION,
                  f"https://github.com/{BUILDS}/releases/download/{BUILD_TAG}/{ASSET}", SHA256, SIZE, "rpcs3.exe",
                  tar_extract)
RUNTIME_DLLS = ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll")
GAME_ARGS = ("--no-gui", "--fullscreen")    # the game alone and full screen; RPCS3 ends with the game
LOG = Path("log") / "RPCS3.log"         # a new one on every start
INSTALL_TIMEOUT = 7200                  # s: one file. A package can be 40 GB, on an SD card


def run_quiet(home: Path, *args: str) -> str:
    """RPCS3 without a window (--headless), for an install; what it wrote in its log, "" when it wrote none. Its exit
    code says nothing of the outcome. OSError when it did not start, EngineError when it did not end in time."""
    log = home / LOG
    before = _time(log)
    try:
        subprocess.run([str(RELEASE.program(home)), "--headless", *args], cwd=home, stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=INSTALL_TIMEOUT, check=False,
                       creationflags=NO_WINDOW if sys.platform == "win32" else 0)
    except subprocess.TimeoutExpired:
        raise EngineError(f"RPCS3 did not finish in {INSTALL_TIMEOUT // 3600} hours") from None
    if _time(log) == before:
        return ""
    return log.read_text(encoding="utf-8", errors="replace")


def _time(path: Path) -> int:
    try:
        return path.stat().st_mtime_ns
    except OSError:
        return 0
