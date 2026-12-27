# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's symbols (owner, 27-12-2026: no text in a window but what is needed; a symbol says it, and the words are
behind Info): core's glyphs.py, and two of this app's own."""

from __future__ import annotations

from bc250_core import glyphs
from bc250_core.theme import GREEN, GREY, ORANGE, RED, muted
from bc250_core.widgets import InfoButton, accent, current_theme
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QToolButton, QWidget


def minus(p: QPainter, _color: QColor) -> None:
    """Not here, and nothing needs it."""
    p.drawLine(QPointF(18, 32), QPointF(46, 32))


def pin(p: QPainter, color: QColor) -> None:
    """A map pin: a version an app is held on."""
    p.drawEllipse(QRectF(16, 6, 32, 32))
    p.drawLine(QPointF(32, 38), QPointF(32, 58))
    p.setBrush(color)
    p.drawEllipse(QRectF(28, 18, 8, 8))


# What a row's first symbol says: the glyph and its color
STATES = {"ok": (glyphs.check, GREEN), "update": (glyphs.up, ORANGE), "bad": (glyphs.warn, RED),
          "off": (minus, GREY), "wait": (glyphs.clock, GREY), "error": (glyphs.network, GREY)}


class Symbol(QWidget):
    """A glyph in a color; what it means is its tooltip."""

    def __init__(self, glyph: glyphs.Glyph, color: str = "", side: int = 18, tooltip: str = "") -> None:
        super().__init__()
        self.glyph, self.color = glyph, color or accent()
        self.setFixedSize(side, side)
        self.say(tooltip)

    def say(self, text: str) -> None:
        self.setToolTip(text)
        self.setAccessibleName(text)

    def show_state(self, state: str, text: str) -> None:
        self.glyph, self.color = STATES[state]
        self.say(text)
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        glyphs.draw(QPainter(self), self.glyph, self.color, QRectF(self.rect()))


class SymbolButton(QToolButton):
    """A round button of the info symbol's size, with a glyph."""

    def __init__(self, glyph: glyphs.Glyph, tooltip: str = "", side: int = InfoButton.SIZE) -> None:
        super().__init__()
        self.glyph = glyph
        self.setFixedSize(side, side)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        off = muted(current_theme())
        self.setStyleSheet(
            f"QToolButton {{ border:1px solid {accent()}; border-radius:{side // 2}px; background:transparent; }}"
            f"QToolButton:hover, QToolButton:focus {{ background:{accent()}; }}"
            f"QToolButton:disabled {{ border-color:{off}; }}")
        self.say(tooltip)

    def say(self, text: str) -> None:
        self.setToolTip(text)
        self.setAccessibleName(text)

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        super().paintEvent(event)
        lit = self.isEnabled() and (self.underMouse() or self.hasFocus())
        color = "white" if lit else accent() if self.isEnabled() else muted(current_theme())
        edge = self.width() * 0.24
        glyphs.draw(QPainter(self), self.glyph, color, QRectF(self.rect()).adjusted(edge, edge, -edge, -edge))


class Count(QWidget):
    """A symbol with how many there are, for the header."""

    def __init__(self, state: str) -> None:
        super().__init__()
        self.state = state
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 10, 0)
        row.setSpacing(6)
        self.symbol = Symbol(*STATES[state])
        self.number = QLabel("")
        self.number.setStyleSheet("font-size:16px; font-weight:700;")
        row.addWidget(self.symbol)
        row.addWidget(self.number)

    def show_names(self, names: list[str], none: str) -> None:
        """How many, their names in the tooltip; a green check and *none* when there are none."""
        self.symbol.show_state(self.state if names else "ok", ", ".join(names) or none)
        self.setToolTip(self.symbol.toolTip())
        self.number.setText(str(len(names)) if names else "")
