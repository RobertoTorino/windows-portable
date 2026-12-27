# SPDX-License-Identifier: GPL-3.0-or-later
"""Fix's question, with every command it would run, and the window that runs them. Here the words stay: nobody says yes
to a symbol."""

from __future__ import annotations

from html import escape

from bc250_core.text import window_title
from bc250_core.theme import GREEN, RED
from bc250_core.widgets import Terminal
from PyQt6.QtCore import QProcess, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .fixes import Plan, Step


def _command(step: Step) -> str:
    """A step's command; one with packages names them in the checkboxes below the question instead."""
    if step.packages:
        base = step.command[:len(step.command) - len(step.packages)]
        return f"<code>{escape(' '.join(base))}</code> with the packages checked below"
    return f"<code>{escape(' '.join(step.command))}</code>"


def confirm_text(plan: Plan) -> str:
    """The question before anything runs: each step with its command."""
    rows = "".join(f"<li><b>{escape(step.title)}</b><br>{_command(step)}</li>" for step in plan.steps)
    text = f"<p>Run these commands, one after the other?</p><ul>{rows}</ul>"
    if plan.manual:
        text += f"<p>Not by Fix: {escape(', '.join(plan.manual))}. The app's chapter in the wiki says how to install them.</p>"
    return text


class ConfirmDialog(QDialog):
    """Fix's question (confirm_text) with a checkbox per package of a step that has them, all checked:
    only what stays checked is installed or updated. An All box per step checks or clears its
    packages; Yes is off when nothing is left to run."""

    LIST_HEIGHT = 240                       # the packages scroll beyond this

    def __init__(self, plan: Plan, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(window_title("Fix"))
        self.resize(640, 0)
        self.plan = plan
        self.boxes: dict[int, list[QCheckBox]] = {}
        self.all_boxes: dict[int, QCheckBox] = {}
        layout = QVBoxLayout(self)
        text = QLabel(confirm_text(plan))
        text.setWordWrap(True)
        text.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(text)
        for index, step in enumerate(plan.steps):
            if not step.packages:
                continue
            every = QCheckBox(f"All of {step.title}")
            every.setChecked(True)
            every.clicked.connect(lambda _checked=False, i=index: self._set_all(i))
            layout.addWidget(every)
            self.all_boxes[index] = every
            inner = QWidget()
            rows = QVBoxLayout(inner)
            rows.setContentsMargins(20, 0, 0, 0)
            self.boxes[index] = []
            for name in step.packages:
                box = QCheckBox(name)
                box.setChecked(True)
                box.toggled.connect(lambda _checked=False, i=index: self._changed(i))
                rows.addWidget(box)
                self.boxes[index].append(box)
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setWidget(inner)
            scroll.setFixedHeight(min(self.LIST_HEIGHT, inner.sizeHint().height()))
            layout.addWidget(scroll)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No)
        self.buttons.button(QDialogButtonBox.StandardButton.No).setDefault(True)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

    def _set_all(self, index: int) -> None:
        """All: checks every package of the step, or clears them when every one was checked already."""
        check = not all(box.isChecked() for box in self.boxes[index])
        for box in self.boxes[index]:
            box.setChecked(check)
        self._changed(index)

    def _changed(self, index: int) -> None:
        checked = sum(box.isChecked() for box in self.boxes[index])
        state = (Qt.CheckState.Checked if checked == len(self.boxes[index]) else
                 Qt.CheckState.Unchecked if not checked else Qt.CheckState.PartiallyChecked)
        self.all_boxes[index].setCheckState(state)
        self.buttons.button(QDialogButtonBox.StandardButton.Yes).setEnabled(bool(self.chosen()))

    def chosen(self) -> Plan:
        """The plan with the checked packages alone."""
        return self.plan.chosen({index: tuple(box.text() for box in boxes if box.isChecked())
                                 for index, boxes in self.boxes.items()})


class FixDialog(QDialog):
    """Runs the steps of a Plan one after the other with QProcess and shows their output; it stops at the first
    step that fails. Closing it while a step runs stops that step. ended: the steps are over, done or not."""

    ended = pyqtSignal()

    def __init__(self, plan: Plan, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(window_title("Fix"))
        self.resize(760, 460)
        self.plan = plan
        self.steps = list(plan.steps)
        self.done: list[Step] = []
        self.failed: Step | None = None
        self.output = ""
        layout = QVBoxLayout(self)
        self.status = QLabel("Starting…")
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(self.status)
        self.terminal = Terminal()
        layout.addWidget(self.terminal, 1)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        self.buttons.rejected.connect(self.reject)
        self.buttons.setEnabled(False)
        layout.addWidget(self.buttons)
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self._read)
        self.process.finished.connect(self._finished)
        self.process.errorOccurred.connect(self._error)
        self.current: Step | None = None

    def start(self) -> None:
        self._next()

    @property
    def running(self) -> bool:
        return self.current is not None

    def _append(self, text: str) -> None:
        self.output += text
        self.terminal.set_text(self.output)

    def _next(self) -> None:
        if not self.steps:
            self._end()
            return
        self.current = self.steps.pop(0)
        self.status.setText(f"<b>{escape(self.current.title)}</b>…")
        self._append(f"$ {' '.join(self.current.command)}\n")
        self.process.start(self.current.command[0], list(self.current.command[1:]))

    def _read(self) -> None:
        self._append(bytes(self.process.readAllStandardOutput()).decode(errors="replace"))

    def _finished(self, code: int, _status: QProcess.ExitStatus) -> None:
        step, self.current = self.current, None
        if step is None:
            return
        if code == 0:
            self.done.append(step)
            self._next()
        else:
            self.failed = step
            self._append(f"\n{step.command[0]} ended with {code}.\n")
            self._end()

    def _error(self, error: QProcess.ProcessError) -> None:
        if error == QProcess.ProcessError.FailedToStart and self.current is not None:
            step, self.current = self.current, None
            self.failed = step
            self._append(f"{step.command[0]} could not be started.\n")
            self._end()

    def _end(self) -> None:
        self.buttons.setEnabled(True)
        if self.failed:
            text = f"<span style='color:{RED}; font-weight:700;'>{escape(self.failed.title)} failed</span>; see below."
        else:
            text = f"<span style='color:{GREEN}; font-weight:700;'>Done.</span>"
        self.status.setText(text)
        self.ended.emit()

    def reject(self) -> None:
        if self.running:
            self.steps.clear()
            self.process.kill()
            self.process.waitForFinished(3000)
        super().reject()
