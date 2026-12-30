# SPDX-License-Identifier: GPL-3.0-or-later
"""The windows' symbols (owner, 27-12-2026: no text in a window but what is needed; a symbol says it, and the words are
behind Info). Drawn on a 64 x 64 grid without image files, in the look of bc250-windows' full/glyphs.py, where play,
refresh, check, save, folder, delete, leave, view, edit, record, log, camera and close come from. The others are this
suite's own: when no symbol fits, draw one here."""

from __future__ import annotations

import math
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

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


def pause(p: QPainter, _color: QColor) -> None:
    _pen(p, _color, 10)
    _line(p, (23, 17), (23, 47))
    _line(p, (41, 17), (41, 47))


def sound(p: QPainter, color: QColor) -> None:
    """A speaker with two waves."""
    p.setBrush(color)
    p.drawPolygon(QPolygonF([QPointF(12, 26), QPointF(20, 26), QPointF(30, 17), QPointF(30, 47), QPointF(20, 38),
                             QPointF(12, 38)]))
    p.setBrush(Qt.BrushStyle.NoBrush)
    _pen(p, color, 5)
    p.drawArc(QRectF(29, 23, 18, 18), -55 * 16, 110 * 16)
    p.drawArc(QRectF(25, 13, 32, 38), -55 * 16, 110 * 16)


def battery(p: QPainter, color: QColor) -> None:
    _pen(p, color, 6)
    p.drawRoundedRect(QRectF(9, 20, 41, 24), 5, 5)
    _line(p, (57, 28), (57, 36))
    p.fillRect(QRectF(16, 27, 18, 10), color)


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


# What happens, or how it is

def record(p: QPainter, color: QColor) -> None:
    """A ring with a filled dot: it records."""
    p.drawEllipse(QRectF(12, 12, 40, 40))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawEllipse(QRectF(22, 22, 20, 20))


def close(p: QPainter, _color: QColor) -> None:
    """A cross: it is not there, or switched off."""
    _line(p, (17, 17), (47, 47))
    _line(p, (47, 17), (17, 47))


def up(p: QPainter, _color: QColor) -> None:
    """An arrow out of a tray: a file goes out."""
    _line(p, (32, 39), (32, 12))
    _line(p, (20, 23), (32, 11), (44, 23))
    _line(p, (12, 42), (12, 53), (52, 53), (52, 42))


# What a card is about

def view(p: QPainter, _color: QColor) -> None:
    """A magnifying glass."""
    p.drawEllipse(QRectF(12, 12, 28, 28))
    _line(p, (38, 38), (52, 52))


def edit(p: QPainter, _color: QColor) -> None:
    """A pencil over a line."""
    _line(p, (14, 38), (38, 14), (48, 24), (24, 48), (13, 49), (14, 38))
    _line(p, (36, 54), (52, 54))


def log(p: QPainter, _color: QColor) -> None:
    """A page with lines."""
    p.drawRoundedRect(QRectF(13, 10, 38, 44), 5, 5)
    for y, right in ((25, 41), (38, 35)):
        _line(p, (23, y), (right, y))


def camera(p: QPainter, _color: QColor) -> None:
    p.drawRoundedRect(QRectF(9, 20, 46, 32), 6, 6)
    p.drawEllipse(QRectF(24, 28, 16, 16))
    _line(p, (24, 13), (40, 13))


def picture(p: QPainter, color: QColor) -> None:
    """A framed picture: mountains and a sun."""
    p.drawRoundedRect(QRectF(10, 13, 44, 38), 5, 5)
    _line(p, (12, 46), (25, 32), (34, 41), (41, 34), (52, 45))
    _pen(p, color, 8)
    p.drawPoint(QPointF(41, 24))


def chip(p: QPainter, _color: QColor) -> None:
    """A chip with its pins: the device, its firmware or its BIOS."""
    p.drawRoundedRect(QRectF(18, 18, 28, 28), 3, 3)
    for at in (26, 38):
        for ends in (((at, 9), (at, 17)), ((at, 47), (at, 55)), ((9, at), (17, at)), ((47, at), (55, at))):
            _line(p, *ends)


def handheld(p: QPainter, color: QColor) -> None:
    """A handheld: a screen with a stick at each side."""
    p.drawRoundedRect(QRectF(6, 17, 52, 30), 11, 11)
    p.drawRect(QRectF(22, 24, 20, 16))
    _pen(p, color, 8)
    p.drawPoint(QPointF(14, 32))
    p.drawPoint(QPointF(50, 32))


