# SPDX-License-Identifier: GPL-3.0-or-later
"""The panes beside the cards: an InfoPane (a heading with the information icon, the rows of what was found and the
status line) for the Camera and Firmware cards, a ListPane (a heading, a line, a list that scrolls and the status
line) for the Bandwidth card and the file browser, as the suite's managers have them, and a PicturePane for the
Picture card. FullPicture is the picture full screen, in the place of the header, the cards and the panes.

A list is a ListArea: pills in a column that scrolls, the one with the focus kept in view, so the d-pad goes down a
list of any length and a finger can drag it. Every action is a controller button in the window's legend, A too,
never a pill (owner, 29-10-2026: one way everywhere); the information texts name a button "the A button"."""

from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtCore import QEvent, QObject, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QScrollArea, QScroller, QVBoxLayout, QWidget

from bc250_core import glyphs
from bc250_core.portable import (AMBER, BODY, DIM, EDGE, RADIUS, RAISED, ROW_HEIGHT, SURFACE, TEXT, EmptyPage, InfoPill, Pane,
                                 PaneStatus, Row, Words, font, px, text_label)

from .controls import IDS, NAMES, Control


class ListArea(QScrollArea):
    """Pills in a column that scrolls; picked(key) when A or a tap acts on one."""

    picked = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setStyleSheet("QScrollArea { background: transparent; } QScrollArea > QWidget > QWidget "
                           "{ background: transparent; }")
        self.setMinimumHeight(px(ROW_HEIGHT * 2 + 8))
        self.inner = QWidget()
        self.column = QVBoxLayout(self.inner)
        self.column.setContentsMargins(0, 0, px(4), 0)
        self.column.setSpacing(px(6))
        self.blank = EmptyPage(side=110)                # what an empty list shows, once set_blank() gave it a symbol
        self.blank.hide()
        self.has_blank = False
        self.column.addStretch()
        self.column.addWidget(self.blank)
        self.column.addStretch()
        self.setWidget(self.inner)
        QScroller.grabGesture(self.viewport(), QScroller.ScrollerGestureType.LeftMouseButtonGesture)  # a finger drags
        self.pills: dict[str, Row] = {}
        self._keys: dict[QObject, str] = {}

    def set_items(self, items: Sequence[tuple[str, str]]) -> None:
        """The list's (key, text) rows, in order; the pills of before go. The focus, when a pill had it, stays on the
        row with its key (else the first row): a pill taken away with the focus would hand it to the next card."""
        old = self.pills
        had = next((key for key, pill in old.items() if pill.hasFocus()), None)
        self.pills, self._keys = {}, {}
        for n, (key, text) in enumerate(items):
            pill = Row(text)
            pill.activated.connect(lambda key=key: self.picked.emit(key))
            pill.installEventFilter(self)
            self.column.insertWidget(n, pill)
            if self.isVisible():
                pill.show()                             # shown now, so it can take the focus at once
            self.pills[key] = pill
            self._keys[pill] = key
        if had is not None:
            keep = self.pills.get(had) or self.first()
            if keep is not None:
                keep.setFocus()
        for pill in old.values():
            pill.removeEventFilter(self)
            pill.hide()
            pill.deleteLater()
        self.blank.setVisible(self.has_blank and not self.pills)

    def set_blank(self, glyph: glyphs.Glyph) -> None:
        """The large symbol of the list while it is empty. The words are behind the pane's Info."""
        self.has_blank = True
        self.blank.symbol.set(glyph, DIM)
        self.blank.setVisible(not self.pills)

    def eventFilter(self, obj, event) -> bool:
        if event.type() == QEvent.Type.FocusIn and obj in self._keys:
            self.ensureWidgetVisible(obj, 0, px(8))
        return super().eventFilter(obj, event)

    def first(self) -> Row | None:
        return next(iter(self.pills.values()), None)


def _heading(pane: Pane, title: str, info_title: str, info: str) -> InfoPill:
    heading = QHBoxLayout()
    heading.addWidget(text_label(title, 24, QFont.Weight.ExtraBold))
    heading.addStretch()
    pill = InfoPill(info_title, info)
    heading.addWidget(pill, 0, Qt.AlignmentFlag.AlignTop)
    pane.column.addLayout(heading)
    return pill


class InfoPane(Pane):
    """A heading with the information icon, the rows of what was found (labels and values) and the
    status line. *action* is the legend's text for A."""

    def __init__(self, title: str, about: str, info: str, action: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.info = _heading(self, title, title, info)
        self.summary = Words(self.info, about)
        self.column.addSpacing(px(12))
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(px(16))
        self.grid.setVerticalSpacing(px(4))
        self.column.addLayout(self.grid)
        self.column.addStretch()
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)
        self.action = action

    def show_rows(self, rows: Sequence[tuple[str, str]]) -> None:
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()                           # gone now, not when Qt deletes it later
                widget.deleteLater()
        for r, (label, value) in enumerate(rows):
            self.grid.addWidget(text_label(label, BODY + 1, color=DIM), r, 0, Qt.AlignmentFlag.AlignTop)
            shown = text_label(value, BODY + 1, QFont.Weight.DemiBold, wrap=True)    # a long value wraps
            shown.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
            self.grid.addWidget(shown, r, 1)
        self.grid.setColumnStretch(1, 1)


class ListPane(Pane):
    """A heading with the information icon, a ListArea and the status line."""

    def __init__(self, title: str, info: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.info = _heading(self, title, title, info)
        self.summary = Words(self.info)
        self.column.addWidget(self.summary.short)
        self.column.addSpacing(px(8))
        self.list = ListArea()
        self.column.addWidget(self.list, 1)
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)


