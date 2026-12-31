# SPDX-License-Identifier: GPL-3.0-or-later
"""The panes beside the cards: Games, Run, Results and Compare. They show names, numbers and symbols; the words are behind
Info."""

from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QWidget

from bc250_core import glyphs
from bc250_core.lists import ListPane
from bc250_core.portable import AMBER, BODY, DIM, DOT, TEXT, InfoPill, Pane, PaneStatus, Symbol, Words, font, px, text_label

from . import APP_NAME, measures
from .handheld import MODE, NONE, POWER, SCREEN, UPDATE
from .history import CLOSED, DONE, HUNG, NUMBERS, PER_WATT, REFUSED, RUNNING, WAITING, Run, Series, differences, number
from .report import drawn, ran_on, verdict, when

GAMES_INFO = (
    "The games that Benchmark can run by itself. A starts a series, which is the game's own benchmark, six times in a row. The first "
    "run warms the game and the handheld up and does not count. The result is the average of the other five.\n\n"
    "3DMark Steel Nomad and Geekbench 7 are tests of the graphics. They run in the same way, and give a score and no frame "
    "rate. Geekbench puts every score on geekbench.com, where everyone can see it.\n\n"
    "• A check: the game is installed. Behind it is where it comes from.\n"
    "• An arrow into a tray: the game is not installed. Install it, and start it once yourself.\n"
    "• A triangle: a series that stopped, with its runs that count. A goes on with it.\n\n"
    "Benchmark writes the same settings into a game each time: 1920 x 1080, High, no VSync and no upscaling. Your own "
    "graphics settings of that game are not put back.\n\n"
    "Choose the mode in Armoury Crate or in the portal first, and do not touch the handheld during the series. A game takes 20 "
    "to 35 minutes, and a test 10 to 20.")
RUN_INFO = (
    "The series that runs, or the last one. Each row is a run that counts:\n"
    "• FPS: the average frame rate.\n"
    "• Score: what a test gives, in points. More is faster.\n"
    "• 1%: the frame rate of the slowest 1% of the frames. It says how smooth the game is. Far Cry 6 does not give it.\n"
    "• W: the power that the whole chip draws. Only with AMD's driver.\n"
    "• °C: the temperature of the GPU.\n\n"
    "The first run warms up and does not count, so it has no row. An amber triangle is a run that goes on, and a red cross one that failed.\n\n"
    "During a series, A stops it after the run that goes on, or ends the game at once. When you hear a warning sound every 10 "
    "seconds, a run did not start by itself, and this page says what to press in the game. The sound stops when you press a button.")
RESULTS_INFO = (
    "Every series, the newest first, with the average of its runs that count, the mode and the power.\n\n"
    "X chooses a series for Compare, and lets it go again. A shows all of it, and can delete it. When the handheld restarted "
    "during a series, A also shows what Windows logged about that.")
COMPARE_INFO = (
    "Two series beside each other. Choose them on Results with X. Without a choice, these are the two newest ones of the same "
    "game.\n\n"
    "• The bars are the averages of the runs that count.\n"
    "• The percentage is how much the second one differs from the first. ≈ means that the runs of the two overlap, so the "
    "difference can be chance.\n"
    "• FPS per watt says how much you get out of the battery. A mode with fewer frames can still be the better one.\n\n"
    "Two versions of a test do not always give the same score. The page says so when the two series have another version.\n\n"
    "X keeps or shares the comparison:\n"
    "• Picture: on your Desktop. Explorer opens with it, and can share it.\n"
    "• Copy: the picture on the clipboard, to paste it in a chat.\n"
    "• Web page: on your Desktop, with more numbers.")

STATES = {WAITING: (glyphs.warn, DOT), RUNNING: (glyphs.play, AMBER), DONE: (glyphs.check, AMBER), REFUSED: (glyphs.close, DOT),
          CLOSED: (glyphs.close, DOT), HUNG: (glyphs.close, DOT)}
ROWS = 8                                # runs on the Run pane: a series that went on twice has more than its five


def whole(value: float | None) -> str:
    return NONE if value is None else f"{value:.0f}"


def titled(pane: Pane, title: str, info: str) -> InfoPill:
    row = QHBoxLayout()
    row.addWidget(text_label(title, 24, QFont.Weight.ExtraBold))
    row.addStretch()
    pill = InfoPill(title, info)
    row.addWidget(pill, 0, Qt.AlignmentFlag.AlignTop)
    pane.column.addLayout(row)
    return pill


