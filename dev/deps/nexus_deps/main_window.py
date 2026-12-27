# SPDX-License-Identifier: GPL-3.0-or-later
"""The window: a row for everything the suite needs or pins, with a symbol for its state, its version, a button when
something can be done and an Info with all the words. On the left this PC, the emulators and the pins, on the right the
Python packages and the programs. In Nexus's design (create_app(theme=NEXUS))."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from bc250_core import glyphs
from bc250_core.theme import header_font
from bc250_core.updates import UpdateChecker
from bc250_core.widgets import InfoButton, accent
from nexus_shared.checkout import header as nexus_header
from nexus_shared.widgets import RefreshButton
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from . import APP_NAME, CATALOG, CHECKOUT, INFO, LOGO_PATH, __version__
from .dependencies import (
    App,
    CheckResult,
    Dependency,
    DependencyCatalogError,
    DependencyStatus,
    ExternalTool,
    ToolStatus,
    check_all,
    compare,
    load_catalog,
    tool_need,
)
from .fix_dialog import ConfirmDialog, FixDialog
from .fixes import Plan, Step, cap_step, plan as fix_plan
from .jobs import safely
from .pins import read as read_pins
from .symbols import Count, Symbol, SymbolButton, pin
from .system import Source, read_sources, steps as system_steps
from .upstreams import read as read_upstreams
from .words import _app_name, about_text, needs_update_text, package_text, source_text, tool_text

ABOUT = ("<p>What the suite's apps need on this PC, what is missing or outdated, and a fix for it.</p>"
         "<p><b>Check</b>: in order. <b>Arrow up</b>: something newer is out. <b>Warning</b>: missing, broken or with a known "
         "vulnerability. <b>Line</b>: not here, and not needed. <b>Network</b>: it could not be checked.</p>"
         "<p>The <b>tools</b> symbol fixes what is missing and updates this PC, after a question with every command. The "
         "<b>arrow</b> on a row updates that row alone. The <b>pin</b> puts a newer version into this checkout, for the "
         "next release of the app. The <b>i</b> on a row has everything else.</p>"
         "<p>The versions come from winget, rustup, pip, PyPI, GitHub and ffmpeg.org, the vulnerabilities from OSV.dev.</p>")


def _catalog(dependencies: list[Dependency]) -> list[Dependency]:
    """The packages as the checkout has them now: Move cap changes the requirements. The ones read at the start when
    they cannot be read."""
    try:
        return load_catalog(CATALOG)
    except DependencyCatalogError:
        return dependencies


def read_system() -> tuple[Source, ...]:
    """The machine's updates, the emulators and the pins, asked at the same time."""
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(job) for job in (read_sources, read_upstreams, read_pins)]
        return tuple(source for job in jobs for source in job.result())


class Row(QFrame):
    """One line: the state, the name, the version, what can be done, and Info."""

    def __init__(self, name: str, about: str, run: Callable[[Step], None]) -> None:
        super().__init__()
        self.name, self.kind = name, "wait"
        self.step: Step | None = None
        self.move: Step | None = None
        self.setObjectName("row")
        self.setStyleSheet("QFrame#row { border:1px solid palette(mid); border-radius:8px; }")
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 6, 10, 6)
        row.setSpacing(10)
        self.state = Symbol(glyphs.clock)
        self.state.show_state("wait", "Not checked yet")
        title = QLabel(name)
        title.setStyleSheet("font-weight:700;")
        self.version = QLabel("")
        self.version.setTextFormat(Qt.TextFormat.PlainText)
        self.step_button = SymbolButton(glyphs.up)
        self.step_button.clicked.connect(lambda: self.step and run(self.step))
        self.move_button = SymbolButton(pin)
        self.move_button.clicked.connect(lambda: self.move and run(self.move))
        self.info = InfoButton(about, f"About {name}")
        self.info.setAccessibleName(f"About {name}")
        for widget in (self.state, title):
            row.addWidget(widget)
        row.addStretch(1)
        for widget in (self.version, self.step_button, self.move_button, self.info):
            row.addWidget(widget)
        self.offer(None, None)

    def offer(self, step: Step | None, move: Step | None) -> None:
        """The row's buttons: Update, and Move pin or Move cap."""
        self.step, self.move = step, move
        self.step_button.setVisible(step is not None)
        self.step_button.say(f"Update {self.name}")
        self.move_button.setVisible(move is not None)
        self.move_button.say(f"Put the newer version of {self.name} into this checkout")

    def show_state(self, state: str, meaning: str, version: str, about: str) -> None:
        self.kind = state
        self.state.show_state(state, meaning)
        self.version.setText(version)
        self.info.set_text(about)


