# SPDX-License-Identifier: GPL-3.0-or-later
"""Where the lines come from, each a class with poll(now), which gives what is new since the call before. What it has to
remember over a restart is in *memory*, a dict the recorder keeps in its state. Nothing here changes anything on the
handheld, and nothing needs an administrator. Windows' own events are in events.py."""

from __future__ import annotations

import ctypes
import os
import re
import socket
import struct
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from bc250_core import chip, power

from . import SUITE, findings
from .records import ERROR, INFO, KINDS, LEVELS, LONGEST, WARNING, Record, own

ONCE = 1 << 20                          # bytes read of one file at a time
DIFFERENT = 200                         # different lines of one run of an emulator: some print thousands a second
_LINE = re.compile(r"^(\d\d-\d\d-\d{4} \d\d:\d\d:\d\d|\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3}) "
                   r"(DEBUG|INFO|WARNING|ERROR|CRITICAL) (.*)$")
# The form with the tags and the milliseconds (core's applog.py), beside the one above, which older apps still write
_TAGGED = re.compile(r"^(\d\d-\d\d-\d{4} \d\d:\d\d:\d\d\.\d{3}) Logwatch \| (DEBUG|INFO|WARNING|ERROR|CRITICAL) \| "
                     r"([^|]{1,60}) \| (.*)$")
_KIND = re.compile(rf"^(?:{'|'.join(KINDS)}) \| ")
_STARTED = re.compile(r"^(.{3,40}?) v?\d+\.\d+\.\d+ started\b")


def when(text: str) -> float:
    """The time in front of a line of our apps, in each of the ways they write it."""
    ours = "%d-%m-%Y %H:%M:%S.%f" if "." in text else "%d-%m-%Y %H:%M:%S"
    return datetime.strptime(text, ours if text[2] == "-" else "%Y-%m-%d %H:%M:%S,%f").timestamp()


def parts(line: str) -> tuple[float, int, str, str] | None:
    """The time, the level, the name ("" in the older form) and the text of a line's start; None for a line that goes on
    from the one before, or is no line of ours."""
    tagged = _TAGGED.match(line)
    match = tagged or _LINE.match(line)
    if not match:
        return None
    try:
        time = when(match[1])
    except ValueError:
        return None
    level = LEVELS.index(match[2]) if match[2] in LEVELS else INFO
    return (time, level, match[3].strip(), match[4]) if tagged else (time, level, "", match[3])


def name_of(app_id: str) -> str:
    """An app's name from its folder, until its own first line gives it: windows-portable-ssd, Ssd."""
    return " ".join(part.capitalize() for part in app_id.removeprefix("windows-portable-").split("-"))


class AppLogs:
    """The logs of the suite's own apps, the portal and the Nexus apps (core's applog.py): the .log files in the folder of
    each. *home*: the user's %LOCALAPPDATA%."""

    def __init__(self, home: Path, memory: dict) -> None:
        self.folder = home / SUITE
        self.places: dict[str, int] = memory.setdefault("places", {})       # how far each file was read
        self.names: dict[str, str] = memory.setdefault("names", {})         # an app's folder: its name

    def poll(self, now: float) -> list[Record]:
        found: list[Record] = []
        root = os.path.realpath(self.folder)
        try:
            folders = [entry for entry in os.scandir(self.folder) if entry.is_dir(follow_symlinks=False)]
        except OSError:
            return found
        for folder in folders:
            try:
                files = [entry.name for entry in os.scandir(folder.path)
                         if entry.name.endswith(".log") and not entry.name.startswith("crash-")]
            except OSError:
                continue
            for file in files:
                path = Path(folder.path, file)
                key = f"{folder.name}/{file}"
                try:
                    size = path.stat().st_size
                    if size == self.places.get(key, 0) or not os.path.realpath(path).startswith(root + os.sep):
                        continue
                    text = self._new(path, key, size)
                except OSError:
                    continue
                found += self._lines(file.removesuffix(".log"), text, now)
        return found

    def _new(self, path: Path, key: str, size: int) -> str:
        """What was written since the last look. A file that is shorter now has turned over: the rest is in <file>.1."""
        start, rest = self.places.get(key, 0), b""
        if size < start:
            older = path.with_name(path.name + ".1")
            if older.is_file() and older.stat().st_size >= start:
                with older.open("rb") as source:
                    source.seek(start)
                    rest = source.read(ONCE)
            start = 0
        with path.open("rb") as source:
            source.seek(start)
            data = source.read(ONCE)
        whole = data.rfind(b"\n") + 1                    # the last line can still be in the making
        self.places[key] = start + whole
        return (rest + data[:whole]).decode("utf-8", errors="replace")

    def _name(self, app_id: str) -> str:
        return self.names.get(app_id) or name_of(app_id)

    def _lines(self, app_id: str, text: str, now: float) -> list[Record]:
        entries: list[tuple[float, int, str, str]] = []
        for line in text.splitlines():
            if found := parts(line):
                entries.append(found)
                if started := _STARTED.match(_KIND.sub("", found[3])):
                    self.names[app_id] = started[1]
            elif line.strip():
                time, level, name, before = entries.pop() if entries else (now, INFO, "", "")
                entries.append((time, level, name, f"{before}\n{line}".strip("\n")[:LONGEST]))      # a traceback is one line
        return [own(name or self._name(app_id), level, body, time, findings.of_app(level, _KIND.sub("", body)))
                for time, level, name, body in entries]


