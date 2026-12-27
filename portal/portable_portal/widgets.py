# SPDX-License-Identifier: GPL-3.0-or-later
"""The portal's own widgets on the portable window: the strip under the tiles (what the focused app is and does,
with its pills), the details page of an app, the Settings page (the portal's own version and update) and the ROG
XBOX Ally X's Performance Mode page (the Operating Mode page until 05-11-2026). The tabs
(LB and RB step through the categories) are core's Tabs. Direction D's portal screen (the owner's, 26-10-2026)."""

from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from bc250_core import glyphs
from bc250_core.portable import (AMBER, BODY, DIM, LEGEND, ON_AMBER, PICTURE_RULES, RADIUS, RAISED, TEXT, VEIL_MAX,
                                 VEIL_STEP, InfoPill, Pane, PaneStatus, Row, Status, Symbol, Words, font, px,
                                 text_label)

from . import music
from .operating_mode import BY_LETTER, MODES
from .weather import MATCHES, Place

WALLPAPER_FOLDER = r"%LOCALAPPDATA%\windows-portable-suite\wallpapers"   # as the user finds it
MUSIC_FOLDER, MUSIC_RULES = music.FOLDER, music.RULES
NAME = 24                               # pt: the name at the top of a pane
LAUNCH, ICON = 36, 26                   # a launch button's square, as high as a tab's name, and its icon


class AppPane(Pane):
    """The strip under the tiles: the focused app's name, and a symbol with its version for how it is or what happened
    last. The words, its versions and what it does are on its Details page (X), behind Info. What A and Y
    do (Install or Open, Update) is in the window's legend, never a pill (owner, 29-10-2026: one way everywhere):
    main and other keep their texts for it."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.column.setContentsMargins(px(24), px(14), px(24), px(14))
        self.info = InfoPill("Windows Portable Suite", "")      # never shown: Menu is Settings here, X has the words
        self.name = text_label("", 22, QFont.Weight.ExtraBold)
        self.status = PaneStatus(self.info)
        self.versions, self.summary = Words(self.info), Words(self.info)
        self.column.addWidget(self.name)
        self.column.addSpacing(px(4))
        self.column.addWidget(self.status)
        self.main = self.other = ""                     # A's and Y's text in the legend; "" for none

    def fill(self, name: str, versions: str, summary: str, status: Status, main: str, other: str) -> None:
        """The name and the symbol, the words, and A's and Y's in the legend: "" for none (no Y without an update)."""
        self.name.setText(name)
        self.info.title = name or "Windows Portable Suite"
        self.versions.setText(versions)
        self.summary.setText(summary)
        self.status.put(status)
        self.main, self.other = main, other


class UpdateBanner(QWidget):
    """On the tabs' line while a newer portal is out (owner, 01-11-2026: the update was hidden on the Settings page):
    amber, two arrows and the version, gone once there is no update. While it downloads the arrows turn, with how much
    is in. A tap does what Y does."""

    pressed = pyqtSignal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("banner")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setStyleSheet(f"QWidget#banner {{ background: {AMBER}; border-radius: {px(RADIUS)}px; }}")
        row = QHBoxLayout(self)
        row.setContentsMargins(px(12), px(5), px(14), px(5))
        row.setSpacing(px(8))
        self.symbol = Symbol(20, glyphs.refresh, ON_AMBER)
        self.short = text_label("", BODY, QFont.Weight.ExtraBold, ON_AMBER)
        for widget in (self.symbol, self.short):
            row.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)
        self.hide()

    def set_update(self, words: str, short: str, busy: bool = False) -> None:
        """*short* beside the arrows, *words* for a screen reader."""
        self.setAccessibleName(words)
        self.symbol.set(glyphs.refresh, ON_AMBER, busy)
        self.short.setText(short)
        self.short.setVisible(bool(short))

    def text(self) -> str:
        return self.accessibleName()

    def mousePressEvent(self, event) -> None:  # noqa: N802 (Qt override)
        if event.button() == Qt.MouseButton.LeftButton:
            self.pressed.emit()
        super().mousePressEvent(event)


class Count(QWidget):
    """On the tabs' line: how many of the suite's apps are installed, of all it lists, a check and "12/20" (owner,
    07-11-2026)."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(px(12), 0, px(4), 0)     # apart from the buttons and the banner
        row.setSpacing(px(5))
        self.short = text_label("", LEGEND, QFont.Weight.DemiBold, DIM)
        for widget in (Symbol(18, glyphs.check, DIM), self.short):
            row.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)

    def set_count(self, installed: int, listed: int) -> None:
        self.short.setText(f"{installed}/{listed}")
        self.setAccessibleName(f"Installed {installed} of {listed}")


