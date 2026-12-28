# SPDX-License-Identifier: GPL-3.0-or-later
"""A symbol and a round button with a symbol, for the windows of the Nexus apps (owner, 27-12-2026: no text in a window
but what is needed; a symbol says it, and the words are behind Info). The drawings are core's glyphs.py."""

from __future__ import annotations

from bc250_core import glyphs
from bc250_core.theme import muted
from bc250_core.widgets import InfoButton, accent, current_theme
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QToolButton, QWidget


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


__all__ = ["Symbol", "SymbolButton"]
