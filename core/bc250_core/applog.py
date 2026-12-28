# SPDX-License-Identifier: GPL-3.0-or-later
"""A log file per app (owner, 24-10-2026): ~/.local/share/<app id>/<app id>.log, one line per thing the app says or
does, with the time, and every uncaught error with its traceback. The file turns over at 1 MB, with three older
ones kept, so it never grows past a few MB. An app calls setup() once at start and action(), result() or change()
wherever it logs. The log is what happened in words, not a debug trace.

A line (owner, 27-12-2026, as in bc250-windows): 27-12-2026 20:47:12.345 Logwatch | INFO | Game Loader | ACTION | Play: Ico
Logwatch finds it by those tags. The kinds: START and END of the app, ACTION what the user did, RESULT what came of it,
CHANGE a setting that is different now. A line logged without a kind is a RESULT. core's exec_app() writes END and
switches on what no app has to ask for: Qt's own warnings, and a crash of Python, Qt or another DLL.

The levels (owner, 27-12-2026): CRITICAL the app stopped by itself; ERROR an error no code caught, or an action that
failed; WARNING something the app went around; INFO what it did.

Personal data stays out of it as it stays out of everything else the suite writes: an app logs what it did, not
passwords, keys, account details or what the user typed in a search.

An app of a suite with a folder of its own (the Windows Portable Suite) names it, and its log goes there:
%LOCALAPPDATA%\\windows-portable-suite\\<app id>\\<app id>.log (platform.suite_data())."""

from __future__ import annotations

import atexit
import faulthandler
import logging
import os
import sys
import threading
import time
from collections.abc import Callable
from logging.handlers import RotatingFileHandler
from pathlib import Path

from . import appinfo
from .platform import data_home, private as private_text, suite_data

MAX_BYTES = 1_000_000
KEPT = 3
REPEAT_S = 60                           # the same warning or error within this time is counted, not written
DATE = "%d-%m-%Y %H:%M:%S"
TAG = "Logwatch"
START, ACTION, RESULT, CHANGE, END = KINDS = ("START", "ACTION", "RESULT", "CHANGE", "END")
_app = ""                               # the app core's own lines go to: the first that called setup()
_watched = ""                           # the app begin() watches for crashes
_told: set[str] = set()                 # what once() wrote


def log_file(app_id: str, suite: str = "") -> Path:
    """The app's log: in its *suite*'s folder when it names one, else ~/.local/share/<app id>/."""
    return (suite_data(suite) if suite else data_home()) / app_id / f"{app_id}.log"


def name_of(app_id: str) -> str:
    """The app's name in its lines: the running app's own, else made from its id (windows-portable-ssd: Ssd)."""
    info = appinfo.current()
    if info is not None and info.app_id == app_id:
        return info.name
    return " ".join(part.capitalize() for part in app_id.removeprefix("windows-portable-").split("-"))


def logger(app_id: str) -> logging.Logger:
    return logging.getLogger(app_id)


class _Line(logging.Formatter):
    """A line with its tags. *private*: the user's folders written as %LOCALAPPDATA%, %APPDATA%, %USERPROFILE% (~ on
    Linux), so no user name is in a log (platform.private)."""

    def __init__(self, private: bool) -> None:
        super().__init__()
        self.private = private

    def format(self, record: logging.LogRecord) -> str:
        time_of = f"{time.strftime(DATE, time.localtime(record.created))}.{int(record.msecs):03d}"
        name, info = name_of(record.name), appinfo.current()
        started = info is not None and record.getMessage() == f"{info.name} {info.version} started."  # each app's first line
        kind = getattr(record, "kind", START if started else RESULT)
        line = f"{time_of} {TAG} | {record.levelname} | {name} | {kind} | {super().format(record)}"
        return private_text(line) if self.private else line


class LogFile(RotatingFileHandler):
    """The log's file. A warning or an error that comes again and again is written once a minute, with a count, so one
    that repeats sixty times a second does not push everything else out of the file."""

    def __init__(self, path: Path, max_bytes: int = MAX_BYTES) -> None:
        self._last: tuple | None = None
        self._since = 0.0
        self._times = 0
        super().__init__(path, maxBytes=max_bytes, backupCount=KEPT, encoding="utf-8")

    def emit(self, record: logging.LogRecord) -> None:
        error = record.exc_info[1] if record.exc_info else None
        key = (record.levelno, record.getMessage(), type(error), str(error), record.name, getattr(record, "kind", RESULT))
        if record.levelno >= logging.WARNING and key == self._last and record.created - self._since < REPEAT_S:
            self._times += 1
            return
        self._count()
        self._last, self._since = key, record.created
        super().emit(record)

    def doRollover(self) -> None:  # noqa: N802 (logging's name)
        """A full file moves aside only when no other program of the app has it open: Windows refuses that. It then
        grows on until the next line that can. Without this look first, logging would push the older files out one by
        one and lose the line."""
        if self.stream is not None:
            self.stream.close()
            self.stream = None  # type: ignore[assignment]
        aside = f"{self.baseFilename}.full"
        try:
            os.replace(self.baseFilename, aside)
        except OSError:
            self.stream = self._open()
            return
        super().doRollover()
        try:
            os.replace(aside, f"{self.baseFilename}.1")
        except OSError:
            pass                            # it is written over at the next full file

    def _count(self) -> None:
        times, self._times = self._times, 0
        if times and self._last is not None:
            level, *_, name, kind = self._last
            again = logging.LogRecord(name, level, "", 0, f"The line above came {times} more times.", (), None)
            again.kind = kind
            super().emit(again)

    def close(self) -> None:
        with self.lock:
            self._count()
        super().close()


