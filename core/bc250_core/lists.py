# SPDX-License-Identifier: GPL-3.0-or-later
"""A list in a pane of the portable window: rows in a column that scrolls, the one with the focus kept in view, so the
d-pad goes down a list of any length and a finger can drag it. The apps from before 28-12-2026 have one of their own in
their panes.py; a new app takes this one."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from PyQt6.QtCore import QEvent, QObject, Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QScroller, QVBoxLayout, QWidget

from . import glyphs
from .portable import AMBER, DIM, ROW_HEIGHT, EmptyPage, InfoPill, Pane, PaneStatus, Row, Symbol, Words, px, text_label

ROW = ROW_HEIGHT
MARK = 20                               # the symbol before a row's text


class MarkedRow(Row):
    """A row with a symbol before its text. A text wider than the row is cut with an ellipsis."""

    def __init__(self, text: str, glyph: glyphs.Glyph | None = None, color: str = DIM, parent: QWidget | None = None):
        super().__init__(text, parent)
        self.whole = text
        self.setAccessibleName(text)
        self.mark: Symbol | None = None
        if glyph is not None:
            self.mark = Symbol(MARK, glyph, color)
            self.mark.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            self.layout().insertWidget(0, self.mark)
        self.label.setMinimumWidth(1)

    def text(self) -> str:
        return self.whole

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt override)
        super().resizeEvent(event)
        room = self.width() - px(28) - (px(MARK + 10) if self.mark is not None else 0)
        self.label.setText(self.label.fontMetrics().elidedText(self.whole, Qt.TextElideMode.ElideRight, room))


class ListArea(QScrollArea):
    """Rows in a column that scrolls: current(key) when one gets the focus, chosen(key) on A or a tap."""

    current = pyqtSignal(str)
    chosen = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setStyleSheet("QScrollArea { background: transparent; } QScrollArea > QWidget > QWidget "
                           "{ background: transparent; }")
        self.setMinimumHeight(px(ROW * 2 + 8))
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

    def set_items(self, items: Sequence[tuple[str, str]], marks: Mapping[str, tuple[glyphs.Glyph, str]] | None = None) -> None:
        """The list's (key, text) rows, in order; the focus, when a row had it, stays on the row with its key. *marks*:
        the symbol and its color before the text of the row with that key."""
        old = self.pills
        had = next((key for key, pill in old.items() if pill.hasFocus()), None)
        self.pills, self._keys = {}, {}
        for n, (key, text) in enumerate(items):
            pill = MarkedRow(text, *(marks or {}).get(key, (None, DIM)))
            pill.activated.connect(lambda key=key: self.chosen.emit(key))
            pill.installEventFilter(self)
            self.column.insertWidget(n, pill)
            if self.isVisible():
                pill.show()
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
            self.current.emit(self._keys[obj])
        return super().eventFilter(obj, event)

    def first(self) -> Row | None:
        return next(iter(self.pills.values()), None)

    def focused(self) -> str:
        return next((key for key, pill in self.pills.items() if pill.hasFocus()), "")


class ListPane(Pane):
    """A heading with the information icon, a ListArea and the status line."""

    def __init__(self, title: str, info: str, parent: QWidget | None = None):
        super().__init__(parent)
        heading = QHBoxLayout()
        heading.addWidget(text_label(title, 24, QFont.Weight.ExtraBold))
        heading.addStretch()
        self.info = InfoPill(title, info)
        heading.addWidget(self.info, 0, Qt.AlignmentFlag.AlignTop)
        self.column.addLayout(heading)
        self.summary = Words(self.info)
        self.column.addWidget(self.summary.short)
        self.column.addSpacing(px(8))
        self.list = ListArea()
        self.column.addWidget(self.list, 1)
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)


class Choices(QWidget):
    """Rows in a popup: (key, text, symbol), and chosen(key) on A."""

    chosen = pyqtSignal(str)

    def __init__(self, rows: Sequence[tuple[str, str, glyphs.Glyph]]) -> None:
        super().__init__()
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(px(6))
        self.rows: dict[str, MarkedRow] = {}
        for key, text, glyph in rows:
            row = MarkedRow(text, glyph, AMBER)
            row.activated.connect(lambda key=key: self.chosen.emit(key))
            column.addWidget(row)
            self.rows[key] = row
