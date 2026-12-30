# SPDX-License-Identifier: GPL-3.0-or-later
"""--record: the recorder as a program of its own without a window, and how the window starts, stops and asks it. It runs as
the user who signed in, with no more rights than that user, and Windows starts it at sign-in with a shortcut in the user's
Startup folder. So nothing needs an administrator, and nothing is left behind after an uninstall.

The recorder holds a named mutex while it runs, and listens to three named events: stop, changed (the settings) and purge.
install.ps1 sets the stop event before it replaces the program. A hidden window hears that Windows shuts down or the user
signs out, so the recording ends with a line of its own."""

from __future__ import annotations

import ctypes
import os
import sqlite3
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

from bc250_core import applog, platform

from . import APP_ID, SUITE, places
from .recorder import Recorder
from .records import RECORDER

FLAG = "--record"
STOP, CHANGED, PURGE = "stop", "changed", "purge"
SIGNALS = (STOP, CHANGED, PURGE)
WAIT = 10                               # s a second recorder waits for the first to end (an update, a restart)
AGAIN = 30                              # s after an error of the disk
STUCK, LOOK = 10, 30                    # looks without a step, and s between two: the time asleep does not count
SYNCHRONIZE, MODIFY = 0x100000, 0x0002
TIMEOUT = 258
WM_QUERYENDSESSION, WM_ENDSESSION = 0x0011, 0x0016


def name(word: str) -> str:
    """A name of ours among Windows' own, one per signed-in user."""
    return f"Local\\{APP_ID}-{word}"


def _kernel():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    handle, word, text = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_wchar_p
    for call in (kernel.CreateMutexW, kernel.CreateEventW, kernel.OpenMutexW, kernel.OpenEventW, kernel.GetCurrentProcess):
        call.restype = handle
    kernel.CreateMutexW.argtypes = [handle, ctypes.c_int, text]
    kernel.CreateEventW.argtypes = [handle, ctypes.c_int, ctypes.c_int, text]
    kernel.OpenMutexW.argtypes = kernel.OpenEventW.argtypes = [word, ctypes.c_int, text]
    kernel.WaitForSingleObject.argtypes = [handle, word]
    kernel.SetPriorityClass.argtypes = [handle, word]
    kernel.SetProcessInformation.argtypes = [handle, ctypes.c_int, handle, word]
    for call in (kernel.SetEvent, kernel.CloseHandle, kernel.ReleaseMutex):
        call.argtypes = [handle]
    return kernel


# --- The window's side ----------------------------------------------------------------------------------------------

def running() -> bool:
    if sys.platform != "win32":
        return False
    kernel = _kernel()
    handle = kernel.OpenMutexW(SYNCHRONIZE, 0, name("recorder"))
    if handle:
        kernel.CloseHandle(handle)
    return bool(handle)


def tell(word: str) -> bool:
    """Whether a recorder that runs was told *word*, one of SIGNALS."""
    if sys.platform != "win32":
        return False
    kernel = _kernel()
    handle = kernel.OpenEventW(MODIFY, 0, name(word))
    if not handle:
        return False
    try:
        return bool(kernel.SetEvent(handle))
    finally:
        kernel.CloseHandle(handle)


def command(flag: str) -> list[str]:
    """This program with *flag*: the installed one, or Python without a console from the checkout."""
    if getattr(sys, "frozen", False):
        return [sys.executable, flag]
    program = Path(sys.executable).with_name("pythonw.exe")
    return [str(program if program.is_file() else sys.executable), "-m", __package__, flag]


def link() -> Path:
    return platform.start_menu() / "Startup" / f"{RECORDER}.lnk"


def turn_on() -> str:
    """Starts the recorder, now and at every sign-in. Why not, or "". From the checkout only now: there is no program a
    shortcut could start."""
    try:
        if getattr(sys, "frozen", False):
            platform.make_shortcut(link(), Path(sys.executable), FLAG, icon=Path(sys.executable), description=RECORDER)
        if not running():
            platform.start_program(command(FLAG))
    except (OSError, RuntimeError) as error:
        return str(error)
    return "" if _until(running) else "It did not start."


