# SPDX-License-Identifier: GPL-3.0-or-later
"""Starting a game, and the helper beside it. The window starts the emulator itself, so nothing comes before the game. Then
it starts this app's own program once more, as <program> --watch <system> <process id>. That helper has no window. It
runs core's play mode (play.run) on the emulator that already runs: View, LB and RB held together close the game, and
the heat warning shows. It ends with the emulator, and it goes on when the window is closed."""

from __future__ import annotations

import ctypes
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

from bc250_core import applog, play
from bc250_core.platform import outside_bundle

from . import APP_ID, SUITE

FLAG = "--watch"
SYNCHRONIZE, TERMINATE, QUERY = 0x100000, 0x0001, 0x1000        # OpenProcess: wait for it, end it, its exit code
WAIT_OBJECT_0, INFINITE = 0, 0xFFFFFFFF


class Running:
    """A process that something else started, with the parts of subprocess.Popen that play.run uses. OSError when it is
    not there."""

    def __init__(self, pid: int) -> None:
        self.pid = pid
        self.returncode: int | None = None
        self._k32 = ctypes.WinDLL("kernel32", use_last_error=True)      # type: ignore[attr-defined]
        self._k32.OpenProcess.restype = ctypes.c_void_p
        self._handle = ctypes.c_void_p(self._k32.OpenProcess(SYNCHRONIZE | TERMINATE | QUERY, False, pid))
        if not self._handle:
            raise ctypes.WinError(ctypes.get_last_error())              # type: ignore[attr-defined]

    def poll(self) -> int | None:
        return self._ended(0)

    def wait(self) -> int | None:
        return self._ended(INFINITE)

    def _ended(self, ms: int) -> int | None:
        if self.returncode is None and self._k32.WaitForSingleObject(self._handle, ctypes.c_ulong(ms)) == WAIT_OBJECT_0:
            code = ctypes.c_ulong()
            self._k32.GetExitCodeProcess(self._handle, ctypes.byref(code))
            self.returncode = code.value
            self._k32.CloseHandle(self._handle)
        return self.returncode

    def terminate(self) -> None:
        if self.returncode is None:
            self._k32.TerminateProcess(self._handle, 1)


def start(command: list[str], cwd: Path) -> subprocess.Popen:
    """The emulator, outside the app's bundle. OSError when it cannot start."""
    with outside_bundle():
        return subprocess.Popen(command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)


def helper_command(system: str, pid: int) -> list[str]:
    """This app's own program as the helper of process *pid*."""
    if getattr(sys, "frozen", False):
        return [sys.executable, FLAG, system, str(pid)]
    return [sys.executable, "-m", __package__, FLAG, system, str(pid)]


def beside(system: str, pid: int) -> subprocess.Popen:
    with outside_bundle():
        return subprocess.Popen(helper_command(system, pid), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def main(args: list[str], attach: Callable[[int], object] = Running, **more) -> int:
    """The helper: [system, process id]. The emulator's exit code; 1 when it was gone already. *more* goes to play.run
    (the tests)."""
    from .engines import ENGINES
    applog.setup(APP_ID, suite=SUITE, private=True)
    log = applog.logger(APP_ID)
    engine = next((kind() for kind in ENGINES if args and kind.key == args[0]), None)
    if engine is None or len(args) < 2 or not args[1].isdigit():
        log.error(f"Play: the helper was started with {args}, which it does not know.")
        return 2
    try:
        program = engine.program()
        return play.run([str(program)], program.parent, log=log.info, start=lambda _command, _cwd: attach(int(args[1])),
                        confirm=engine.confirm, windows=engine.windows, **more)
    except OSError as error:
        log.error(f"Play: {engine.name} ended before the helper was there: {error}")
        return 1


class Session:
    """A game that the window started: ended() once the emulator is gone, and how long it ran."""

    def __init__(self, process, clock: Callable[[], float] = time.monotonic) -> None:
        self.process, self.clock, self.began = process, clock, clock()

    def ended(self) -> bool:
        return self.process.poll() is not None

    @property
    def seconds(self) -> int:
        return int(self.clock() - self.began)