class RunPane(Pane):
    HEADS = ("FPS", "1%", "W", "°C")

    def __init__(self) -> None:
        super().__init__()
        self.info = titled(self, "Run", RUN_INFO)
        self.game = text_label("", BODY + 3, QFont.Weight.DemiBold)
        self.handheld = Words(self.info)
        self.column.addWidget(self.game)
        self.column.addWidget(self.handheld.short)
        self.column.addSpacing(px(8))
        grid = QGridLayout()
        grid.setHorizontalSpacing(px(18))
        grid.setVerticalSpacing(px(7))
        self.heads: list[QLabel] = []
        for column, head in enumerate(self.HEADS, 2):
            label = text_label(head, BODY, color=DIM)
            self.heads.append(label)
            grid.addWidget(label, 0, column, Qt.AlignmentFlag.AlignRight)
            grid.setColumnStretch(column, 1)
        self.rows: list[tuple[Symbol, list[QLabel]]] = []
        for row in range(1, ROWS + 1):
            symbol = Symbol(22, glyphs.clock, DIM)
            labels = [text_label("", BODY + 3, QFont.Weight.DemiBold) for _ in range(len(self.HEADS) + 1)]
            grid.addWidget(labels[0], row, 0)
            grid.addWidget(symbol, row, 1)
            for column, label in enumerate(labels[1:], 2):
                grid.addWidget(label, row, column, Qt.AlignmentFlag.AlignRight)
            self.rows.append((symbol, labels))
        self.column.addLayout(grid)
        self.column.addStretch()
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)
        self.show_series(None)

    def show_series(self, series: Series | None) -> None:
        self.game.setText(series.game if series else "")
        scored = bool(series and series.scored)
        self.heads[0].setText("Score" if scored else self.HEADS[0])
        self.heads[1].setText("" if scored else self.HEADS[1])
        self.handheld.setText("\n".join(f"{name}: {value}" for name, value in series.handheld.items()) if series else "",
                              series.label if series and series.handheld else "")
        runs = [(place, run) for place, run in zip(series.places(), series.runs) if place][-ROWS:] if series else []
        for (symbol, labels), found in zip(self.rows, [*runs, *[None] * ROWS]):
            if found:
                self._fill(symbol, labels, *found)
            for widget in (symbol, *labels):
                widget.setVisible(found is not None)

    @staticmethod
    def _fill(symbol: Symbol, labels: list[QLabel], place: int, run: Run) -> None:
        glyph, color = STATES.get(run.state, (glyphs.clock, DIM))
        counts = run.counts or run.state != DONE
        symbol.set(glyph, color if counts else DIM)
        scored = "score" in run.stats
        values = (str(place), number(run.stats.get("score"), "score") if scored else number(run.stats.get("avg")),
                  "" if scored else number(run.stats.get("low1")), whole(run.values.get("Chip power")), whole(run.values.get("GPU temp")))
        for label, value in zip(labels, values):
            label.setText(value)
            label.setStyleSheet(f"color: {TEXT if counts else DIM}; background: transparent;")


class Bars(QWidget):
    """Two bars for each number, with the numbers beside them and the difference at the end."""

    LEFT, RIGHT, ROW, BAR = 150, 190, 84, 26

    def __init__(self) -> None:
        super().__init__()
        self.pair: tuple[Series, Series] | None = None
        self.names: list[str] = []
        self.setFixedHeight(px(self.ROW * len(NUMBERS)))

    def show_pair(self, pair: tuple[Series, Series] | None) -> None:
        self.pair = pair
        self.names = [name for name in NUMBERS if pair and all(series.numbers(name) for series in pair)]
        self.setAccessibleDescription("; ".join(
            f"{NUMBERS[name]}: {number(self.pair[0].average(name), name)} and {number(self.pair[1].average(name), name)}" for name in self.names))
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        if not self.pair:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        apart = differences(*self.pair)
        room = self.width() - px(self.LEFT + self.RIGHT)
        frames = max((series.average(name) or 0 for series in self.pair for name in self.names if name not in PER_WATT), default=1)
        middle, left = Qt.AlignmentFlag.AlignVCenter, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        for row, name in enumerate(self.names):
            y = px(self.ROW * row)
            most = frames if name not in PER_WATT else max(series.average(name) for series in self.pair)
            painter.setFont(font(BODY + 1))
            painter.setPen(QColor(DIM))
            painter.drawText(QRectF(0, y, px(self.LEFT), px(self.BAR * 2 + 4)), middle, NUMBERS[name])
            for n, (series, color) in enumerate(zip(self.pair, (DIM, AMBER))):
                value, top = series.average(name), y + n * px(self.BAR + 4)
                wide = max(px(4), room * value / most)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(color))
                painter.drawRoundedRect(QRectF(px(self.LEFT), top, wide, px(self.BAR)), px(4), px(4))
                painter.setPen(QColor(TEXT))
                painter.setFont(font(BODY + 1, QFont.Weight.DemiBold))
                painter.drawText(QRectF(px(self.LEFT) + wide + px(8), top, px(80), px(self.BAR)), left,
                                 number(value, name))
            text = verdict(apart.get(name))
            painter.setPen(QColor(DIM if text == "≈" else AMBER))
            painter.setFont(font(BODY + 5, QFont.Weight.ExtraBold))
            painter.drawText(QRectF(self.width() - px(100), y, px(100), px(self.BAR * 2 + 4)),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, text)