SIGNS = {"brightness": glyphs.brightness, "contrast": glyphs.contrast, "gain": glyphs.gain, "white_balance": glyphs.temperature,
         "flicker": glyphs.wave}
NONE = "—"


class Setting(QWidget):
    """One picture setting: its symbol and its value, between a − and a +. A tap on those changes it, a tap between them
    chooses it. One the camera does not have is dim and does nothing."""

    tapped = pyqtSignal(str, int)                       # the setting's key, and -1, 1 or 0

    def __init__(self, key: str) -> None:
        super().__init__()
        self.key, self.control, self.chosen = key, None, False
        self.setFixedHeight(px(60))                      # high enough for a finger
        self.setMinimumWidth(px(180))
        self.show_control(None)

    def show_control(self, control: Control | None) -> None:
        self.control = control
        self.setAccessibleName(f"{NAMES[self.key]}: {control.shown if control else 'not there'}")
        self.update()

    def choose(self, chosen: bool) -> None:
        self.chosen = chosen
        self.update()

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt override)
        if self.control is not None:
            side = event.position().x() / max(1, self.width())
            self.tapped.emit(self.key, -1 if side < 0.27 else 1 if side > 0.73 else 0)
        event.accept()

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        edge = px(2)
        painter.setPen(QPen(QColor(AMBER if self.chosen else EDGE), edge))
        painter.setBrush(QColor(RAISED if self.chosen else SURFACE))
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(edge, edge, -edge, -edge), px(RADIUS), px(RADIUS))
        ink, side, middle = DIM if self.control is None else TEXT, px(24), self.height() / 2
        painter.setPen(QColor(DIM if self.control is None else AMBER if self.chosen else TEXT))
        painter.setFont(font(BODY + 7, QFont.Weight.ExtraBold))
        for x, sign in ((0, "−"), (self.width() - px(40), "+")):
            painter.drawText(QRectF(x, 0, px(40), self.height()), Qt.AlignmentFlag.AlignCenter, sign)
        value = self.control.shown if self.control else NONE
        painter.setFont(font(BODY + 2, QFont.Weight.DemiBold))
        wide = painter.fontMetrics().horizontalAdvance(value)
        left = (self.width() - side - px(8) - wide) / 2
        glyphs.draw(painter, SIGNS[self.key], ink, QRectF(left, middle - side / 2, side, side))
        painter.setPen(QColor(ink))
        painter.drawText(QRectF(left + side + px(8), 0, wide + px(4), self.height()), Qt.AlignmentFlag.AlignVCenter, value)


class SettingsRow(QWidget):
    """The picture settings beside each other, under the picture. The d-pad's left and right choose one, up and down
    change it (main_window.move_focus)."""

    changed = pyqtSignal(str, int)                      # a setting's key, and -1 or 1
    chosen = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(px(32), 0, px(32), 0)
        row.setSpacing(px(10))
        self.settings = {key: Setting(key) for key in IDS}
        for setting in self.settings.values():
            setting.tapped.connect(self._tapped)
            row.addWidget(setting, 1)
        self.key = ""

    def show_controls(self, found: dict[str, Control]) -> None:
        for key, setting in self.settings.items():
            setting.show_control(found.get(key))
        if self.key not in found:
            self.choose(next(iter(found), ""))

    def choose(self, key: str) -> None:
        self.key = key
        for other, setting in self.settings.items():
            setting.choose(other == key)
        self.chosen.emit()

    def step(self, delta: int) -> None:
        """The setting beside the chosen one, of those the camera has."""
        there = [key for key, setting in self.settings.items() if setting.control is not None]
        if self.key in there:
            self.choose(there[max(0, min(len(there) - 1, there.index(self.key) + delta))])

    def _tapped(self, key: str, direction: int) -> None:
        self.choose(key)
        if direction:
            self.changed.emit(key, direction)


class FullPicture(QWidget):
    """The picture full screen, in the whole window above the legend: the camera's picture (preview.PictureView) and
    the recording's time (amber, while it records), the mode and the look, the status line and the
    information icon. It holds the focus while it shows, so A, X and the d-pad are the window's own (bind())."""

    def __init__(self, title: str, info: str, view: QWidget, parent: QWidget | None = None):
        super().__init__(parent)
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(px(8))
        self.view = view
        column.addWidget(view, 1)
        self.settings = SettingsRow()                   # only while the picture settings are open
        self.settings.hide()
        column.addWidget(self.settings)
        line = QHBoxLayout()
        line.setContentsMargins(px(32), 0, px(32), 0)
        line.setSpacing(px(16))
        self.recording = text_label("", BODY + 1, QFont.Weight.ExtraBold, AMBER)
        self.recording.hide()
        line.addWidget(self.recording)
        self.summary = text_label("", BODY + 1, color=DIM)
        line.addWidget(self.summary)
        line.addStretch()
        self.info = InfoPill(title, info)
        self.status = PaneStatus(self.info)
        line.addWidget(self.status)
        line.addWidget(self.info)
        column.addLayout(line)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)


class PicturePane(Pane):
    """A heading with the information icon, the mode under it, the camera's picture (preview.PictureView) and the
    status line."""

    def __init__(self, title: str, info: str, view: QWidget, parent: QWidget | None = None):
        super().__init__(parent)
        self.info = _heading(self, title, title, info)
        self.summary = Words(self.info)
        self.column.addWidget(self.summary.short)
        self.column.addSpacing(px(8))
        self.view = view
        self.column.addWidget(view, 1)
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)
