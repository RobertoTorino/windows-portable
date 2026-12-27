# SPDX-License-Identifier: GPL-3.0-or-later
"""The Vita3K this version of the app installs (release.py): the Windows build of one build on GitHub. Vita3K has no stable
releases. It publishes a build for every change, tagged with its number. The archive is a .7z, which Windows' own tar.exe
unpacks. Vita3K needs Microsoft's Visual C++ runtime (runtime.py).

A folder portable\\ beside Vita3K.exe is its portable mode: its settings, its log and the PS Vita's storage (portable\\fs)
are in there. Vita3K plays only what it has installed in that storage. It installs a firmware file (--firmware) and a .pkg
with its license key (--pkg, --zrif) without a window, and quits. It installs a .vpk, a .zip or a dumped game's folder only
when it is started with it, and then it starts the game. So the app closes it as soon as its window opens (owner,
29-10-2026)."""

from __future__ import annotations

import ctypes
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

from bc250_core import play

from .base import EngineError
from .release import Release, tar_extract

VERSION = "4790"                        # Vita3K's build number
TAG = VERSION
ASSET = "vita3k-4790-4cd05ed48-windows-x86_64.7z"
SHA256 = "fb13b28a920f079a0e5d72870c370b1b6a31a3f82f8f6abb1b804bce2883de1b"
SIZE = 24_882_646                       # bytes
REPO = "Vita3K/Vita3K-builds"           # a release per build
CADENCE = "daily"                       # a build for every change (tools/check_upstream.py)
RELEASE = Release("Vita3K", "windows-portable-vita3k", VERSION,
                  f"https://github.com/{REPO}/releases/download/{TAG}/{ASSET}", SHA256, SIZE, "Vita3K.exe", tar_extract)
RUNTIME_DLLS = ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_atomic_wait.dll")   # its imports
PORTABLE = "portable"
GAME_ARGS = ("-r",)                     # then the title ID of an installed game
LIBRARY_TITLE = "Vita3K v"              # its library window: "Vita3K v0.2.1 4282-4b3addb3"
INSTALL_TIMEOUT = 900                   # s: one firmware file or game
WATCH_S = 0.2                           # how often take() looks for Vita3K's window


def install(home: Path, **more) -> str:
    """The release in portable mode; its version. *more* goes to Release.install."""
    version = RELEASE.install(home, **more)
    (home / PORTABLE).mkdir(exist_ok=True)
    return version


def run_quiet(home: Path, *args: str) -> None:
    """Vita3K for an install without a window. Its exit code says nothing of the outcome: the caller looks at what it
    wrote. OSError when it did not start, EngineError when it did not end in time."""
    try:
        subprocess.run([str(RELEASE.program(home)), *args], cwd=home, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=INSTALL_TIMEOUT, check=False)
    except subprocess.TimeoutExpired:               # its text would name the license key
        raise EngineError(f"Vita3K did not finish in {INSTALL_TIMEOUT // 60} minutes") from None


def take(home: Path, content: Path, timeout: float = INSTALL_TIMEOUT, has_window: Callable[[int], bool] | None = None,
         popen: Callable[..., subprocess.Popen] = subprocess.Popen) -> None:
    """A .vpk, a .zip or a dumped game's folder installed by Vita3K, which is closed once its window shows. An update or an
    add-on starts no game: Vita3K then ends by itself. The same errors as run_quiet."""
    has_window = has_window or _window_shows
    process = popen([str(RELEASE.program(home)), "--frontend", "sdl", str(content)], cwd=home, stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.monotonic() + timeout
    try:
        while process.poll() is None and not has_window(process.pid):
            if time.monotonic() > end:
                raise EngineError(f"Vita3K did not finish in {timeout / 60:.0f} minutes")
            time.sleep(WATCH_S)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait(30)


def _window_shows(pid: int) -> bool:
    return sys.platform == "win32" and bool(play.main_windows(pid))


def minimize_library(pid: int) -> str:
    """Vita3K always opens its library window beside the game (owner, 05-11-2026: with a TV it stayed on the handheld's
    screen). It is minimized, without the focus, once the game's window is up. For play.run(windows=): what it did."""
    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    windows = play.main_windows(pid)
    library = [hwnd for hwnd in windows if _title(hwnd).startswith(LIBRARY_TITLE)]
    if not library or len(windows) == len(library):                # the game's window is not up yet
        return ""
    shown = [hwnd for hwnd in library if not user32.IsIconic(hwnd)]
    for hwnd in shown:
        user32.ShowWindow(hwnd, 7)                                  # SW_SHOWMINNOACTIVE
    return "Vita3K's library window minimized." if shown else ""


def _title(hwnd: int) -> str:
    buffer = ctypes.create_unicode_buffer(256)
    ctypes.windll.user32.GetWindowTextW(hwnd, buffer, len(buffer))  # type: ignore[attr-defined]
    return buffer.value