@dataclass(frozen=True)
class Emulator:
    """An emulator of Game Loader: its folder in the suite's, where it writes its log, and how a line of it says that
    something failed, or that the emulator gave up."""
    name: str
    folder: str
    logs: tuple[str, ...]
    failed: re.Pattern
    fatal: re.Pattern


def _emulator(name: str, folder: str, logs: tuple[str, ...], failed: str, fatal: str) -> Emulator:
    return Emulator(name, f"windows-portable-{folder}", logs, re.compile(failed), re.compile(fatal))


# PPSSPP writes no log unless it is asked to
EMULATORS = (
    _emulator("PCSX2", "pcsx2", ("logs/emulog.txt",), r"(?i)\berror\b|\bfailed\b", r"(?i)unrecoverable|fatal"),
    _emulator("RPCS3", "rpcs3", ("log/RPCS3.log", "RPCS3.log"), r"^\W?E \d", r"^\W?F \d"),
    _emulator("shadPS4", "shadps4", ("user/log/shad_log.txt",), r"<Error>", r"<Critical>"),
    _emulator("Vita3K", "vita3k", ("vita3k.log", "portable/vita3k.log"), r"\|E\|", r"\|C\|"),
    _emulator("Xenia", "xenia", ("xenia.log",), r"^!>", r"^x>|==== CRASH DUMP ===="),
)


class EmulatorLogs:
    """What the emulators say went wrong, out of their own logs. An emulator prints the same lines thousands of times, and
    many of its errors are harmless. So each different line of a run is here once, without its numbers compared, as a
    WARNING. A line that says the emulator gave up is an ERROR with a finding."""

    _NUMBERS = re.compile(r"\b(?:0x)?[0-9a-fA-F]*\d[0-9a-fA-F]*\b")

    def __init__(self, home: Path, memory: dict) -> None:
        self.folder = home / SUITE
        self.places: dict[str, list] = memory.setdefault("emulators", {})   # each log's first bytes, and how far it was read
        self.seen: dict[str, set[str]] = {}                                 # the different lines of this run

    def poll(self, now: float) -> list[Record]:
        found: list[Record] = []
        for emulator in EMULATORS:
            for log in emulator.logs:
                path = self.folder / emulator.folder / "emulator" / log
                try:
                    size = path.stat().st_size
                    if size:
                        found += self._read(emulator, path, size, now)
                except OSError:
                    continue
        return found

    def _read(self, emulator: Emulator, path: Path, size: int, now: float) -> list[Record]:
        found, key = [], str(path)
        with path.open("rb") as source:
            start = source.read(200).split(b"\n")[0].hex()
            before, place = self.places.get(key, ["", 0])
            if start != before or size < place:             # a new run writes a new file
                place, self.seen[key] = 0, set()
                found.append(Record(now, INFO, "games", emulator.name, f"{emulator.name} runs and writes a new log."))
            if size == place:
                return found
            if size - place > 4 * ONCE:                     # behind by far: the newest part counts
                place = size - 4 * ONCE
            source.seek(place)
            data = source.read(4 * ONCE)
        whole = data.rfind(b"\n") + 1
        self.places[key] = [start, place + whole]
        seen = self.seen.setdefault(key, set())
        for line in data[:whole].decode("utf-8-sig", errors="replace").splitlines():
            line = line.strip()
            fatal = bool(emulator.fatal.search(line))
            if not fatal and not emulator.failed.search(line):
                continue
            same = self._NUMBERS.sub("#", line)
            if same in seen or len(seen) >= DIFFERENT and not fatal:
                continue
            seen.add(same)
            found.append(Record(now, ERROR if fatal else WARNING, "games", emulator.name, line[:LONGEST],
                                "The emulator stopped by itself" if fatal else ""))
        return found


