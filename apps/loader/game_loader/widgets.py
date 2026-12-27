# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's own parts: a game's tile, an emulator's card, the strip under the tiles and the details of a game. The rest
is core's portable.py. What happens shows as a symbol (glyphs.py), never as a sentence (owner, 27-12-2026)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from bc250_core.portable import (AMBER, BODY, DIM, ON_AMBER, RADIUS, RAISED, SURFACE, TEXT, VIEW, Card, Glyph, InfoPill, Pane,
                                 font, glass, lift, px, text_label)

from . import glyphs
from .shelf import Entry

TILE_W, TILE_H = 191, 196
DIMMED = 120                            # of 255: how much a game's background is darkened under its icon
ICON_WIDTH = 0.8                        # of the tile's width
NEW = "New"                             # a tile's badge: the emulator still has to install the game
MARK = 34                               # the round mark in a tile's corner
TURN_MS, TURN = 60, 12                  # a symbol at work turns so many degrees every so many ms
DOTS = 12                               # more pages than this show as 3/14


class Symbol(QWidget):
    """One of glyphs.py in a color, *side* logical px wide. busy: it turns. What it means is its accessible name."""

    def __init__(self, side: float, glyph: glyphs.Glyph | None = None, color: str = TEXT) -> None:
        super().__init__()
        self.glyph, self.color, self.turned = glyph, color, 0
        self.setFixedSize(px(side), px(side))
        self.timer = QTimer(self)
        self.timer.setInterval(TURN_MS)
        self.timer.timeout.connect(self._turn)

    def set(self, glyph: glyphs.Glyph | None, color: str = TEXT, busy: bool = False) -> None:
        self.glyph, self.color = glyph, color
        if busy != self.timer.isActive():
            self.turned = 0
            if busy:
                self.timer.start()
            else:
                self.timer.stop()
        self.setVisible(glyph is not None)
        self.update()

    def _turn(self) -> None:
        if self.isVisible():
            self.turned = (self.turned - TURN) % 360    # the way its arrows point
            self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        if self.glyph is not None:
            glyphs.draw(QPainter(self), self.glyph, self.color, QRectF(self.rect()), self.turned)


class Bar(QWidget):
    """How much of a download is in."""

    def __init__(self) -> None:
        super().__init__()
        self.part = 0.0
        self.setFixedSize(px(220), px(8))

    def set_part(self, part: float) -> None:
        self.part = max(0.0, min(1.0, part))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        area = QRectF(self.rect())
        round_ = area.height() / 2
        for color, wide in ((RAISED, area.width()), (AMBER, area.width() * self.part)):
            if wide:
                painter.setBrush(QColor(color))
                painter.drawRoundedRect(QRectF(0, 0, max(wide, area.height()), area.height()), round_, round_)


@dataclass(frozen=True)
class Status:
    """What the window shows of what happens: a symbol, a name or a number beside it, and how far a download is. *text*
    says it in words, for Info and for a screen reader."""

    glyph: glyphs.Glyph | None = None
    short: str = ""
    text: str = ""
    color: str = AMBER
    busy: bool = False
    part: float | None = None


class StatusLine(QWidget):
    """A Status on one line."""

    def __init__(self) -> None:
        super().__init__()
        self.status = Status()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(px(10))
        self.symbol, self.short, self.bar = Symbol(24), text_label("", BODY + 1, QFont.Weight.DemiBold), Bar()
        for widget in (self.symbol, self.short, self.bar):
            row.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)
        row.addStretch()
        self.setFixedHeight(px(28))                     # the same with and without something to show
        self.fill(self.status)

    def fill(self, status: Status) -> None:
        self.status = status
        self.symbol.set(status.glyph, status.color, status.busy)
        self.short.setText(status.short)
        self.short.setStyleSheet(f"color: {status.color}; background: transparent;")
        self.short.setVisible(bool(status.short))
        self.bar.setVisible(status.part is not None)
        self.bar.set_part(status.part or 0)
        self.setAccessibleName(status.text)


