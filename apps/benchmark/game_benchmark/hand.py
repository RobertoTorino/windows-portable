# SPDX-License-Identifier: GPL-3.0-or-later
"""When a series needs your hand: a warning sound, and no window over the game, which would take it out of full screen. The
sound repeats until somebody presses a button, a key or the screen. What to do is in the app's window."""

from __future__ import annotations

import ctypes
import os
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import QObject, QTimer
from PyQt6.QtWidgets import QApplication

REPEAT = 10                             # s from one warning sound to the next
SOUND = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Media" / "Windows Exclamation.wav"


def todo(called: str, steps: tuple[str, ...], place: str = "the game") -> str:
    """What to do for the run that is *called* so, in numbered steps."""
    return "\n".join([f"{called} did not start by itself. In {place}:",
                      *(f"{number}. {step}" for number, step in enumerate(steps, 1))])


def ring() -> None:
    try:
        import winsound
        winsound.PlaySound(str(SOUND), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except (ImportError, RuntimeError):
        QApplication.beep()


class _Pad(ctypes.Structure):           # XINPUT_STATE
    _fields_ = [("packet", ctypes.c_uint32), ("buttons", ctypes.c_uint16), ("left", ctypes.c_ubyte), ("right", ctypes.c_ubyte),
                ("sticks", ctypes.c_int16 * 4)]


def pressed() -> bool:
    """Whether a key, a mouse button or a button of a controller was pressed since the last call."""
    try:
        state = ctypes.windll.user32.GetAsyncKeyState  # type: ignore[attr-defined]
        if any([state(key) & 0x8001 for key in range(1, 255)]):     # every key, so each one's mark is cleared
            return True
        pads, pad = ctypes.WinDLL("xinput1_4"), _Pad()  # type: ignore[attr-defined]
        return any(pads.XInputGetState(number, ctypes.byref(pad)) == 0 and pad.buttons for number in range(4))
    except (AttributeError, OSError):
        return False


class HandAlert(QObject):
    """The sound, every REPEAT seconds until somebody is there or stop()."""

    def __init__(self, parent: QObject | None = None, used: Callable[[], bool] = pressed, sound: Callable[[], None] = ring) -> None:
        super().__init__(parent)
        self.used, self.sound, self.ticks = used, sound, 0
        self.timer = QTimer(self)
        self.timer.setInterval(200)     # a button of a controller has no memory: it is seen only while it is down
        self.timer.timeout.connect(self.tick)

    def start(self) -> None:
        self.used()                     # the app's own keys of a moment ago do not count
        self.ticks = 0
        self.sound()
        self.timer.start()

    def tick(self) -> None:
        if self.used():
            self.stop()
            return
        self.ticks += 1
        if self.ticks % (REPEAT * 5) == 0:
            self.sound()

    def stop(self) -> None:
        self.timer.stop()
