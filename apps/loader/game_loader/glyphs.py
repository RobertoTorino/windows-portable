# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's symbols (owner, 27-12-2026: no text in the window but what is needed; a symbol says it, and the words are
behind Info). Drawn on a 64 x 64 grid without image files, in the look of bc250-windows' full/glyphs.py, where play,
refresh, check, save, folder, delete and leave come from. clock and warn are this app's own."""

from __future__ import annotations

import math
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF

GRID = 64
BOLD = 7
Glyph = Callable[[QPainter, QColor], None]


def draw(painter: QPainter, glyph: Glyph, color: str, box: QRectF, turned: float = 0) -> None:
    """*glyph* in *color*, filling *box*, *turned* so many degrees around its middle."""
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(box.center())
    painter.rotate(turned)
    painter.scale(box.width() / GRID, box.height() / GRID)
    painter.translate(-GRID / 2, -GRID / 2)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    _pen(painter, QColor(color), BOLD)
    glyph(painter, QColor(color))
    painter.restore()


def _pen(p: QPainter, color: QColor, width: float) -> None:
    p.setPen(QPen(color, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))


def _line(p: QPainter, *points: tuple[float, float]) -> None:
    p.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))


def play(p: QPainter, color: QColor) -> None:
    p.setBrush(color)
    p.drawPolygon(QPolygonF([QPointF(19, 14), QPointF(19, 50), QPointF(50, 32)]))


def refresh(p: QPainter, color: QColor) -> None:
    """Two arrows that chase each other around a circle: it is at work (it turns then), or a newer version."""
    for start in (25, 205):
        _pen(p, color, BOLD)
        p.drawArc(QRectF(13, 13, 38, 38), start * 16, 115 * 16)
        end = math.radians(start + 115)
        x, y = 32 + 19 * math.cos(end), 32 - 19 * math.sin(end)
        ahead, out = (-math.sin(end), -math.cos(end)), (math.cos(end), -math.sin(end))
        _pen(p, color, 3)
        p.setBrush(color)
        p.drawPolygon(QPolygonF([QPointF(x + 13 * ahead[0], y + 13 * ahead[1]),
                                 QPointF(x + 10 * out[0], y + 10 * out[1]),
                                 QPointF(x - 10 * out[0], y - 10 * out[1])]))
        p.setBrush(Qt.BrushStyle.NoBrush)


def check(p: QPainter, _color: QColor) -> None:
    _line(p, (14, 33), (27, 46), (50, 18))


def save(p: QPainter, _color: QColor) -> None:
    """An arrow into a tray: it is downloaded, or still has to be installed."""
    _line(p, (32, 11), (32, 37))
    _line(p, (20, 27), (32, 39), (44, 27))
    _line(p, (12, 42), (12, 53), (52, 53), (52, 42))


def folder(p: QPainter, _color: QColor) -> None:
    _line(p, (11, 50), (11, 15), (27, 15), (33, 23), (53, 23), (53, 50), (11, 50))


def delete(p: QPainter, _color: QColor) -> None:
    """A waste bin."""
    _line(p, (11, 18), (53, 18))
    _line(p, (25, 10), (39, 10))
    _line(p, (17, 19), (20, 53), (44, 53), (47, 19))


def leave(p: QPainter, _color: QColor) -> None:
    """A power sign: the game or the app ends."""
    p.drawArc(QRectF(12, 14, 40, 40), 125 * 16, 290 * 16)
    _line(p, (32, 9), (32, 30))


def clock(p: QPainter, _color: QColor) -> None:
    """When a game was played last."""
    p.drawEllipse(QRectF(11, 11, 42, 42))
    _line(p, (32, 21), (32, 33), (41, 38))


def warn(p: QPainter, color: QColor) -> None:
    """An exclamation mark: something is missing first."""
    _pen(p, color, 10)
    _line(p, (32, 11), (32, 36))
    _pen(p, color, 12)
    p.drawPoint(QPointF(32, 53))