class CrashReports:
    """Windows Error Reporting's reports of the kernel: the blue screens and what Windows survived, such as a GPU timeout. A
    normal user cannot read the reports, but sees their folders: Kernel_141_<...> is the report of code 0x141, and the
    folder's own time is when it happened."""

    FOLDERS = ("ReportQueue", "ReportArchive")
    _NAME = re.compile(r"^Kernel_([0-9a-f]{1,8})_", re.IGNORECASE)

    def __init__(self, folder: Path, memory: dict) -> None:
        self.folder = folder                            # %ProgramData%\Microsoft\Windows\WER
        self.seen: list[str] = memory.setdefault("reports", [])

    def poll(self, _now: float) -> list[Record]:
        found, there = [], []
        for part in self.FOLDERS:
            try:
                entries = [entry for entry in os.scandir(self.folder / part) if self._NAME.match(entry.name)]
            except OSError:
                continue
            for entry in entries:
                there.append(entry.name)
                if entry.name in self.seen or entry.name in there[:-1]:
                    continue
                try:
                    time = entry.stat().st_mtime
                except OSError:
                    continue
                code = int(self._NAME.match(entry.name)[1], 16)
                finding = findings.of_code(code, blue=False)
                found.append(Record(time, finding.level, "system", finding.name, f"Windows Error Reporting: {entry.name}",
                                    finding.text))
        self.seen[:] = there
        return found


class _Memory(ctypes.Structure):                        # MEMORYSTATUSEX
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                ("free", ctypes.c_ulonglong), ("rest", ctypes.c_ulonglong * 5)]


def used_memory() -> int | None:
    """The memory in use, in MiB; None when Windows does not say."""
    state = _Memory()
    state.length = ctypes.sizeof(state)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(state)):  # type: ignore[attr-defined]
        return None
    return (state.total - state.free) >> 20


class Counters:
    """The load, the temperatures, the chip's power, the memory and the battery, a line every few seconds beside the day's
    lines. They are for the zip, and not searched."""

    HEADER = "time,cpu_load,cpu_temp,gpu_load,gpu_temp,chip_watts,ram_mib,battery,charger"

    def __init__(self, temperatures: Callable[[], chip.Temperatures] = chip.Temperatures, load=chip.CpuLoad,
                 battery: Callable[[], tuple[int, bool] | None] = power.battery,
                 memory: Callable[[], int | None] = used_memory) -> None:
        self.chip, self.load, self.battery, self.memory = temperatures(), load(), battery, memory

    def line(self, now: float) -> str:
        cpu, gpu = self.chip.read()
        percent, charger = self.battery() or (None, None)
        values = (self.load.read(), cpu, self.chip.gpu_load(), gpu, self.chip.watts(), self.memory(), percent,
                  None if charger is None else int(charger))
        stamp = datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M:%S")
        return ",".join([stamp, *("" if v is None else str(v) for v in values)])

    def close(self) -> None:
        self.chip.close()


class Network:
    """The connections of every program, a line when one opens and one when it is gone."""

    def __init__(self, connections: Callable[[], set[tuple]] | None = None, names: Callable[[], dict[int, str]] | None = None):
        self.connections, self.names = connections or tcp, names or programs
        self.before: dict[tuple, str] | None = None

    def poll(self, now: float) -> list[Record]:
        open_now = self.connections()
        known = self.before or {}
        names = self.names() if open_now - known.keys() else {}
        after = {c: known.get(c) or names.get(c[0], "an ended program") for c in open_now}
        found = [Record(now, INFO, "network", after[c], f"{after[c]} connected to {c[1]} port {c[2]}")
                 for c in sorted(after.keys() - known.keys())]
        found += [Record(now, INFO, "network", known[c], f"{known[c]} closed the connection to {c[1]} port {c[2]}")
                  for c in sorted(known.keys() - after.keys())]
        self.before = after
        return found


