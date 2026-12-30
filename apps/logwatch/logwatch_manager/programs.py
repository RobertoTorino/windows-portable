# SPDX-License-Identifier: GPL-3.0-or-later
"""The logs of programs that are not ours. 3DMark's is read as it grows. A game's, a store's or an installer's is only of use
when that program fails, so its last lines are read at that moment, and not before. After the BC250 Windows Suite's
Logwatch."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from pathlib import Path

from .records import ERROR, INFO, LONGEST, WARNING, Record

ONCE = 4 << 20                          # bytes of one file at a time
LAST, FILES = 40, 3                     # lines of a file, and files, after a program failed
TAIL = 64 << 10                         # bytes at the end of a file that the last lines are looked for in
FRESH = 600                             # s: a file that did not change since says nothing about this failure
AGAIN = 60                              # s before the same program's logs are read once more


class ThreeDMark:
    """3DMark's log has the time of a line and no date. The newest line is as old as the file, and going back a time that is
    later than the one after it is of the day before."""

    NAME = "3DMark"
    LEVELS = {"WARN": WARNING, "ERROR": ERROR}
    _LINE = re.compile(r"^(\d\d:\d\d:\d\d\.\d{3})\s+([A-Z]+)\s(.*)$")
    _REASON = re.compile(r"Message: (.+)")

    def __init__(self, documents: Path, memory: dict) -> None:
        self.path = documents / "3DMark" / "3DMark.log"
        self.places: dict[str, int] = memory.setdefault("programs", {})

    def _new(self) -> tuple[str, datetime]:
        """The whole lines since the last look. A file that is shorter now has begun again."""
        about = self.path.stat()
        start = self.places.get(self.NAME, 0)
        start = 0 if about.st_size < start else start
        if about.st_size == start:
            return "", datetime.min
        with self.path.open("rb") as source:
            source.seek(start)
            data = source.read(ONCE)
        whole = data.rfind(b"\n") + 1
        self.places[self.NAME] = start + whole
        return data[:whole].decode("utf-8", errors="replace"), datetime.fromtimestamp(about.st_mtime)

    def poll(self, _now: float) -> list[Record]:
        try:
            new, changed = self._new()
        except OSError:
            return []
        entries: list[tuple[str, int, str]] = []
        for line in new.splitlines():
            if match := self._LINE.match(line):
                entries.append((match[1], self.LEVELS.get(match[2], INFO), match[3].strip()))
            elif line.strip() and entries:
                time, level, text = entries.pop()
                entries.append((time, level, f"{text}\n{line.strip()}"[:LONGEST]))
        if not entries:
            return []
        found, day, after = [], changed.date(), changed + timedelta(seconds=5)
        reason = next((match[1].strip() for _time, _level, text in reversed(entries)
                       if text.startswith("workload:") and (match := self._REASON.search(text))), "")
        for time, level, text in reversed(entries):
            at = datetime.combine(day, datetime.strptime(time, "%H:%M:%S.%f").time())
            if at > after:
                day -= timedelta(days=1)
                at -= timedelta(days=1)
            after = at
            failed = level == ERROR and "BenchmarkRunError" in text
            said = self._REASON.search(text.replace("\\n", "\n"))
            why = (reason or (said[1].strip() if said else "")).partition(". ")[0]
            # An ERROR that is no failed test: it could not ask UL's website, or the user closed it
            found.append(Record(at.timestamp(), WARNING if level == ERROR and not failed else level, "games", self.NAME, text,
                                f"A test failed: {why or 'no reason given'}"[:160] if failed else ""))
        return found[::-1]


class LastLines:
    """What a program wrote last, once it failed. *documents*, *local* and *everyone* are Documents, %LOCALAPPDATA% and
    %ProgramData%. *steam* and *ubisoft* are the folders of those stores."""

    FAILED = re.compile(r"^(?:Crashed|Stopped responding|Ended with error|Missing DLL|A runtime)")
    FINE = {"0", "1223", "1602", "1641", "3010"}            # done, refused by the user, or done after a restart
    _SETUP = re.compile(r"setup|install", re.IGNORECASE)
    _CODE = re.compile(r" ended with code (\w+)\.$")

    def __init__(self, documents: Path, local: Path, everyone: Path, steam: Path, ubisoft: Path) -> None:
        store = (ubisoft / "logs", "*.txt")
        self.places: dict[str, tuple[tuple[Path, str], ...]] = {
            "farcry6.exe": ((documents / "My Games" / "Far Cry 6", "*.txt"), store),
            "sottr.exe": ((documents / "Shadow of the Tomb Raider", "*.log"),),
            "rottr.exe": ((documents / "Rise of the Tomb Raider", "*.log"),),
            "steam.exe": ((steam / "logs", "*.txt"),),
            "upc.exe": (store,), "ubisoftconnect.exe": (store,),
            "galaxyclient.exe": ((everyone / "GOG.com" / "Galaxy" / "logs", "*.log"),),
            "epicgameslauncher.exe": ((local / "EpicGamesLauncher" / "Saved" / "Logs", "*.log"),)}
        self.temp = ((local / "Temp", "*.log"), (local / "Temp", "*.txt"))
        self.read: dict[str, float] = {}

    def told(self, lines: list[Record], now: float) -> list[Record]:
        """*lines*: what the other sources just gave. Gives the last lines of each program in there that failed."""
        found: list[Record] = []
        for record in lines:
            if now - record.time > FRESH:
                continue
            program = record.name.lower()
            places = self.places.get(program, ()) if self.FAILED.match(record.finding) else ()
            code = self._CODE.search(record.text)
            if code and self._SETUP.search(program) and code[1] not in self.FINE:
                places = self.temp                          # an installer keeps its log there. You can have closed it too
                found.append(Record(record.time, WARNING, "system", record.name, f"The installer ended with code {code[1]}.",
                                    f"The installer ended with code {code[1]}"))
            if places and now - self.read.get(program, 0) >= AGAIN:
                self.read[program] = now
                found += self._last(record.name, places, now)
        return found

    @staticmethod
    def _last(name: str, places: tuple[tuple[Path, str], ...], now: float) -> list[Record]:
        files, found = [], []
        for folder, pattern in places:
            try:
                files += [(path.stat().st_mtime, path) for path in folder.glob(pattern) if path.is_file()]
            except OSError:
                continue
        for changed, path in sorted(files, reverse=True)[:FILES]:
            if now - changed > FRESH:
                break
            try:
                with path.open("rb") as source:
                    source.seek(max(0, path.stat().st_size - TAIL))
                    text = source.read().decode("utf-8", errors="replace")
            except OSError:
                continue
            lines = [line.strip() for line in text.splitlines() if line.strip()][-LAST:]
            if lines:
                found.append(Record(changed, INFO, "games", name,
                                    f"The last lines of {path.name}:\n" + "\n".join(lines)[-LONGEST + 200:]))
        return found


class Logs:
    """The source of both: 3DMark's log with poll(), the last lines of what failed with told()."""

    def __init__(self, mark: ThreeDMark, last: LastLines) -> None:
        self.poll, self.told = mark.poll, last.told