def turn_off() -> str:
    """Stops the recorder and takes it out of the sign-in. Why not, or ""."""
    try:
        link().unlink(missing_ok=True)
    except OSError as error:
        return str(error)
    tell(STOP)
    return "" if _until(lambda: not running()) else "It did not stop."


def _until(there: Callable[[], bool], seconds: float = WAIT) -> bool:
    ends = time.monotonic() + seconds
    while not there():
        if time.monotonic() >= ends:
            return False
        time.sleep(0.1)
    return True


# --- The recorder's side --------------------------------------------------------------------------------------------

class _Class(ctypes.Structure):                         # WNDCLASSW
    _fields_ = [("style", ctypes.c_uint), ("procedure", ctypes.c_void_p), ("extra", ctypes.c_int),
                ("window_extra", ctypes.c_int), ("instance", ctypes.c_void_p), ("icon", ctypes.c_void_p),
                ("cursor", ctypes.c_void_p), ("brush", ctypes.c_void_p), ("menu", ctypes.c_wchar_p),
                ("name", ctypes.c_wchar_p)]


class _Power(ctypes.Structure):                         # PROCESS_POWER_THROTTLING_STATE
    _fields_ = [("version", ctypes.c_uint32), ("control", ctypes.c_uint32), ("state", ctypes.c_uint32)]