class GameTile(Card):
    """A game: its own picture, or its title and its system when it has none (owner, 26-12-2026). *badge*: what it needs
    before it can start ("Needs BIOS"), or "New" before its install: a round mark with a symbol."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("", parent=parent)
        self.entry: Entry | None = None
        self.system = self.badge = ""
        self.pictures: tuple[QPixmap, QPixmap] = (QPixmap(), QPixmap())
        self.title.hide()                               # the tile draws its own text
        self.text.hide()
        self.setFixedSize(px(TILE_W), px(TILE_H))

    def show_entry(self, entry: Entry, system: str, badge: str = "") -> None:
        if self.entry is None or (entry.icon, entry.background) != (self.entry.icon, self.entry.background):
            self.pictures = (QPixmap(entry.icon), QPixmap(entry.background))
        self.entry, self.system, self.badge = entry, system, badge
        self.setAccessibleName(", ".join(filter(None, (entry.game.title, system, badge))))
        self.update()

    def has_picture(self) -> bool:
        return any(not picture.isNull() for picture in self.pictures)

    def _paint(self, focus: bool) -> None:
        lift(self, focus)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        area = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        shape = QPainterPath()
        shape.addRoundedRect(area, px(RADIUS), px(RADIUS))
        color = QColor(RAISED if self.hasFocus() else SURFACE)
        color.setAlpha(255 if self.hasFocus() else glass())
        painter.fillPath(shape, color)
        if self.has_picture():
            painter.save()
            painter.setClipPath(shape)
            self._draw_pictures(painter, area)
            painter.restore()
        elif self.entry is not None:
            painter.setPen(QColor(TEXT))
            painter.setFont(font(16, QFont.Weight.Bold))
            painter.drawText(area.adjusted(px(10), px(34), -px(10), -px(44)),
                             Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.entry.game.title)
            painter.setPen(QColor(DIM))
            painter.setFont(font(BODY, QFont.Weight.Bold))
            painter.drawText(area.adjusted(0, 0, 0, -px(14)),
                             Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, self.system)
        if self.badge:
            self._draw_badge(painter, area)
        if self.hasFocus():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(AMBER), px(3)))
            painter.drawPath(shape)

    def _draw_pictures(self, painter: QPainter, area: QRectF) -> None:
        """The game's background fills the tile, cut at its sides, with its icon on it. A game with one of the two
        shows that one."""
        icon, background = self.pictures
        if not background.isNull():
            ratio = max(area.width() / background.width(), area.height() / background.height())
            wide, high = area.width() / ratio, area.height() / ratio
            source = QRectF((background.width() - wide) / 2, (background.height() - high) / 2, wide, high)
            painter.drawPixmap(area, background, source)
            if not icon.isNull():
                painter.fillRect(area, QColor(0, 0, 0, DIMMED))
        if not icon.isNull():
            wide = area.width() * ICON_WIDTH
            high = min(wide * icon.height() / icon.width(), area.height() * ICON_WIDTH)
            wide = high * icon.width() / icon.height()
            painter.drawPixmap(QRectF(area.center().x() - wide / 2, area.center().y() - high / 2, wide, high), icon,
                               QRectF(icon.rect()))

    def _draw_badge(self, painter: QPainter, area: QRectF) -> None:
        box = QRectF(area.left() + px(9), area.top() + px(9), px(MARK), px(MARK))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(AMBER))
        painter.drawEllipse(box)
        inset = px(MARK) * 0.2
        glyphs.draw(painter, glyphs.save if self.badge == NEW else glyphs.warn, ON_AMBER,
                    box.adjusted(inset, inset, -inset, -inset))


class EmulatorCard(Card):
    """An emulator on the Emulators page: the system, the emulator, and its state as a symbol with its version. The state
    in words (state) is what Info says."""

    HEIGHT = 160

    def __init__(self, system: str, name: str) -> None:
        super().__init__(system, name)
        self.setFixedHeight(px(self.HEIGHT))
        self.title.setFont(font(24, QFont.Weight.ExtraBold))
        self.layout().addStretch()
        self.state = ""
        self.line = StatusLine()
        self.layout().addWidget(self.line)
        self.layout().addSpacing(px(6))

    def show_state(self, state: str, glyph: glyphs.Glyph, version: str = "", attention: bool = False) -> None:
        self.state = state
        self.line.fill(Status(glyph, version, state, AMBER if attention else TEXT))
        self.setAccessibleName(f"{self.title.text()}, {self.text.text()}, {state}")


class QuitHint(QWidget):
    """How a game is quit: the three buttons to hold, and a power sign."""

    def __init__(self) -> None:
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(px(6))
        for button in (VIEW, "LB", "RB"):
            row.addWidget(Glyph(button))
        row.addSpacing(px(4))
        row.addWidget(Symbol(24, glyphs.leave, DIM))


class Strip(Pane):
    """Under the tiles: the chosen game's title, a status line, and how a game is quit."""

    def __init__(self) -> None:
        super().__init__()
        self.column.setContentsMargins(px(22), px(8), px(22), px(8))
        self.setFixedHeight(px(80))
        row = QHBoxLayout()
        self.column.addLayout(row)
        left = QVBoxLayout()
        left.setSpacing(px(2))
        row.addLayout(left, 1)
        self.name = text_label("", 20, QFont.Weight.Bold)
        self.line = StatusLine()
        left.addStretch()
        left.addWidget(self.name)
        left.addWidget(self.line)
        left.addStretch()
        self.quit = QuitHint()
        row.addWidget(self.quit, 0, Qt.AlignmentFlag.AlignVCenter)

    def fill(self, name: str, status: Status) -> None:
        self.name.setText(name)
        self.name.setVisible(bool(name))
        self.line.fill(status)
        self.line.setVisible(status.glyph is not None)      # without one, the title is in the middle
        self.quit.setVisible(bool(name))
        self.setVisible(bool(name) or status.glyph is not None)


