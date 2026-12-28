# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's symbols (owner, 27-12-2026: no text in a window but what is needed; a symbol says it, and the words are
behind Info): core's glyphs.py, and two of this app's own."""

from __future__ import annotations

from bc250_core import glyphs
from bc250_core.theme import GREEN, GREY, ORANGE, RED
from nexus_shared import symbols
from nexus_shared.symbols import SymbolButton
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QWidget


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


class Symbol(symbols.Symbol):
    """A glyph in a color that can show a row's state."""

    def show_state(self, state: str, text: str) -> None:
        self.glyph, self.color = STATES[state]
        self.say(text)
        self.update()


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


__all__ = ["STATES", "Count", "Symbol", "SymbolButton", "minus", "pin"]
