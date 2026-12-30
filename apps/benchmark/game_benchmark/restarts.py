# SPDX-License-Identifier: GPL-3.0-or-later
"""Why the handheld restarted during a series: what Windows logged about it, in a file beside the series. Windows' own words
are in its language, so only the numbers and the values of an event are read. It is asked with one PowerShell query that
returns JSON, off the window's thread, and needs no administrator."""

from __future__ import annotations

import json
import re
import subprocess
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal

from bc250_core import applog
from bc250_core.platform import NO_WINDOW, powershell_argv

from .history import Series

EVENTS = {"Microsoft-Windows-Kernel-Power": (41, 524), "Microsoft-Windows-WER-SystemErrorReporting": (1001,), "User32": (1074,),
          "EventLog": (6008,), "Display": (4101,), "Microsoft-Windows-WHEA-Logger": (1, 18, 19, 20, 46, 47)}
MOST, WAIT = 50, 60                     # events, and s for the answer
BEFORE = 60                             # s before the last step of the series: what led to the restart
NOTHING = "Windows logged no crash, no driver reset and no error of the hardware."
UNREAD = "Windows' System log could not be read."
_PROGRAM = re.compile(r"([^\\/]+\.exe)\b", re.IGNORECASE)


def query(since: float) -> str:
    moment = datetime.fromtimestamp(since, UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    which = " or ".join(f"(Provider[@Name='{name}'] and ({' or '.join(f'EventID={number}' for number in numbers)}))"
                        for name, numbers in EVENTS.items())
    return (f"""$ErrorActionPreference = 'Stop'
try {{ $found = @(Get-WinEvent -LogName System -MaxEvents {MOST} -Oldest -FilterXPath "*[System[({which}) and TimeCreated[@SystemTime>='{moment}']]]") }}
catch {{ if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') {{ $found = @() }} else {{ exit 1 }} }}
ConvertTo-Json -Compress -Depth 4 -InputObject @($found | ForEach-Object {{ @{{ time = ([DateTimeOffset]$_.TimeCreated).ToUnixTimeSeconds()
provider = $_.ProviderName; id = $_.Id; values = @($_.Properties | Select-Object -First 8 | ForEach-Object {{ "$($_.Value)" }}) }} }})""")


def ask(since: float) -> str:
    done = subprocess.run(powershell_argv(query(since)), capture_output=True, text=True, timeout=WAIT, creationflags=NO_WINDOW)
    if done.returncode:
        raise OSError(done.returncode, "Get-WinEvent")
    return done.stdout


def _number(values: list[str], place: int) -> int:
    try:
        return int(values[place], 0)
    except (IndexError, ValueError):
        return 0


def words(provider: str, number: int, values: list[str]) -> str:
    """What an event says, in our words."""
    if provider == "User32":
        program = _PROGRAM.search(values[0]) if values else None
        return "The handheld was restarted or switched off" + (f" by {program[1]}" if program else "")
    if provider == "Microsoft-Windows-WER-SystemErrorReporting":
        code = re.match(r"0x([0-9a-f]+)", values[0].strip(), re.IGNORECASE) if values else None
        return f"Blue screen 0x{int(code[1], 16):X}" if code else "Blue screen"
    if number == 524:
        return f"The battery was at {_number(values, 2)} %"
    if number == 41:
        # BugcheckCode, its four values, SleepInProgress and PowerButtonTimestamp
        why = (f", after blue screen 0x{_number(values, 0):X}" if _number(values, 0) else ", the power button was held"
               if _number(values, 6) else ", while it went to sleep or woke" if _number(values, 5) else "")
        return f"Windows stopped without a normal shutdown{why}"
    return {"EventLog": "The shutdown before was not expected", "Display": "The graphics driver did not answer and started again"}.get(
        provider, "The hardware reported an error")


def lines(answer: str) -> list[str]:
    """Each event of the *answer* as a line, the oldest first."""
    found = json.loads(answer or "[]")
    return [f"{datetime.fromtimestamp(event['time']):%d-%m-%Y %H:%M:%S}  {words(event['provider'], event['id'], event['values'] or [])}  "
            f"({event['provider'].removeprefix('Microsoft-Windows-')} {event['id']})" for event in found]


def write(folder: Path, series: Series, since: float, asked: Callable[[float], str] = ask) -> list[str]:
    """The file about this restart, <series>-restart-<date>.txt, which goes when the series is deleted. Gives its lines."""
    try:
        found = lines(asked(since - BEFORE)) or [NOTHING]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
        applog.once(f"The events around the restart could not be read: {type(error).__name__}: {error}")
        found = [UNREAD]
    try:
        (folder / f"{series.id}-restart-{time.strftime('%Y-%m-%d_%H.%M.%S')}.txt").write_text("\n".join(found) + "\n", encoding="utf-8")
    except OSError as error:
        applog.once(f"The file about the restart was not written: {error}")
    return found


def read(folder: Path, series: Series) -> list[str]:
    """The lines about each restart of the series."""
    found = []
    for file in sorted(folder.glob(f"{series.id}-restart-*.txt")):
        try:
            found += [line for line in file.read_text(encoding="utf-8").splitlines() if line]
        except (OSError, UnicodeDecodeError):
            continue
    return found


class Reader(QObject):
    """write() on a thread of its own; done(lines) on the window's."""

    done = pyqtSignal(list)

    def start(self, folder: Path, series: Series, since: float, threaded: bool = True,
              asked: Callable[[float], str] = ask) -> None:
        def work() -> None:
            found = write(folder, series, since, asked)
            try:
                self.done.emit(found)
            except RuntimeError:                        # the window is gone
                pass
        if threaded:
            threading.Thread(target=work, name="restart", daemon=True).start()
        else:
            work()
