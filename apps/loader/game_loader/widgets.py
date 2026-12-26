# SPDX-License-Identifier: GPL-3.0-or-later
"""The window's own parts: a game's tile, an emulator's card, the strip under the tiles and the details of a game. The rest
is core's portable.py."""

from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QGridLayout, QLabel, QWidget

from bc250_core.portable import (AMBER, BODY, DIM, LEGEND, ON_AMBER, RADIUS, RAISED, SURFACE, TEXT, Card, Pane, font, glass,
                                 lift, px, text_label)

from .shelf import Entry

TILE_W, TILE_H = 191, 196
DIMMED = 120                            # of 255: how much a game's background is darkened under its icon
ICON_WIDTH = 0.8                        # of the tile's width


class GameTile(Card):
    """A game: its own picture, or its title and its system when it has none (owner, 26-12-2026). *badge*: what it needs
    before it can start ("Needs BIOS")."""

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
        self.setAccessibleName(f"{entry.game.title}, {system}")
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
        painter.setFont(font(LEGEND - 1, QFont.Weight.Bold))
        box = QRectF(area.left() + px(9), area.top() + px(9),
                     painter.fontMetrics().horizontalAdvance(self.badge) + px(18), px(25))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(AMBER))
        painter.drawRoundedRect(box, box.height() / 2, box.height() / 2)
        painter.setPen(QColor(ON_AMBER))
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, self.badge)


class EmulatorCard(Card):
    """An emulator on the Emulators page: the system, the emulator, its state and one line about it."""

    HEIGHT = 205

    def __init__(self, system: str, name: str) -> None:
        super().__init__(system, name)
        self.setFixedHeight(px(self.HEIGHT))
        self.title.setFont(font(24, QFont.Weight.ExtraBold))
        self.layout().addStretch()
        self.state = text_label("", 18, QFont.Weight.Bold)
        self.line = text_label("", BODY, color=DIM, wrap=True)
        self.layout().addWidget(self.state)
        self.layout().addWidget(self.line)

    def show_state(self, state: str, line: str, attention: bool = False) -> None:
        self.state.setText(state)
        self.state.setStyleSheet(f"color: {AMBER if attention else TEXT}; background: transparent;")
        self.line.setText(line)


class Strip(Pane):
    """Under the tiles: the chosen game's title and one line, amber when it is a message."""

    def __init__(self) -> None:
        super().__init__()
        self.column.setContentsMargins(px(22), px(8), px(22), px(8))
        self.column.setSpacing(0)
        self.name = text_label("", 20, QFont.Weight.Bold)
        self.line = text_label("", BODY)
        self.column.addWidget(self.name)
        self.column.addWidget(self.line)

    def fill(self, name: str, line: str, message: bool = False) -> None:
        self.name.setText(name)
        self.line.setText(line)
        self.line.setStyleSheet(f"color: {AMBER if message else DIM}; background: transparent;")


class DetailsPane(Pane):
    """One game: a row for each thing known about it, and a status line at the bottom."""

    def __init__(self) -> None:
        super().__init__()
        self.name = text_label("", 24, QFont.Weight.ExtraBold, wrap=True)
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(px(24))
        self.grid.setVerticalSpacing(px(8))
        self.grid.setColumnStretch(1, 1)
        self.status = text_label("", BODY + 1, QFont.Weight.DemiBold, AMBER, wrap=True)
        self.column.addWidget(self.name)
        self.column.addSpacing(px(10))
        self.column.addLayout(self.grid)
        self.column.addStretch()
        self.column.addWidget(self.status)
        self.rows: list[tuple[str, str]] = []

    def fill(self, name: str, rows: Sequence[tuple[str, str]], status: str = "") -> None:
        self.name.setText(name)
        self.status.setText(status)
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


class PageMarker(QLabel):
    """"Page 1 of 2", while a tab has more games than one page holds. A tap shows the next page."""

    pressed = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.setFont(font(LEGEND, QFont.Weight.DemiBold))
        self.setStyleSheet(f"color: {DIM}; background: transparent;")
        self.hide()

    def set_page(self, page: int, pages: int) -> None:
        self.setText(f"Page {page + 1} of {pages}")
        self.setVisible(pages > 1)

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt override)
        if event.button() == Qt.MouseButton.LeftButton:
            self.pressed.emit()
        super().mousePressEvent(event)