def sliders_symbol(size: int = 96) -> QPixmap:
    """The suite's own symbol for Command Center (owner, 07-11-2026: our own icon where an app's does not serve; ASUS
    gives it Armoury Crate's): three sliders, each a line with its knob at another place, in the text's color."""
    picture = QPixmap(size, size)
    picture.fill(Qt.GlobalColor.transparent)
    painter = QPainter(picture)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    line = max(2, size // 14)
    knob = size // 6
    for row, at in ((0.25, 0.68), (0.5, 0.32), (0.75, 0.56)):
        y = round(size * row)
        painter.setPen(QPen(QColor(TEXT), line, cap=Qt.PenCapStyle.RoundCap))
        painter.drawLine(round(size * 0.12), y, round(size * 0.88), y)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(AMBER))
        painter.drawEllipse(QPointF(size * at, y), knob, knob)
    painter.end()
    return picture


def switch_symbol(size: int = 96) -> QPixmap:
    """The suite's own symbol for XBOX mode ↔ Desktop (owner, 07-11-2026): a screen with two arrows, one each way, in
    amber, as Win + F11 switches either way."""
    picture = QPixmap(size, size)
    picture.fill(Qt.GlobalColor.transparent)
    painter = QPainter(picture)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    line = max(2, size // 16)
    painter.setPen(QPen(QColor(TEXT), line))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(QRectF(size * 0.08, size * 0.14, size * 0.84, size * 0.62), size * 0.08, size * 0.08)
    painter.drawLine(round(size * 0.34), round(size * 0.88), round(size * 0.66), round(size * 0.88))   # the stand
    painter.setPen(QPen(QColor(AMBER), line, cap=Qt.PenCapStyle.RoundCap, join=Qt.PenJoinStyle.RoundJoin))
    head = size * 0.09
    for y, start, end in ((0.36, 0.26, 0.74), (0.56, 0.74, 0.26)):      # right, then back left
        y, start, end = size * y, size * start, size * end
        way = 1 if end > start else -1
        painter.drawLine(QPointF(start, y), QPointF(end, y))
        painter.drawLine(QPointF(end, y), QPointF(end - way * head, y - head))
        painter.drawLine(QPointF(end, y), QPointF(end - way * head, y + head))
    painter.end()
    return picture


OWN_SYMBOLS = {"command": sliders_symbol, "xboxmode": switch_symbol}


def own_symbol(key: str) -> QPixmap | None:
    """The suite's own symbol of a tabs' line button, None for one that shows its program's icon."""
    draw = OWN_SYMBOLS.get(key)
    return draw() if draw is not None else None


class LaunchButton(Row):
    """A button on the tabs' line that starts a program of the device's (owner, 07-11-2026: Steam, XBOX, Armoury
    Crate and Command Center beside the categories): a square with the program's own icon (owner, 07-11-2026: symbols,
    not text, the line had no room), its name on hover, drawn as a row, the focus with the amber edge; the d-pad
    reaches it up from the tiles, A or a tap starts it (activated). Without an icon (the program is not here) the
    suite's own symbol: the name's initials."""

    def __init__(self, key: str, name: str, icon: QPixmap | None = None, verb: str = "Start",
                 parent: QWidget | None = None):
        super().__init__("", parent)
        self.key, self.name = key, name
        self.action = f"{verb} {name}".strip()          # A's text in the row at the bottom
        self.setToolTip(name)
        self.setStyleSheet(f"QToolTip {{ color: {TEXT}; background: {RAISED}; border: none; padding: {px(4)}px; }}")
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.label.setFont(font(BODY, QFont.Weight.ExtraBold))
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side = px(LAUNCH)
        self.setFixedSize(side, side)
        self.set_icon(icon)

    def set_icon(self, icon: QPixmap | None) -> None:
        if icon is not None and not icon.isNull():
            size = px(ICON)
            self.label.setPixmap(icon.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation))
        else:
            self.label.setPixmap(QPixmap())
            self.label.setText("".join(word[0] for word in self.name.split())[:2])

    def has_icon(self) -> bool:
        return not self.label.pixmap().isNull()