class EmptyPage(QWidget):
    """A tab without games: one large symbol. Why, and where the games go, is behind Info."""

    def __init__(self) -> None:
        super().__init__()
        column = QVBoxLayout(self)
        column.addStretch()
        self.symbol = Symbol(150, glyphs.folder, DIM)
        column.addWidget(self.symbol, 0, Qt.AlignmentFlag.AlignHCenter)
        column.addStretch()

    def fill(self, glyph: glyphs.Glyph, text: str) -> None:
        self.symbol.set(glyph, DIM)
        self.setAccessibleName(text)


class DetailsPane(Pane):
    """One game: a row for each thing known about it, a status line at the bottom, and Info at the top right."""

    def __init__(self) -> None:
        super().__init__()
        self.name = text_label("", 24, QFont.Weight.ExtraBold, wrap=True)
        self.info = InfoPill("", "")
        top = QHBoxLayout()
        top.addWidget(self.name, 1)
        top.addWidget(self.info, 0, Qt.AlignmentFlag.AlignTop)
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(px(24))
        self.grid.setVerticalSpacing(px(8))
        self.grid.setColumnStretch(1, 1)
        self.status = StatusLine()
        self.column.addLayout(top)
        self.column.addSpacing(px(10))
        self.column.addLayout(self.grid)
        self.column.addStretch()
        self.column.addWidget(self.status)
        self.rows: list[tuple[str, str]] = []

    def fill(self, name: str, rows: Sequence[tuple[str, str]], status: Status, info: str) -> None:
        self.name.setText(name)
        self.info.title, self.info.info = name, info
        self.status.fill(status)
        if list(rows) == self.rows:
            return
        while self.grid.count():
            widget = self.grid.takeAt(0).widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        self.rows = list(rows)
        for at, (label, value) in enumerate(rows):
            self.grid.addWidget(text_label(label, BODY + 1, color=DIM), at, 0, Qt.AlignmentFlag.AlignTop)
            self.grid.addWidget(text_label(value, BODY + 1, wrap=True), at, 1)


class PageMarker(QWidget):
    """A dot per page, the page that shows in amber, while a tab has more games than one page holds. A tap shows the
    next page."""

    pressed = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.page, self.pages = 0, 1
        self.hide()

    def set_page(self, page: int, pages: int) -> None:
        self.page, self.pages = page, pages
        self.setFixedSize(px(18 * pages if pages <= DOTS else 80), px(30))
        self.setAccessibleName(f"Page {page + 1} of {pages}")
        self.setVisible(pages > 1)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.pages > DOTS:
            painter.setPen(QColor(DIM))
            painter.setFont(font(BODY, QFont.Weight.DemiBold))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, f"{self.page + 1}/{self.pages}")
            return
        painter.setPen(Qt.PenStyle.NoPen)
        for at in range(self.pages):
            painter.setBrush(QColor(AMBER if at == self.page else DIM))
            painter.drawEllipse(QPointF(px(9) + at * px(18), self.height() / 2), px(4), px(4))

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt override)
        if event.button() == Qt.MouseButton.LeftButton:
            self.pressed.emit()
        super().mousePressEvent(event)