def package_state(result: DependencyStatus, apps: dict[str, App]) -> tuple[str, str, str]:
    """A package's state, what it means and the version beside the name."""
    versions = [env.version for env in result.environments if env.version]
    oldest = versions[0] if versions else ""
    for version in versions:
        oldest = version if compare(version, oldest) < 0 else oldest
    newer = f"{oldest} → {result.latest}" if oldest and compare(result.latest, oldest) > 0 else oldest
    if not result.needed:
        if result.capped:
            return "update", f"PyPI has {result.latest}, which the apps' cap leaves out", result.latest
        return ("error", result.error, "") if result.error else ("off", "No installed app uses it", result.latest)
    if result.missing:
        return "bad", "Missing", oldest
    if result.needs_update:
        return "bad", needs_update_text(result, apps), newer
    if result.unmet:
        return "bad", "Not the version an app needs", oldest
    if result.vulnerabilities:
        return "bad", "Known vulnerabilities", oldest
    if result.error or result.cve_error:
        return "error", result.error or f"Vulnerabilities: {result.cve_error}", oldest
    if result.update_available:
        return "update", f"PyPI has {result.latest}", newer
    return "ok", "In order", oldest


def tool_state(result: ToolStatus, installed: frozenset[str], apps: dict[str, App]) -> tuple[str, str]:
    """A program's state and what it means."""
    if result.path:
        return "ok", "Found"
    if tool_need(result.tool, installed) == "required":
        users = ", ".join(_app_name(source.owner, apps) for source in result.tool.sources
                          if source.owner in installed and source.need == "required")
        return "bad", f"Missing: {users} needs it"
    return "off", "Not installed. The apps work without it"


def source_state(source: Source) -> tuple[str, str, str]:
    """The state of one of the machine's sources, an emulator or a pin, what it means and what stands beside it."""
    if source.error:
        return "error", source.error, source.detail
    if source.problem:
        return "bad", source.problem, source.detail
    if not source.updates:
        return "ok", "In order", source.detail
    if source.group == "system":
        return "update", f"{len(source.updates)} to update", str(len(source.updates))
    update = source.updates[0]
    return "update", f"{update.latest} is out" if update.latest else "Changed", f"{update.current} → {update.latest}"