def _rows(grid: QGridLayout, rows: Sequence[tuple[str, str]]) -> None:
    while grid.count():
        item = grid.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.hide()                           # gone now, not when Qt deletes it later
            widget.deleteLater()
    for r, (label, value) in enumerate(rows):
        grid.addWidget(text_label(label, BODY + 1, color=DIM), r, 0, Qt.AlignmentFlag.AlignTop)
        shown = text_label(value, BODY + 1, QFont.Weight.DemiBold, wrap=True)
        grid.addWidget(shown, r, 1)
    grid.setColumnStretch(1, 1)


def _heading(name: QWidget, info: InfoPill) -> QHBoxLayout:
    """A page's top: its name, and Info at the right."""
    row = QHBoxLayout()
    row.addWidget(name)
    row.addStretch()
    row.addWidget(info, 0, Qt.AlignmentFlag.AlignTop)
    return row


class DetailsPane(Pane):
    """An app's details page (X): how it is, its versions and where it is, and what it does behind Info; A Open
    and Y Remove are in the window's legend (open, remove: their texts, "" for none)."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.name = text_label("", NAME, QFont.Weight.ExtraBold)
        self.info = InfoPill("Details", "")
        self.column.addLayout(_heading(self.name, self.info))
        self.status = PaneStatus(self.info)
        self.summary, self.notes = Words(self.info), Words(self.info)
        self.column.addSpacing(px(4))
        self.column.addWidget(self.status)
        self.column.addSpacing(px(12))
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(px(16))
        self.grid.setVerticalSpacing(px(4))
        self.column.addLayout(self.grid)
        self.column.addStretch()
        self.open = self.remove = ""                    # A's and Y's text in the legend; "" for none

    def fill(self, name: str, summary: str, rows: Sequence[tuple[str, str]], status: Status, can_open: bool,
             can_remove: bool, remove_text: str = "Remove", notes: str = "") -> None:
        """*notes*: what a value of *rows* asks for, or why the app is withdrawn, behind Info."""
        self.name.setText(name)
        self.info.title = name or "Details"
        self.summary.setText(summary)
        self.notes.setText(notes)
        _rows(self.grid, rows)
        self.status.put(status)
        self.open = "Open" if can_open else ""
        self.remove = remove_text if can_remove else ""


class SuitePane(Pane):
    """The Settings page (Menu): a symbol with the portal's version, or the newer one that is out, with Update
    (Y) then (what it changes, app by app, is behind the information icon: owner, 01-11-2026, eight apps'
    lines ran over each other); and the suite's settings, a row each that A changes (owner, 28-10-2026: the
    wallpaper on or off; 29-10-2026: the sound on or off; 30-10-2026: which wallpaper, and its transparency; the XBOX
    menu row went on 07-11-2026: the XBOX app had to be ended and started again for it, which took long). What
    each does is behind the information icon (Menu), not in lines under the rows (owner, 30-10-2026: no long lines
    of text where the space is not there). They had a page of their own on View until View became the suite's Exit
    app (owner, 29-10-2026). Columns under a heading each, at most five rows in one (owner, 06-11-2026 and
    07-11-2026: seven rows in a column lay too close, the focused one's edge was cut off): the d-pad moves up and
    down a column, left and right between them. A fourth column, Sound and music, came with the Music row (owner,
    14-11-2026: the portal's background music, Off, Built-in or a track of the user's own): the first three were
    full."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.info = InfoPill("Settings", "")
        self.column.addLayout(_heading(text_label("Settings", NAME, QFont.Weight.ExtraBold), self.info))
        self.status = PaneStatus(self.info)
        self.version, self.news = Words(self.info), Words(self.info)
        self.column.addSpacing(px(4))
        self.column.addWidget(self.status)
        self.column.addSpacing(px(16))
        self.wallpaper = Row("Wallpaper: Built-in")
        self.transparency = Row("Transparency: 59 %")
        self.sound = Row("Sound: On")
        self.music = Row("Music: Built-in")
        self.mode = Row("Performance mode: Turbo")
        self.mode.hide()                                # on the ROG XBOX Ally X only
        self.xbox_mode = Row("XBOX mode ↔ Desktop")       # Win + F11 (owner, 05-11-2026)
        # Windows' display setup, as Win + P names it (owner, 07-11-2026): XBOX mode runs on the main screen only
        # (owner, 05-11-2026), so the four are always shown, as with the TV alone Windows sees one screen, and the way
        # back has to stay at hand
        self.handheld = Row("PC screen only")
        self.both = Row("Duplicate")
        self.extend = Row("Extend")
        self.tv = Row("Second screen only")
        self.screen_row = Row("Screen: PC screen")
        self.screen_row.hide()                          # with a second screen attached
        # The clock and the weather at the top (owner, 06-11-2026)
        self.hours = Row("Clock: 24 hours")
        self.seconds = Row("Seconds: Off")
        self.zone = Row("Time zone: CET")
        self.place = Row("Location: Off")
        self.autostart = Row("Start at sign-in: Off")   # owner, 07-11-2026: turned on with a second press
        columns = QHBoxLayout()
        columns.setSpacing(px(20))
        for glyph, heading, rows in ((glyphs.look, "Look and device",
                                      (self.wallpaper, self.transparency, self.mode, self.xbox_mode)),
                              (glyphs.sound, "Sound and music", (self.sound, self.music)),
                              (glyphs.clock, "Start, clock and weather",
                               (self.autostart, self.hours, self.seconds, self.zone,
                                                            self.place)),
                              (glyphs.screen, "Screens",
                               (self.handheld, self.both, self.extend, self.tv, self.screen_row))):
            column = QVBoxLayout()
            column.setSpacing(px(8))
            symbol = Symbol(28, glyph, DIM)             # what the column is about
            symbol.setAccessibleName(heading)
            column.addWidget(symbol)
            for row in rows:
                column.addWidget(row)
            column.addStretch()
            columns.addLayout(column, 1)
        self.column.addLayout(columns, 1)
        self.action = ""                                # Y's text in the legend: Check again, Update to x.y.z
        self.refused: dict[str, str] = {}
        self.brings = ""                                # what a newer portal changes, app by app, for the information
        self._explain()

    def fill(self, version: str, rows: Sequence[tuple[str, str]], status: Status, action: str,
             brings: str = "") -> None:
        """*rows*: the newest release and what it brings, in words behind Info. *brings*: a newer portal's
        changes, one line per app, in the information (Menu), "" for none."""
        self.version.setText(version)
        self.news.setText("\n".join(f"{label}: {value}" for label, value in rows))
        self.status.put(status)
        self.action = action
        if brings != self.brings:
            self.brings = brings
            self._explain()

    def _explain(self) -> None:
        """The information icon's text: each setting, where your own wallpapers go and by which rules, the pictures in
        that folder that cannot be one with why, and the buttons at the
        bottom (owner, 30-10-2026)."""
        parts = [f"The update brings:\n{self.brings}"] if self.brings else []
        parts += [
            "Wallpaper: a picture behind the tiles, in every app of the suite. Each app shows it from its next "
            "start. The A button picks the next one:\n"
            "• Off, the plain dark background\n"
            "• Built-in, the suite's own picture\n"
            "• each of your own pictures, by file name",
            f"Your own pictures go in {WALLPAPER_FOLDER}. Paste that in File Explorer's address bar. They must be "
            f"{PICTURE_RULES}. A picture is cropped to the screen, never stretched.",
        ]
        if self.refused:
            parts.append("Not used: " + "; ".join(f"{name} ({why})" for name, why in self.refused.items()) + ".")
        parts += [f"Transparency: how much of the dark background lies over the wallpaper, so the text stays easy to "
                  f"read. The A button adds {VEIL_STEP} %, up to {VEIL_MAX} %, then starts at 0 %.",
                  "Sound: the portal's intro sound and a short one on each controller button, for the suite.",
                  "Music: a track that plays quietly, over and over, while the portal is in front. It is apart "
                  "from Sound, so either can be off while the other is on. The A button picks the next one: Off, "
                  "Built-in (the portal's own track), then each of your own tracks, by file name. Your own tracks "
                  f"go in {MUSIC_FOLDER}. Paste that in File Explorer's address bar. They must be {MUSIC_RULES}.",
                  "Clock: the time at the top in 24 hours (17:04) or 12 hours (5:04 PM).\n"
                  "Seconds: with or without them.\n"
                  "Time zone: Amsterdam time (CET, in summer CEST) or UTC. Its name follows the time.\n"
                  "The A button switches each.",
                  "Location: a place, whose weather shows at the top before the date. You see its symbol and the "
                  "temperature, looked up again every 15 minutes. The A button opens its page. Type part of the "
                  "name, and A searches. R3 opens Windows' touch keyboard. The d-pad picks a place and A takes it, "
                  "or Off for none. Weather data by Open-Meteo.com."]
        if self.mode.isVisibleTo(self):
            parts.append("Performance mode: the ROG XBOX Ally X's mode, as Armoury Crate's Command Center offers them. "
                         "The A button opens its page.")
        if self.screen_row.isVisibleTo(self):
            parts.append("Screen: the screen the portal is on, when a second screen is attached, such as a TV or a "
                         "monitor. The A button, or LT on any page, moves it to the next screen. The portal starts "
                         "again there, sized for it. When a download or an install runs, that finishes first. The "
                         "suite's apps open on that screen from then on, while it is attached. Win + Shift + the "
                         "left or right arrow key, shown at the bottom left, moves a window of the suite as well.")
        parts.append("PC screen only, Duplicate, Extend and Second screen only: Windows' display setting for "
                     "everything on the handheld, as Win + P names and sets it. The portal then starts again, "
                     "sized for its screen.\n"
                     "• PC screen only: the handheld's screen only, and its speakers.\n"
                     "• Duplicate: the same picture on both screens, XBOX mode too.\n"
                     "• Extend: both screens, the second one beside the handheld's. XBOX mode runs on the main "
                     "screen only, and the second screen stays empty in it.\n"
                     "• Second screen only: the TV or monitor only. XBOX mode, the portal, the games and the sound "
                     "are all there, and the handheld's screen goes dark.\n"
                     "When you set one of the others here, exiting the portal sets PC screen only again. So does "
                     "the next sign-in after a restart.")
        parts.append("Start at sign-in: the portal starts by itself, full screen, each time you sign in to "
                     "Windows. It uses a shortcut in your Startup folder, in your own account. The A button asks "
                     "first. Press A again within five seconds to turn it on. A turns it off again. Only the "
                     "installed portal can start at sign-in. Uninstalling the suite takes the shortcut away.")
        parts.append("XBOX mode ↔ Desktop: Windows' switch between XBOX mode and the desktop (Win + F11), either "
                     "way. When you come back to XBOX mode, Windows may ask whether to restart for better "
                     "performance. That is its own question, and you answer it with the controller.")
        parts.append("The icons beside the categories start these:\n"
                     "• Steam, with its library in Big Picture\n"
                     "• the XBOX app\n"
                     "• XBOX mode or the desktop (Win + F11)\n"
                     "• Armoury Crate\n"
                     "• its Command Center\n"
                     "Tap one, or press the d-pad up from the tiles and then A. The mouse over one shows its name. "
                     "Command Center opens with Ctrl + Alt + C, a shortcut you set once in Armoury Crate SE's "
                     "settings. A program that is not on this device shows its initials, and says so when you "
                     "press it.")
        parts.append("With a second screen in Extend, you can also drag the portal to the other screen, with a "
                     "finger or the mouse. Drag it by its top, the name or the clock. It moves there, as LT does.")
        parts += ["Every setting is kept for the next start.",
                  "The buttons at the bottom: A changes the setting with the focus. Y looks for a newer portal on "
                  "GitHub (Check again), or downloads and installs it (Update to x.y.z). RT opens "
                  "Game Loader with your games (where it is installed). R3 (the right stick "
                  "pressed) shows Windows' touch keyboard, or hides it. Menu (☰) shows this. B "
                  "goes back to the tiles. View (⧉) exits the portal."]
        self.info.info = "\n\n".join(parts)

    def set_wallpaper(self, name: str, refused: dict[str, str] | None = None) -> None:
        """The Wallpaper row: *name* (Off, Built-in or a picture's); *refused*: the pictures in the folder that cannot be
        one, each with the rule it breaks, for the information."""
        self.wallpaper.set_text(f"Wallpaper: {name}")
        self.refused = dict(refused or {})
        self._explain()

    def set_transparency(self, percent: int) -> None:
        self.transparency.set_text(f"Transparency: {percent} %")

    def set_sound(self, on: bool) -> None:
        self.sound.set_text(f"Sound: {'On' if on else 'Off'}")

    def set_music(self, name: str) -> None:
        """The Music row: *name* (Off, Built-in or a track's file name)."""
        self.music.set_text(f"Music: {name}")

    def set_screen(self, name: str) -> None:
        """The Screen row: "" with one screen (hidden), else the name of the screen the portal is on."""
        self.screen_row.setVisible(bool(name))
        if name:
            self.screen_row.set_text(f"Screen: {name}")
        self._explain()

    def set_clock(self, twelve_hour: bool, seconds: bool, zone: str) -> None:
        self.hours.set_text(f"Clock: {'12 hours' if twelve_hour else '24 hours'}")
        self.seconds.set_text(f"Seconds: {'On' if seconds else 'Off'}")
        self.zone.set_text(f"Time zone: {zone}")

    def set_autostart(self, on: bool, asked: bool = False) -> None:
        """The Start at sign-in row: On or Off, or the second press it waits for."""
        self.autostart.set_text("Start at sign-in: " + ("press A again" if asked else "On" if on else "Off"))

    def set_place(self, name: str) -> None:
        """The Location row: the place's name, "" for Off."""
        self.place.set_text(f"Location: {name or 'Off'}")

    def set_mode(self, name: str) -> None:
        """The Operating mode row: "" off the ROG XBOX Ally X (hidden), else the active mode's name."""
        self.mode.setVisible(bool(name))
        if name:
            self.mode.set_text(f"Performance mode: {name}")
        self._explain()


class PlacePane(Pane):
    """The Location page (owner, 06-11-2026): a field for part of a place's name, A searches Open-Meteo's places, and
    the matches as rows under it, A takes the one with the focus; Off takes none (no weather). R3 opens Windows'
    touch keyboard for the field, Y goes back to it from the rows, B back to Settings."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.info = InfoPill("Location", (
            "Type part of the place's name, then press A to search. R3 shows Windows' touch keyboard.\n\n"
            "The d-pad picks a place, and A takes it. Its weather then shows at the top. Off is for no weather. Y goes "
            "from the name to the list, and back.\n\n"
            "Weather data by Open-Meteo.com."))
        self.column.addLayout(_heading(text_label("Location", NAME, QFont.Weight.ExtraBold), self.info))
        self.status = PaneStatus(self.info)
        self.column.addSpacing(px(4))
        self.column.addWidget(self.status)
        self.column.addSpacing(px(12))
        self.field = QLineEdit()
        self.field.setFont(font(BODY + 2))
        self.field.setMinimumHeight(px(44))
        self.field.setPlaceholderText("Amsterdam")
        self.field.setStyleSheet(f"QLineEdit {{ color: {TEXT}; background: {RAISED}; border: none; "
                                 f"border-radius: {px(10)}px; padding: 0 {px(12)}px; }}")
        self.column.addWidget(self.field)
        self.column.addSpacing(px(10))
        self.rows: list[Row] = []
        listed = QVBoxLayout()
        listed.setSpacing(px(8))                        # apart, so the focused row's edge shows whole
        for _ in range(MATCHES):
            row = Row("")
            row.hide()
            self.rows.append(row)
            listed.addWidget(row)
        self.off = Row("Off")
        listed.addWidget(self.off)
        self.column.addLayout(listed)
        self.column.addStretch()
        self.places: list[Place] = []

    def show_places(self, places: Sequence[Place]) -> None:
        """The matches as rows, the first *MATCHES*; none: the rows hidden."""
        self.places = list(places)[:len(self.rows)]
        for row, found in zip(self.rows, [*self.places, *[None] * len(self.rows)]):
            row.setVisible(found is not None)
            if found is not None:
                row.set_text(found.label)


class ModePane(Pane):
    """The ROG XBOX Ally X's Operating Mode page (owner, 31-10-2026): Silent, Performance, Turbo and Windows, a row each
    with its watts for the power source the device is on now; A sets the mode with the focus. Under them the Watt
    limits row installs or removes the helper that writes the watts. Shown only on the Ally X, from the Settings
    page's Operating mode row."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.info = InfoPill("Performance Mode", "")
        self.column.addLayout(_heading(text_label("Performance Mode", NAME, QFont.Weight.ExtraBold), self.info))
        self.status = PaneStatus(self.info)
        self.source = Words(self.info)
        self.power = Symbol(24, glyphs.plug, DIM)       # the charger or the battery: the watts are that one's
        line = QHBoxLayout()
        line.setSpacing(px(16))
        line.addWidget(self.power)
        line.addWidget(self.status, 1)
        self.column.addSpacing(px(4))
        self.column.addLayout(line)
        self.column.addSpacing(px(16))
        self.active = ""                                # the letter of the active mode's row, the one with the check
        self.marks: dict[str, Symbol] = {}
        self.rows: dict[str, Row] = {}
        for mode in MODES:
            row = Row(mode.name)
            self.rows[mode.letter] = row
            mark = self.marks[mode.letter] = Symbol(22, glyphs.check, AMBER)
            mark.setAccessibleName("Active")
            mark.hide()
            row.layout().addWidget(mark, 0, Qt.AlignmentFlag.AlignVCenter)
            self.column.addWidget(row)
            self.column.addSpacing(px(6))
        self.column.addSpacing(px(10))
        self.helper = Row("Watt limits: Install")
        self.column.addWidget(self.helper)
        self.column.addStretch()
        self.info.info = "\n\n".join([
            "The ROG XBOX Ally X's performance modes, as Armoury Crate's Command Center offers them. Each row "
            "shows the mode's sustained, slow and fast watt limits, on the power source the device is on now. "
            "Armoury Crate keeps one set for the charger and one for the battery.",
            "• Silent: the least power, the coolest and the quietest.\n"
            "• Performance: the middle.\n"
            "• Turbo: the most power. On battery it drains the battery fastest. In a game that already reaches its "
            "frame cap it buys nothing.\n"
            "• Windows: back to Windows' own Balanced power plan. Windows' power mode stays as you chose it.",
            "The A button sets the mode with the focus. Its power plan and Windows' power mode change at once, and "
            "the helper sets its watt limits. The letter in the header, before the battery (S, P, T or W), is read "
            "from the plan and the power mode.",
            "Watt limits: only an administrator may write the watts, so a small helper does. The A button on "
            "Install installs it once, with Windows' administrator prompt. It also sets the mode you picked here "
            "again, after Armoury Crate has set its own:\n"
            "• a few seconds after you plug the charger in or out\n"
            "• after a restart, once you sign in\n"
            "The A button on Installed removes it, with the same prompt. Uninstalling the suite removes it too. "
            "Without it, a mode set here leaves the watts as Armoury Crate set them.",
            "Command Center keeps its own record of the mode, so it may show another mode after a change here.",
            "The buttons at the bottom: A sets the mode with the focus, or installs or removes the helper. Menu (☰) "
            "shows this. B goes back to Settings. View (⧉) exits the portal."])

    def fill(self, charger: bool, rows: Sequence[tuple[str, str, bool]], status: Status, helper: str = "") -> None:
        """*charger*: the device is on it, else on its battery; *rows*: (letter, watts, active) per mode;
        *status*: the last outcome; *helper*: the Watt limits row's state (Install, Installed), "" to hide it."""
        self.helper.setVisible(bool(helper))
        if helper:
            self.helper.set_text(f"Watt limits: {helper}")
        self.source.setText("On the charger" if charger else "On battery")
        self.power.set(glyphs.plug if charger else glyphs.battery, DIM)
        self.active = next((letter for letter, _, active in rows if active), "")
        for letter, watts, active in rows:
            self.rows[letter].set_text(f"{BY_LETTER[letter].name}: {watts}")
            self.marks[letter].setVisible(active)
        self.status.put(status)


__all__ = ["AppPane", "DetailsPane", "LaunchButton", "ModePane", "PlacePane", "SuitePane", "UpdateBanner"]