class ComparePane(Pane):
    def __init__(self) -> None:
        super().__init__()
        self.info = titled(self, "Compare", COMPARE_INFO)
        self.game = text_label("", BODY + 3, QFont.Weight.DemiBold)
        self.column.addWidget(self.game)
        self.names: list[QLabel] = []
        for color in (DIM, AMBER):
            row = QHBoxLayout()
            row.setSpacing(px(10))
            symbol = Symbol(18, glyphs.stop, color)
            label = text_label("", BODY + 1, QFont.Weight.DemiBold)
            row.addWidget(symbol)
            row.addWidget(label)
            row.addStretch()
            self.column.addLayout(row)
            self.names.append(label)
        self.column.addSpacing(px(14))
        self.bars = Bars()
        self.column.addWidget(self.bars)
        self.column.addStretch()
        self.status = PaneStatus(self.info)
        self.column.addWidget(self.status)

    def show_pair(self, pair: tuple[Series, Series] | None) -> None:
        self.game.setText(pair[0].game if pair else "")
        for label, series in zip(self.names, pair or (None, None)):
            label.setText(f"{when(series)}   {series.label}" if series else NONE)
        self.bars.show_pair(pair)


WIDE = 1000                              # of the picture, on the grid of 1280 x 720


def picture(pair: tuple[Series, Series]) -> QPixmap:
    """The comparison as a picture that says by itself what it is: the pane without its buttons, and what the two ran on. It
    has no name of you."""
    pane = ComparePane()
    pane.info.hide()
    pane.status.hide()
    pane.setFixedWidth(px(WIDE))
    pane.show_pair(pair)
    pane.bars.setFixedHeight(px(Bars.ROW * len(pane.bars.names)))
    facts = [f"{name} {first}" if first == second else f"{name} {first} and {second}" for name, first, second in ran_on(*pair)
             if name not in (MODE, POWER)]
    for text in ("   ".join(facts), f"{drawn(pair[0])}{APP_NAME} of the Windows Portable Suite"):
        pane.column.addWidget(text_label(text, BODY, color=DIM, wrap=True))
    pane.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    pane.show()                                         # laid out as a window, and never seen
    pane.setFixedHeight(max(pane.sizeHint().height(), pane.heightForWidth(px(WIDE))))
    made = pane.grab()
    pane.close()
    pane.deleteLater()
    return made


def detail(series: Series, restarts: Sequence[str] = ()) -> str:
    """All of a series, for its box: the frame rates, what the handheld did, and what it ran with. *restarts*: what Windows
    logged when the handheld restarted during it."""
    def values(*names: str) -> str:
        return ", ".join(measures.text({name: value}, name) for name in names if (value := series.value(name)) is not None)
    lines = [f"{NUMBERS[name]}: {number(series.average(name), name)}" for name in NUMBERS
             if series.average(name) is not None]
    lines += [f"{name}: {found}" for name, found in (("GPU", values("GPU load", "GPU temp")), ("CPU", values("CPU load", "CPU temp")),
                                                     ("Chip power", values("Chip power")), ("RAM", values("RAM"))) if found]
    return "\n".join([f"{when(series)}   {len(series.counted)} of {series.whole} runs count. {series.outcome}".rstrip(), "", *lines, "",
                      *(f"{name}: {value}" for name, value in series.handheld.items() if name not in (SCREEN, UPDATE)),
                      *(["", "The restart:", *restarts] if restarts else [])])


def list_pane(title: str, info: str, blank: glyphs.Glyph) -> ListPane:
    pane = ListPane(title, info)
    pane.list.set_blank(blank)
    return pane