def controller(p: QPainter, color: QColor) -> None:
    """A controller, with a d-pad and two buttons."""
    path = QPainterPath(QPointF(19, 17))
    path.lineTo(45, 17)
    path.cubicTo(55, 17, 59, 39, 56, 47)
    path.cubicTo(54, 53, 47, 51, 43, 41)
    path.lineTo(21, 41)
    path.cubicTo(17, 51, 10, 53, 8, 47)
    path.cubicTo(5, 39, 9, 17, 19, 17)
    p.drawPath(path)
    _pen(p, color, 5)
    _line(p, (16, 29), (26, 29))
    _line(p, (21, 24), (21, 34))
    _pen(p, color, 7)
    p.drawPoint(QPointF(40, 31))
    p.drawPoint(QPointF(46, 26))


def plug(p: QPainter, _color: QColor) -> None:
    """A plug on its cable: what is connected, or on the mains."""
    _line(p, (23, 9), (23, 21))
    _line(p, (41, 9), (41, 21))
    _line(p, (15, 22), (49, 22))
    p.drawArc(QRectF(18, 4, 28, 38), 180 * 16, 180 * 16)
    _line(p, (32, 42), (32, 55))


def network(p: QPainter, color: QColor) -> None:
    """The arcs of Wi-Fi."""
    p.drawArc(QRectF(6, 13, 52, 52), 45 * 16, 90 * 16)
    p.drawArc(QRectF(17, 25, 30, 30), 45 * 16, 90 * 16)
    _pen(p, color, 11)
    p.drawPoint(QPointF(32, 48))


def console(p: QPainter, color: QColor) -> None:
    """A game console, standing, with its light."""
    p.drawRoundedRect(QRectF(20, 8, 24, 42), 4, 4)
    _line(p, (12, 56), (52, 56))
    _line(p, (32, 18), (32, 27))


def link(p: QPainter, _color: QColor) -> None:
    """Two links of a chain: this device joined to another."""
    p.drawRoundedRect(QRectF(7, 23, 28, 18), 9, 9)
    p.drawRoundedRect(QRectF(29, 23, 28, 18), 9, 9)


def server(p: QPainter, color: QColor) -> None:
    """Two units of a rack."""
    for top in (11, 35):
        p.drawRoundedRect(QRectF(10, top, 44, 18), 4, 4)
    _pen(p, color, 7)
    p.drawPoint(QPointF(20, 20))
    p.drawPoint(QPointF(20, 44))


def transfer(p: QPainter, _color: QColor) -> None:
    """An arrow up and an arrow down."""
    _line(p, (22, 52), (22, 13))
    _line(p, (11, 24), (22, 12), (33, 24))
    _line(p, (43, 12), (43, 51))
    _line(p, (32, 40), (43, 52), (54, 40))


def settings(p: QPainter, color: QColor) -> None:
    """Three sliders."""
    for y, knob in ((16, 42), (32, 22), (48, 36)):
        _pen(p, color, 6)
        _line(p, (11, y), (53, y))
        _pen(p, color, 14)
        p.drawPoint(QPointF(knob, y))


def gauge(p: QPainter, _color: QColor) -> None:
    """A dial with its hand: values, or a speed."""
    p.drawArc(QRectF(9, 13, 46, 46), -10 * 16, 200 * 16)
    _line(p, (32, 37), (43, 24))
    _line(p, (12, 49), (52, 49))


def look(p: QPainter, color: QColor) -> None:
    """A painter's palette."""
    p.drawEllipse(QRectF(9, 11, 46, 42))
    _pen(p, color, 8)
    for x, y in ((22, 26), (34, 21), (45, 31), (22, 40)):
        p.drawPoint(QPointF(x, y))


def brightness(p: QPainter, _color: QColor) -> None:
    """A sun."""
    p.drawEllipse(QRectF(22, 22, 20, 20))
    for turn in range(8):
        x, y = math.cos(turn * math.pi / 4), math.sin(turn * math.pi / 4)
        _line(p, (32 + 19 * x, 32 + 19 * y), (32 + 25 * x, 32 + 25 * y))


def contrast(p: QPainter, color: QColor) -> None:
    """A disc, half dark and half light."""
    p.drawEllipse(QRectF(9, 9, 46, 46))
    p.setBrush(color)
    p.drawChord(QRectF(12, 12, 40, 40), -90 * 16, 180 * 16)


