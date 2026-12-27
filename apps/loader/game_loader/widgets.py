# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's own parts: a game's tile, an emulator's card, the strip under the tiles and the details of a game. The rest
is core's portable.py. What happens shows as a symbol (core's glyphs.py), never as a sentence (owner, 27-12-2026)."""

from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from bc250_core import glyphs
from bc250_core.portable import (AMBER, BODY, DIM, ON_AMBER, RADIUS, RAISED, SURFACE, TEXT, VIEW, Card, Glyph, InfoPill, Pane,
                                 Status, StatusLine, Symbol, font, glass, lift, px, text_label)

from .shelf import Entry

TILE_W, TILE_H = 191, 196
DIMMED = 120                            # of 255: how much a game's background is darkened under its icon
ICON_WIDTH = 0.8                        # of the tile's width
NEW = "New"                             # a tile's badge: the emulator still has to install the game
MARK = 34                               # the round mark in a tile's corner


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
        self.state = ""
        self.layout().removeWidget(self.line)
        self.layout().addStretch()
        self.layout().addWidget(self.line)              # at the bottom, not right under the name
        self.line.show()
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
