# SPDX-License-Identifier: GPL-3.0-or-later
"""The panes beside the cards: Findings, Search, Recorder, Ignored and Settings. A window shows names, numbers and
symbols; the words are behind Info. A line of a log is what this app is for, so that is there as it is."""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QLineEdit, QStackedWidget

from bc250_core import glyphs
from bc250_core.lists import ListPane, MarkedRow
from bc250_core.portable import (AMBER, BODY, DIM, DOT, PILL, RAISED, ROW_HEIGHT, TEXT, InfoPill, Pane, PaneStatus, Tabs, font,
                                 px, text_label)

from .records import CRITICAL, ERROR, INFO, SOURCES, WARNING

MARKS = {CRITICAL: (glyphs.close, DOT), ERROR: (glyphs.warn, DOT), WARNING: (glyphs.warn, AMBER), INFO: (glyphs.log, DIM)}

FINDINGS_INFO = (
    "What went wrong, out of everything that was recorded. That is a program that crashed, a blue screen, a GPU timeout "
    "or a stop without a normal shutdown. It is also a program that did not answer or that ended with an error, and a test of "
    "3DMark that failed. An error of the drive or of the suite's own apps is here, and an update that was not installed. A network that was gone, a service that stopped and memory that is almost full are here too. The same finding is here once, with its newest time and how many times it came.\n\n"
    "• The red cross is CRITICAL: Windows or an app stopped by itself.\n"
    "• The red triangle is ERROR.\n"
    "• The amber triangle is WARNING.\n\n"
    "A shows every line from one minute before it to one minute after it. That often says why.")
SEARCH_INFO = (
    "Every line that was recorded. A on the first row opens the field. Type a word, a part of a word or several, or a "
    "phrase between double quotes, and press Enter. An empty field gives every line.\n\n"
    "LB and RB choose the log. X chooses the period, the level and whether the same lines are shown once. A line that came "
    "more than once has the number of times behind it.\n\n"
    "A on a line shows all of it, and what you can do with it: see the lines around it, or leave it out from now on.\n\n"
    "Your name, the name of this handheld, addresses, serial numbers, passwords and keys are masked on the screen.")
RECORDER_INFO = (
    "The recorder runs in the background and writes every new line to the disk. A turns it on or off. When it is on, "
    "Windows starts it at sign-in, and it goes on when you close Logwatch. It has your own rights only and needs no "
    "administrator.\n\n"
    "It reads:\n"
    "• Windows: the event logs a normal user may read, the errors of PowerShell and the crash reports of the kernel. It also has "
    "which program came to the front, opened a message or ended, and each change of the screen, the sound and the devices.\n"
    "• Apps: the logs of the suite's own apps.\n"
    "• Games: what the emulators of Game Loader say went wrong, and the log of 3DMark. Of a few games, the stores and an "
    "installer the last lines, when they fail.\n"
    "• Network: which program connected to which address.\n"
    "• Counters: the load, the temperatures, the power, the memory and the battery, every 5 seconds.\n\n"
    "The first time it also reads the last 7 days of Windows' own logs, which takes a few minutes. While Benchmark runs a "
    "series, it only looks at Windows and at what fails.\n\n"
    "The title of a window is not recorded, only the words of a message that a program opens.")
IGNORED_INFO = (
    "Lines you chose to leave out, such as a known issue or a false alarm. The number is how many times the line came and was "
    "left out. A records it again.")
SETTINGS_INFO = (
    "• Logging: Full records every line, the counters and the network. From WARNING up records only what may be wrong.\n"
    "• The next rows switch each log on or off.\n"
    "• Retention: how long the lines stay. The oldest days also go when everything together takes more than 1 GB.\n"
    "• Message: a message on the screen when something CRITICAL was recorded. It waits until your game is over.\n"
    "• Purge: deletes every line, finding and counter. The apps' own logs stay.\n\n"
    "A changes a row. The recorder follows at once.")


def stamp(time: float) -> str:
    return datetime.fromtimestamp(time).strftime("%d-%m-%Y %H:%M:%S")