def gain(p: QPainter, _color: QColor) -> None:
    """Bars that go up: a signal made stronger."""
    for x, top in ((12, 44), (25, 34), (38, 23), (51, 12)):
        _line(p, (x, 53), (x, top))


def temperature(p: QPainter, color: QColor) -> None:
    """A thermometer: the white balance, a color as a temperature."""
    p.drawLine(QPointF(32, 12), QPointF(32, 38))
    _pen(p, color, 16)
    p.drawPoint(QPointF(32, 47))
    _pen(p, color, 5)
    for y in (13, 23, 33):
        _line(p, (44, y), (51, y))


def wave(p: QPainter, _color: QColor) -> None:
    """The wave of the mains, which makes a lamp flicker."""
    path = QPainterPath(QPointF(7, 32))
    path.cubicTo(15, 4, 24, 4, 32, 32)
    path.cubicTo(40, 60, 49, 60, 57, 32)
    p.drawPath(path)


def weather(p: QPainter, _color: QColor) -> None:
    """A cloud."""
    path = QPainterPath(QPointF(19, 50))
    path.cubicTo(4, 50, 5, 30, 19, 31)
    path.cubicTo(20, 12, 44, 12, 46, 29)
    path.cubicTo(60, 28, 60, 50, 46, 50)
    path.closeSubpath()
    p.drawPath(path)


def screen(p: QPainter, _color: QColor) -> None:
    """A screen on its foot."""
    p.drawRoundedRect(QRectF(8, 11, 48, 33), 4, 4)
    _line(p, (32, 45), (32, 54))
    _line(p, (21, 54), (43, 54))


def drive(p: QPainter, color: QColor) -> None:
    """A stick of an SSD."""
    p.drawRoundedRect(QRectF(7, 19, 50, 26), 4, 4)
    p.drawRect(QRectF(16, 27, 12, 10))
    _pen(p, color, 6)
    _line(p, (39, 27), (39, 37))
    _line(p, (48, 27), (48, 37))


def card(p: QPainter, _color: QColor) -> None:
    """A memory card, with its cut corner."""
    _line(p, (16, 10), (38, 10), (49, 21), (49, 54), (15, 54), (15, 10))
    _line(p, (25, 19), (25, 27))
    _line(p, (35, 19), (35, 27))


def windows(p: QPainter, color: QColor) -> None:
    """A window with four panes."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    for x in (11, 34):
        for y in (11, 34):
            p.drawRect(QRectF(x, y, 19, 19))


def tools(p: QPainter, _color: QColor) -> None:
    """A wrench."""
    _line(p, (15, 50), (36, 29))
    p.drawArc(QRectF(31, 10, 24, 24), 95 * 16, 260 * 16)
    _line(p, (42, 11), (42, 22), (53, 22))


def apps(p: QPainter, _color: QColor) -> None:
    """Four tiles."""
    for x in (11, 36):
        for y in (11, 36):
            p.drawRoundedRect(QRectF(x, y, 17, 17), 3, 3)


def upscale(p: QPainter, _color: QColor) -> None:
    """A small square that grows into a large one."""
    _line(p, (22, 12), (52, 12), (52, 42))
    p.drawRect(QRectF(11, 33, 20, 20))
    _line(p, (33, 31), (50, 14))


def layers(p: QPainter, _color: QColor) -> None:
    """Sheets on each other: what was put into the games."""
    _line(p, (32, 10), (54, 22), (32, 34), (10, 22), (32, 10))
    _line(p, (10, 34), (32, 46), (54, 34))
    _line(p, (10, 44), (32, 56), (54, 44))


def person(p: QPainter, _color: QColor) -> None:
    """A person: a profile."""
    p.drawEllipse(QRectF(22, 9, 20, 20))
    p.drawArc(QRectF(11, 36, 42, 38), 0, 180 * 16)
    _line(p, (11, 54), (53, 54))


def search(p: QPainter, _color: QColor) -> None:
    """A magnifying glass."""
    p.drawEllipse(QRectF(11, 11, 30, 30))
    _line(p, (37, 37), (53, 53))


def skip(p: QPainter, _color: QColor) -> None:
    """A circle with a bar through it: left out."""
    p.drawEllipse(QRectF(10, 10, 44, 44))
    _line(p, (17, 17), (47, 47))


def stop(p: QPainter, color: QColor) -> None:
    """A filled square: end it."""
    p.setBrush(color)
    p.drawRoundedRect(QRectF(16, 16, 32, 32), 4, 4)