class Host:
    """The recorder's place in Windows: the mutex, the events and the hidden window."""

    def __init__(self, ends: Callable[[], None]) -> None:
        self.kernel, self.user = _kernel(), ctypes.WinDLL("user32", use_last_error=True)
        self.ends = ends                                # Windows shuts down: what to do before it ends this process
        self.mutex = self.kernel.CreateMutexW(None, 0, name("recorder"))
        self.events: list[int] = []
        self.procedure = None

    def alone(self) -> bool:
        """Whether this is the only recorder now. 0x80: the one before ended without letting go."""
        return bool(self.mutex) and self.kernel.WaitForSingleObject(self.mutex, WAIT * 1000) in (0, 0x80)

    def open(self) -> None:
        self.events = [self.kernel.CreateEventW(None, 0, 0, name(word)) for word in SIGNALS]
        self._window()
        # Behind everything else, on the processor's saving cores where there are any
        me = self.kernel.GetCurrentProcess()
        self.kernel.SetPriorityClass(me, 0x4000)                                # BELOW_NORMAL_PRIORITY_CLASS
        saving = _Power(1, 1, 1)                                                # PROCESS_POWER_THROTTLING_EXECUTION_SPEED
        self.kernel.SetProcessInformation(me, 4, ctypes.byref(saving), ctypes.sizeof(saving))

    def _window(self) -> None:
        user, handle = self.user, ctypes.c_void_p
        kind = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, handle, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t)
        user.DefWindowProcW.argtypes = [handle, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
        user.DefWindowProcW.restype = ctypes.c_ssize_t
        user.CreateWindowExW.restype = handle
        user.CreateWindowExW.argtypes = [ctypes.c_uint32, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint32,
                                         *[ctypes.c_int] * 4, handle, handle, handle, handle]

        def procedure(window, message, word, more) -> int:
            if message == WM_QUERYENDSESSION:
                return 1
            if message == WM_ENDSESSION:
                if word:
                    self.ends()
                return 0
            return user.DefWindowProcW(window, message, word, more)
        self.procedure = kind(procedure)                # kept while the window is there
        made = _Class(procedure=ctypes.cast(self.procedure, handle), name=f"{APP_ID}-recorder")
        user.RegisterClassW(ctypes.byref(made))
        user.CreateWindowExW(0, made.name, RECORDER, 0, 0, 0, 0, 0, None, None, None, None)

    def wait(self, seconds: float) -> str:
        """The signal that came, or "" after *seconds* or a message of Windows."""
        waited = (ctypes.c_void_p * len(self.events))(*self.events)
        found = self.user.MsgWaitForMultipleObjects(len(self.events), waited, 0, max(1, round(seconds * 1000)), 0x04FF)
        if found < len(self.events):
            return SIGNALS[found]
        message = ctypes.create_string_buffer(64)       # MSG
        while found != TIMEOUT and self.user.PeekMessageW(message, None, 0, 0, 1):
            self.user.DispatchMessageW(message)
        return ""

    def close(self) -> None:
        for event in self.events:
            self.kernel.CloseHandle(event)
        self.kernel.ReleaseMutex(self.mutex)
        self.kernel.CloseHandle(self.mutex)


class Watchdog:
    """A look at Windows that never comes back would end the recording without a word. So a thread sees whether steps are
    still made, and starts the recorder again when none was for five minutes."""

    def __init__(self, stuck: Callable[[], None]) -> None:
        self.stuck, self.steps, self.last, self.same = stuck, 0, 0, 0

    def start(self) -> None:
        threading.Thread(target=self._watch, name="watchdog", daemon=True).start()

    def look(self) -> bool:
        """Whether it is stuck, asked every LOOK seconds."""
        self.same = self.same + 1 if self.steps == self.last else 0
        self.last = self.steps
        return self.same >= STUCK

    def _watch(self) -> None:
        while True:
            time.sleep(LOOK)
            if self.look():
                self.stuck()
                return


def run(recorder: Recorder, wait: Callable[[float], str], ended: Callable[[], bool], watchdog: Watchdog,
        now: Callable[[], float] = time.time) -> None:
    """The recording, until it is told to stop or Windows ends."""
    recorder.start(now())
    while not ended():
        watchdog.steps += 1
        try:
            seconds = recorder.step(now())
        except (OSError, sqlite3.Error) as error:       # a full disk: what was read waits in the memory
            applog.once(f"The lines could not be written: {error}.")
            seconds = AGAIN
        word = wait(seconds)
        if word == STOP:
            recorder.stop(now(), "it was turned off, or the app is updated")
            return
        if word == CHANGED:
            recorder.changed(now())
        elif word == PURGE:
            recorder.purge(now())


def _makers() -> dict[str, Callable]:
    from . import events, programs, sources, windows
    home = places.home()

    def logs(memory, _asked):
        documents = places.documents()
        return programs.Logs(programs.ThreeDMark(documents, memory),
                             programs.LastLines(documents, home, places.everyone(), places.steam(), places.ubisoft()))
    return {"system": lambda memory, asked: events.Events(memory, asked.full, asked.weeks),
            "reports": lambda memory, _asked: sources.CrashReports(places.reports(), memory),
            "apps": lambda memory, _asked: sources.AppLogs(home, memory),
            "games": lambda memory, _asked: sources.EmulatorLogs(home, memory),
            "logs": logs,
            "windows": lambda _memory, _asked: windows.Windows(),
            "network": lambda _memory, _asked: sources.Network(),
            "counters": lambda _memory, _asked: sources.Counters()}


def _message() -> None:
    from .notify import FLAG as NOTIFY
    try:
        platform.start_program(command(NOTIFY))
    except OSError as error:
        applog.once(f"The message could not be shown: {error}.")


def main() -> int:
    from .sources import versions
    applog.setup(f"{APP_ID}-recorder", places.data() / "recorder.log", suite=SUITE, private=True)
    over = threading.Event()

    def ends() -> None:
        over.set()
        recorder.stop(time.time(), "Windows shuts down, or you signed out")

    def stuck() -> None:
        applog.result("The recorder stood still for five minutes and starts again.", 40)
        platform.start_program(command(FLAG))
        os._exit(1)
    host = Host(ends)
    if not host.alone():
        return 0
    ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))         # else Windows gives every scale as 100%
    recorder = Recorder(places.days(), places.state(), places.home(), places.settings(), _makers(), versions, _message)
    host.open()
    watchdog = Watchdog(stuck)
    watchdog.start()
    try:
        run(recorder, host.wait, over.is_set, watchdog)
    finally:
        host.close()
    return 0
