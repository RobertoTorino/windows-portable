# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's symbols (owner, 27-12-2026: no text in a window but what is needed): core's glyphs.py, two of this app's
own, and the button of a list, a symbol with the number of issues in it."""

from __future__ import annotations

from bc250_core import glyphs
from bc250_core.nexus import EDGE
from bc250_core.theme import muted
from bc250_core.widgets import accent, current_theme
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QToolButton


def plus(p: QPainter, _color: QColor) -> None:
    """A new one."""
    p.drawLine(QPointF(32, 12), QPointF(32, 52))
    p.drawLine(QPointF(12, 32), QPointF(52, 32))


def copy(p: QPainter, _color: QColor) -> None:
    """Two sheets: something to take over elsewhere."""
    p.drawRoundedRect(QRectF(10, 22, 32, 34), 5, 5)
    p.drawPolyline([QPointF(22, 14), QPointF(22, 9), QPointF(54, 9), QPointF(54, 43), QPointF(49, 43)])


class ListButton(QToolButton):
    """A list of issues: its symbol and how many issues it has. The list that shows has the accent color."""

    SIDE = 20

    def __init__(self, glyph: glyphs.Glyph, tooltip: str) -> None:
        super().__init__()
        self.glyph = glyph
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumWidth(92)
        self.setStyleSheet(
            f"QToolButton {{ border:1px solid {EDGE}; border-radius:8px; background:transparent; "
            f"padding:7px 14px 7px {self.SIDE + 22}px; font-size:16px; font-weight:700; }}"
            f"QToolButton:checked {{ border-color:{accent()}; color:{accent()}; }}"
            f"QToolButton:hover, QToolButton:focus {{ border-color:{current_theme().text}; }}")
        self.setToolTip(tooltip)
        self.setAccessibleName(tooltip)

    def show_count(self, count: int) -> None:
        self.setText(str(count))

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        super().paintEvent(event)
        color = accent() if self.isChecked() else muted(current_theme())
        glyphs.draw(QPainter(self), self.glyph, color,
                    QRectF(14, (self.height() - self.SIDE) / 2, self.SIDE, self.SIDE))


__all__ = ["ListButton", "copy", "plus"]
