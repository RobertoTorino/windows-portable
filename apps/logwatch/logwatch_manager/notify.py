# SPDX-License-Identifier: GPL-3.0-or-later
"""--notify: the message about a CRITICAL line, started by the recorder. It waits until no game or other program is full
screen, shows one message for a few seconds, and ends. Over the desktop, the portal and the suite's own apps it shows at
once. It takes no focus and no press."""

from __future__ import annotations

import ctypes
import os
import re
import sys
import time
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QFrame, QHBoxLayout, QVBoxLayout, QWidget

from bc250_core import applog, glyphs, instance, sharing
from bc250_core.app import create_app
from bc250_core.platform import local_data
from bc250_core.portable import BODY, DOT, EDGE, PORTABLE, RADIUS, SURFACE, TEXT, Symbol, own_screen, px, scale, text_label
from bc250_core.settings import open_settings

from . import APP_ID, INFO, SUITE, options, places, store
from .recorder import NEWS
from .records import CRITICAL, Record

FLAG = "--notify"
TOLD = "told"                           # in the settings: the time of the last line there was a message about
LOOK, SHOWN = 5000, 10000               # ms between two looks at the screen, and how long the message has
BUSY = (2, 3, 4)                        # QUNS_BUSY, _RUNNING_D3D_FULL_SCREEN and _PRESENTATION_MODE
VIDEO = ("windows-portable-rplay", "windows-portable-hdcam")    # apps that show a game over the whole screen


def is_ours(program: str, home: str) -> bool:
    """Whether *program* is the portal or an app of the suite: <home>\\<suite>\\<app>\\app\\<name>.exe. An emulator and a
    game are somewhere else."""
    found = re.fullmatch(re.escape(rf"{home}\{SUITE}") + r"\\([^\\]+)\\app\\[^\\]+\.exe", program, re.IGNORECASE)
    return bool(found) and found[1].lower() not in VIDEO


def in_front() -> str:
    """The program of the window in front; "" when Windows does not say."""
    user, kernel = ctypes.WinDLL("user32"), ctypes.WinDLL("kernel32")
    user.GetForegroundWindow.restype = kernel.OpenProcess.restype = ctypes.c_void_p
    user.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
    kernel.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
    kernel.QueryFullProcessImageNameW.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_wchar_p,
                                                  ctypes.POINTER(ctypes.c_uint32)]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    pid, size, found = ctypes.c_uint32(), ctypes.c_uint32(1024), ctypes.create_unicode_buffer(1024)
    user.GetWindowThreadProcessId(user.GetForegroundWindow(), ctypes.byref(pid))
    process = kernel.OpenProcess(0x1000, False, pid.value)              # PROCESS_QUERY_LIMITED_INFORMATION
    if not process:
        return ""
    try:
        return found.value if kernel.QueryFullProcessImageNameW(process, 0, found, ctypes.byref(size)) else ""
    finally:
        kernel.CloseHandle(process)


def busy() -> bool:
    """Something is full screen that a message would disturb."""
    if sys.platform != "win32":
        return False
    state = ctypes.c_int()
    full = ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state)) == 0 and state.value in BUSY
    return full and not is_ours(in_front(), os.path.normpath(str(local_data())))


def news(told: float, findings: Callable[[], list[Record]]) -> list[Record]:
    """The CRITICAL lines from after *told*, the newest first."""
    return [record for record in findings() if record.level == CRITICAL and record.time > told]


class Message(QWidget):
    """A name and what was found, on one line each, at the bottom of the screen."""

    def __init__(self, title: str, line: str) -> None:
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool
                         | Qt.WindowType.WindowDoesNotAcceptFocus | Qt.WindowType.WindowTransparentForInput)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        area = (own_screen() or QApplication.primaryScreen()).geometry()
        scale((area.width(), area.height()))
        panel = QFrame()
        panel.setObjectName("message")
        panel.setStyleSheet(f"#message {{ background: {SURFACE}; border: {px(2)}px solid {EDGE}; border-radius: {px(RADIUS)}px; }}")
        outer, row, words = QVBoxLayout(self), QHBoxLayout(panel), QVBoxLayout()
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(panel)
        row.setContentsMargins(px(20), px(12), px(24), px(12))
        row.setSpacing(px(16))
        row.addWidget(Symbol(36, glyphs.warn, DOT))
        row.addLayout(words)
        self.labels = [text_label(title, BODY + 3, QFont.Weight.ExtraBold), text_label(line, BODY + 1, color=TEXT)]
        for label, text in zip(self.labels, (title, line), strict=True):
            label.setTextFormat(Qt.TextFormat.PlainText)                # a line of a log is no markup
            label.setText(label.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight, area.width() * 2 // 3))
            words.addWidget(label)
        self.adjustSize()
        self.move(area.x() + (area.width() - self.width()) // 2, area.y() + area.height() - self.height() - px(70))


def main() -> int:
    app = create_app(INFO, theme=PORTABLE)
    if instance.already_running(INFO.app_id + "-notify"):       # one is waiting already, and tells about this line too
        return 0
    from bc250_core.theme import load_fonts
    load_fonts()
    app.setQuitOnLastWindowClosed(False)
    applog.setup(f"{APP_ID}-recorder", places.data() / "notify.log", suite=SUITE, private=True)
    settings = open_settings(INFO)
    since = max(settings.value(TOLD, 0.0, type=float), time.time() - NEWS)
    shown: list[Message] = []

    def look() -> None:
        if busy():
            QTimer.singleShot(LOOK, look)
            return
        found = news(since, lambda: store.findings(places.days()))
        if not found or not options.read(Path(settings.fileName())).notify:
            app.quit()
            return
        settings.setValue(TOLD, found[0].time)
        settings.sync()
        more = f" (+{len(found) - 1})" if len(found) > 1 else ""
        shown.append(Message(sharing.mask(found[0].name), sharing.mask(found[0].finding) + more))
        shown[0].show()
        QTimer.singleShot(SHOWN, app.quit)
    QTimer.singleShot(0, look)
    return app.exec()