def setup(app_id: str, path: Path | None = None, suite: str = "", private: bool = False) -> Path:
    """The app's log, in *path* (its own file, log_file(app_id, suite), when not given): every record of
    logger(app_id) goes there, and every error no code caught, in the main thread, in another thread or in a __del__,
    before Python reports it. A second call changes nothing. Returns the file; when it cannot be made, the log goes to
    stderr and the file is still what is returned. *private*: the user's folders masked in every line (owner,
    29-10-2026: no user name in a log)."""
    global _app
    path = path or log_file(app_id, suite)
    log = logger(app_id)
    _app = _app or app_id
    if log.handlers:
        return path
    log.setLevel(logging.INFO)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handler: logging.Handler = LogFile(path)
    except OSError:
        handler = logging.StreamHandler()
    handler.setFormatter(_Line(private))
    log.addHandler(handler)
    _hook(log)
    return path


def _hook(log: logging.Logger) -> None:
    previous, in_thread, dropped = sys.excepthook, threading.excepthook, sys.unraisablehook

    def excepthook(kind, error, trace) -> None:
        if not issubclass(kind, KeyboardInterrupt):
            log.error("Uncaught error", exc_info=(kind, error, trace))
        previous(kind, error, trace)

    def thread_hook(args) -> None:
        if args.exc_type is not SystemExit:
            name = args.thread.name if args.thread is not None else "a thread"
            log.error("Uncaught error in %s", name, exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
        in_thread(args)

    def unraisable(args) -> None:
        log.error("Uncaught error while Python cleaned up", exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
        dropped(args)
    sys.excepthook, threading.excepthook, sys.unraisablehook = excepthook, thread_hook, unraisable


def begin() -> None:
    """From core's exec_app(), for the app whose log is on: Qt's own warnings, and a crash of Python, Qt or another DLL.
    Such a crash leaves no time to log: its place goes to a file of its own, which the next start puts in the log."""
    global _watched
    info = appinfo.current()
    if _watched or not _app or info is None or info.app_id != _app:
        return
    handler = next((h for h in logger(_app).handlers if isinstance(h, logging.FileHandler)), None)
    if handler is None:
        return
    _watched = _app
    _crashes(Path(handler.baseFilename).parent, logger(_app))
    _qt(logger(_app))


def end() -> None:
    """The last line, from core's exec_app(): a log without it ended by itself."""
    global _watched
    if _watched:
        logger(_watched).info("Closed.", extra={"kind": END})
        _watched = ""


def _write(level: int, kind: str, text: str) -> None:
    """Into the log of the app that runs. Without one, in a test or a tool, nothing is written."""
    log = logger(_app) if _app else None
    if log is not None and log.handlers:
        log.log(level, "%s", text, extra={"kind": kind})


def action(text: str) -> None:
    """What the user did: Play: Far Cry 6."""
    _write(logging.INFO, ACTION, text)


def result(text: str, level: int = logging.INFO) -> None:
    """What came of it. *level* ERROR when it failed, WARNING when the app went around something."""
    _write(level, RESULT, text)


def change(text: str) -> None:
    """A setting that is different now: Start at login: on."""
    _write(logging.INFO, CHANGE, text)


def once(text: str) -> None:
    """A WARNING that is written one time while the app runs, for what fails at every look: a sensor, a folder."""
    if _app and text not in _told:
        _told.add(text)
        _write(logging.WARNING, RESULT, text)


def unreadable(path: object, error: Exception) -> None:
    """A file or a folder that is there and cannot be read, or whose contents are damaged, once. One that is not there is
    no news."""
    if not isinstance(error, (FileNotFoundError, NotADirectoryError)):
        once(f"{path} could not be read: {getattr(error, 'strerror', None) or error}.")


def _crashes(folder: Path, log: logging.Logger) -> None:
    for old in sorted(folder.glob("crash-*.log")):
        try:
            text = old.read_text(encoding="utf-8", errors="replace").strip()
            when = time.strftime(DATE, time.localtime(old.stat().st_mtime))
            old.unlink()                    # Windows refuses it while the app that made it still runs
        except OSError:
            continue
        if text:
            log.critical("The app stopped by itself on %s:\n%s", when, text)
    if faulthandler.is_enabled():           # a test run has its own
        return
    mine = folder / f"crash-{os.getpid()}.log"
    try:
        stream = open(mine, "w", encoding="utf-8")  # noqa: SIM115 (open while the app runs)
    except OSError:
        return
    faulthandler.enable(stream)

    def gone() -> None:
        faulthandler.disable()
        stream.close()
        mine.unlink(missing_ok=True)
    atexit.register(gone)


def _qt(log: logging.Logger) -> None:
    from PyQt6.QtCore import QtMsgType, qInstallMessageHandler
    levels = {QtMsgType.QtWarningMsg: logging.WARNING, QtMsgType.QtCriticalMsg: logging.ERROR,
              QtMsgType.QtFatalMsg: logging.CRITICAL}

    def message(kind, _context, text: str) -> None:
        if kind in levels:
            log.log(levels[kind], "Qt: %s", text)
        if sys.stderr is not None:          # none in an app without a terminal
            print(text, file=sys.stderr)
    previous = qInstallMessageHandler(message)
    if previous is not None:                # a test run's own
        qInstallMessageHandler(previous)


def tail(path: Path, lines: int = 200) -> str:
    """The last *lines* of the log, "" when there is none yet."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return "\n".join(text.rstrip("\n").split("\n")[-lines:]) if text.strip() else ""