def short(time: float) -> str:
    return datetime.fromtimestamp(time).strftime("%d-%m %H:%M")


def spaced(number: int) -> str:
    return f"{number:,}".replace(",", " ")


class SearchPane(ListPane):
    """The logs as tabs, the row that opens the field, and the lines."""

    asked = pyqtSignal(str)                             # what was typed, on Enter
    typing = pyqtSignal()

    def __init__(self) -> None:
        super().__init__("Search", SEARCH_INFO)
        self.tabs = Tabs([("", "All"), *((key, word) for key, word in SOURCES.items() if key != "counters")])
        self.words = ""
        self.stack = QStackedWidget()
        self.stack.setFixedHeight(px(ROW_HEIGHT))
        self.row = MarkedRow("", glyphs.search, AMBER)
        self.field = QLineEdit()
        self.field.setFont(font(PILL - 1, QFont.Weight.DemiBold))
        self.field.setMaxLength(200)
        self.field.setAccessibleName("Search")
        self.field.setStyleSheet(f"QLineEdit {{ color: {TEXT}; background: {RAISED}; border: {px(2)}px solid {AMBER}; "
                                 f"border-radius: {px(10)}px; padding: 0 {px(12)}px; }}")
        self.stack.addWidget(self.row)
        self.stack.addWidget(self.field)
        self.column.insertWidget(1, self.tabs)
        self.column.insertWidget(2, self.stack)
        self.list.set_blank(glyphs.search)
        self.row.activated.connect(self.type)
        self.field.returnPressed.connect(self.enter)

    @property
    def editing(self) -> bool:
        return self.stack.currentWidget() is self.field

    def type(self) -> None:
        self.field.setText(self.words)
        self.field.selectAll()
        self.stack.setCurrentWidget(self.field)
        self.field.setFocus()
        self.typing.emit()

    def enter(self) -> None:
        self.words = self.field.text().strip()
        self.leave()
        self.asked.emit(self.words)

    def leave(self) -> None:
        """Back to the row, with what was searched."""
        self.stack.setCurrentWidget(self.row)
        self.show_words(self.words)
        self.row.setFocus()

    def show_words(self, words: str) -> None:
        self.row.whole = words
        self.row.setAccessibleName(f"Search: {words}" if words else "Search")
        self.row.label.setText(words)


class RecorderPane(Pane):
    """The recorder: how it is, and what it has."""

    ROWS = ("Recorder", "Lines", "CRITICAL", "ERROR", "WARNING", "First day", "On disk", "Retention")

    def __init__(self) -> None:
        super().__init__()
        heading = QHBoxLayout()
        heading.addWidget(text_label("Recorder", 24, QFont.Weight.ExtraBold))
        heading.addStretch()
        self.info = InfoPill("Recorder", RECORDER_INFO)
        heading.addWidget(self.info, 0, Qt.AlignmentFlag.AlignTop)
        self.column.addLayout(heading)
        self.column.addSpacing(px(12))
        grid = QGridLayout()
        grid.setHorizontalSpacing(px(16))
        grid.setVerticalSpacing(px(8))
        self.values: dict[str, QLabel] = {}
        for row, name in enumerate(self.ROWS):
            grid.addWidget(text_label(name, BODY + 2, color=DIM), row, 0)
            self.values[name] = text_label("—", BODY + 2, QFont.Weight.DemiBold)
            grid.addWidget(self.values[name], row, 1, Qt.AlignmentFlag.AlignRight)
        grid.setColumnStretch(1, 1)
        self.column.addLayout(grid)
        self.column.addStretch()
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)

    def fill(self, values: dict[str, tuple[str, str]]) -> None:
        for name, (text, color) in values.items():
            self.values[name].setText(text)
            self.values[name].setStyleSheet(f"color: {color}; background: transparent;")


def list_pane(title: str, info: str, blank: glyphs.Glyph) -> ListPane:
    pane = ListPane(title, info)
    pane.list.set_blank(blank)
    return pane