class _Process(ctypes.Structure):                       # PROCESSENTRY32W
    _fields_ = [("size", ctypes.c_ulong), ("usage", ctypes.c_ulong), ("pid", ctypes.c_ulong), ("heap", ctypes.c_size_t),
                ("module", ctypes.c_ulong), ("threads", ctypes.c_ulong), ("parent", ctypes.c_ulong),
                ("priority", ctypes.c_long), ("flags", ctypes.c_ulong), ("name", ctypes.c_wchar * 260)]


def programs() -> dict[int, str]:
    """The number and the file name of every program that runs (CreateToolhelp32Snapshot)."""
    kernel = ctypes.WinDLL("kernel32")
    kernel.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
    for call in (kernel.Process32FirstW, kernel.Process32NextW):
        call.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Process)]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel.CreateToolhelp32Snapshot(2, 0)                          # TH32CS_SNAPPROCESS
    if handle in (None, ctypes.c_void_p(-1).value):
        return {}
    found, entry = {}, _Process()
    entry.size = ctypes.sizeof(entry)
    try:
        more = kernel.Process32FirstW(handle, ctypes.byref(entry))
        while more:
            found[entry.pid] = entry.name
            more = kernel.Process32NextW(handle, ctypes.byref(entry))
    finally:
        kernel.CloseHandle(handle)
    return found


def tcp() -> set[tuple]:
    """(process, address, port) of every open TCP connection that goes somewhere else (GetExtendedTcpTable)."""
    found: set[tuple] = set()
    api = ctypes.WinDLL("iphlpapi")
    for family, size, state_at, address_at, length, port_at, pid_at in (
            (socket.AF_INET, 24, 0, 12, 4, 16, 20), (socket.AF_INET6, 56, 48, 24, 16, 44, 52)):
        room = ctypes.c_ulong(0)
        api.GetExtendedTcpTable(None, ctypes.byref(room), False, int(family), 5, 0)     # TCP_TABLE_OWNER_PID_ALL
        buffer = ctypes.create_string_buffer(room.value + 4096)
        room.value = len(buffer)
        if api.GetExtendedTcpTable(buffer, ctypes.byref(room), False, int(family), 5, 0):
            continue
        data = buffer.raw
        for row in range(struct.unpack_from("<I", data)[0]):
            at = 4 + row * size
            if struct.unpack_from("<I", data, at + state_at)[0] != 5:                   # ESTABLISHED
                continue
            address = socket.inet_ntop(family, data[at + address_at:at + address_at + length])
            if address.startswith("127.") or address == "::1":
                continue
            port = struct.unpack_from(">H", data, at + port_at)[0]
            found.add((struct.unpack_from("<I", data, at + pid_at)[0], address, port))
    return found


def versions(home: Path) -> dict[str, str]:
    """What the handheld runs now: Windows, the GPU driver, the BIOS and the suite's apps."""
    import json
    import winreg

    def value(key: str, name: str) -> str:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as opened:
                return str(winreg.QueryValueEx(opened, name)[0]).strip()
        except OSError:
            return ""
    nt = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
    found = {"Windows": f"{value(nt, 'CurrentBuild')}.{value(nt, 'UBR')}",
             "BIOS": value(r"HARDWARE\DESCRIPTION\System\BIOS", "BIOSVersion")}
    display = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
    for number in range(8):
        if (version := value(rf"{display}\{number:04d}", "DriverVersion")) and value(rf"{display}\{number:04d}", "MatchingDeviceId"):
            found["GPU driver"] = f"{value(rf'{display}\{number:04d}', 'DriverDesc')} {version}"
            break
    try:
        apps = json.loads((home / SUITE / "portal" / "installed.json").read_text(encoding="utf-8"))
        found |= {str(key): tag for key, tag in apps.items() if isinstance(tag, str)}
    except (OSError, ValueError, AttributeError):
        pass
    return {key: text for key, text in found.items() if text.strip(". ")}


__all__ = ["AppLogs", "Counters", "CrashReports", "EMULATORS", "EmulatorLogs", "Network", "name_of", "programs", "tcp",
           "used_memory", "versions", "when"]