class MainWindow(QMainWindow):
    def __init__(self, dependencies: list[Dependency], tools: list[ExternalTool], apps: dict[str, App],
                 check: Callable[[], CheckResult] | None = None,
                 system: Callable[[], tuple[Source, ...]] | None = None, offer_fix: bool = False,
                 ask: Callable[[Plan], Plan | None] | None = None) -> None:
        """*check* and *system* read the packages with the programs, and the rest; *ask* puts Fix's question and returns
        the plan to run, or None for No (tests pass their own). *offer_fix* offers Fix once the first check is done."""
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1120, 760)
        self.apps, self.offer_fix = apps, offer_fix
        self._ask = ask or self._ask_user
        self._system = system or read_system
        self._check = check or (lambda: check_all(_catalog(dependencies), tools, apps, INFO.user_agent))
        self.plan, self.suite_plan = Plan(), Plan()
        self.sources: tuple[Source, ...] = ()
        self.result: CheckResult | None = None
        self.fix_dialog: FixDialog | None = None
        self.worker = UpdateChecker(self)
        self.worker.finished.connect(self._checked)
        self.system_worker = UpdateChecker(self)
        self.system_worker.finished.connect(self._system_read)

        central = QWidget()
        root = QVBoxLayout(central)
        header = nexus_header(LOGO_PATH, APP_NAME, __version__, CHECKOUT)
        self.bad, self.newer = Count("bad"), Count("update")
        header.add_second(self.bad)
        header.add_second(self.newer)
        header.second_row.addStretch(1)
        self.fix_button = SymbolButton(glyphs.tools)
        self.fix_button.clicked.connect(lambda: self.fix())
        self.refresh_button = RefreshButton("Check again")
        self.refresh_button.clicked.connect(self.check_updates)
        for button in (self.fix_button, self.refresh_button, InfoButton(ABOUT, f"What {APP_NAME} does")):
            header.add_action(button)
        root.addLayout(header)

        body = QWidget()
        columns = QHBoxLayout(body)
        columns.setContentsMargins(0, 0, 6, 0)
        columns.setSpacing(16)
        left, right = QVBoxLayout(), QVBoxLayout()
        for column in (left, right):
            column.setSpacing(6)
            columns.addLayout(column, 1)
        self.groups = {group: self._group(left, name, glyph) for group, name, glyph in (
            ("system", "This PC", glyphs.windows), ("emulators", "Emulators", glyphs.controller), ("pins", "Pins", pin))}
        self.system_rows: dict[str, Row] = {}
        packages = self._group(right, "Python packages", glyphs.layers)
        self.package_rows = {item.name: self._row(packages, item.name, about_text(item, apps)) for item in dependencies}
        programs = self._group(right, "Programs", glyphs.apps)
        self.tool_rows = {item.name: self._row(programs, item.name, about_text(item, apps)) for item in tools}
        for column in (left, right):
            column.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(body)
        root.addWidget(scroll, 1)
        self.setCentralWidget(central)
        self._set_plan(Plan())
        self.check_updates()

    def _group(self, column: QVBoxLayout, name: str, glyph: glyphs.Glyph) -> QVBoxLayout:
        """A heading, with the layout its rows go into."""
        line = QHBoxLayout()
        line.setContentsMargins(2, 6, 0, 0)
        line.addWidget(Symbol(glyph, accent(), 20))
        title = QLabel(name)
        title.setStyleSheet(header_font() + "font-size:16px; font-weight:700;")
        line.addWidget(title)
        line.addStretch(1)
        column.addLayout(line)
        rows = QVBoxLayout()
        rows.setSpacing(6)
        column.addLayout(rows)
        return rows

    def _row(self, rows: QVBoxLayout, name: str, about: str) -> Row:
        row = Row(name, about, self.run_step)
        rows.addWidget(row)
        return row

    # --- The check ---------------------------------------------------------------------------------------------

    @property
    def checking(self) -> bool:
        return self.worker.running or self.system_worker.running

    def check_updates(self) -> None:
        self.refresh_button.setEnabled(False)
        for count in (self.bad, self.newer):
            count.symbol.show_state("wait", "Checking")
            count.number.setText("")
        if not self.system_worker.running:
            self.system_worker.start(safely(self._system))
        if not self.worker.running:
            self.worker.start(safely(self._check))

    def _check_done(self) -> None:
        """Once both are read: the counts, Refresh again, and --fix's question."""
        if self.checking:
            return
        self.refresh_button.setEnabled(True)
        rows = [*self.system_rows.values(), *self.package_rows.values(), *self.tool_rows.values()]
        self.bad.show_names([row.name for row in rows if row.kind == "bad"], "Nothing is missing or broken")
        self.newer.show_names([row.name for row in rows if row.kind == "update"], "Nothing newer")
        if self.offer_fix:
            self.offer_fix = False                  # once: the notification's click
            if self.plan:
                self.fix()

    def _system_read(self, result: object) -> None:
        good = isinstance(result, tuple) and all(isinstance(item, Source) for item in result)
        self.sources = result if good else (Source("system", "This PC", error="The updates could not be read."),)
        for row in self.system_rows.values():
            row.setParent(None)
            row.deleteLater()
        self.system_rows = {}
        for source in self.sources:
            row = self._row(self.groups[source.group], source.name, "")
            row.show_state(*source_state(source), source_text(source))
            row.offer(None if source.error else source.step, None if source.error else source.move)
            self.system_rows[source.key] = row
        self._update_plan()
        self._check_done()

    def _checked(self, result: object) -> None:
        self.result = result if isinstance(result, CheckResult) else None
        self.suite_plan = fix_plan(self.result) if self.result else Plan()
        if self.result is None:
            for row in (*self.package_rows.values(), *self.tool_rows.values()):
                row.show_state("error", "The check failed", "", row.info.text_)
        else:
            for item in self.result.packages:
                if (row := self.package_rows.get(item.dependency.name)) is not None:
                    row.show_state(*package_state(item, self.apps), package_text(item, self.result.installed, self.apps))
                    row.offer(None, cap_step(item, lambda owner: _app_name(owner, self.apps)))
            for item in self.result.tools:
                if (row := self.tool_rows.get(item.tool.name)) is not None:
                    row.show_state(*tool_state(item, self.result.installed, self.apps), item.version,
                                   tool_text(item.tool, item.path, self.result.installed, self.apps))
        self._update_plan()
        self._check_done()

    # --- Fix ---------------------------------------------------------------------------------------------------

    def _update_plan(self) -> None:
        """Fix's plan: the packages' and programs' steps, then this PC's updates."""
        self._set_plan(Plan(self.suite_plan.steps + system_steps(self.sources), self.suite_plan.manual))

    def _set_plan(self, plan: Plan) -> None:
        self.plan = plan
        self.fix_button.setEnabled(bool(plan) and not self.fixing)
        if plan:
            self.fix_button.say("Fix: " + "; ".join(step.title for step in plan.steps))
        elif plan.manual:
            self.fix_button.say(f"Nothing Fix can install. By hand: {', '.join(plan.manual)}")
        else:
            self.fix_button.say("Nothing to fix")

    @property
    def fixing(self) -> bool:
        return self.fix_dialog is not None and self.fix_dialog.isVisible()

    def _ask_user(self, plan: Plan) -> Plan | None:
        dialog = ConfirmDialog(plan, self)
        return dialog.chosen() if dialog.exec() == QDialog.DialogCode.Accepted else None

    def run_step(self, step: Step) -> None:
        """A row's button: that step alone, asked and run as Fix does."""
        self.fix(Plan((step,)))

    def fix(self, plan: Plan | None = None) -> None:
        """Ask with every command listed, run them in a dialog, and check again as soon as they end, while the dialog
        still shows their output. *plan*: one row's step."""
        plan = plan or self.plan
        if not plan or self.fixing:
            return
        plan = self._ask(plan)
        if not plan:
            return
        self.fix_button.setEnabled(False)
        self.fix_dialog = FixDialog(plan, self)
        self.fix_dialog.ended.connect(self.check_updates)
        self.fix_dialog.finished.connect(lambda _code: self._set_plan(self.plan))     # Fix is back
        self.fix_dialog.open()
        self.fix_dialog.start()
