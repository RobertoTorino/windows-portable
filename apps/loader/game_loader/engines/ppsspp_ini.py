# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app sets in PPSSPP's settings: memstick\\PSP\\SYSTEM\\ppsspp.ini in PPSSPP's folder (ppsspp_install.py). The user
has no page for them (owner, 26-12-2026: the app sets the most important ones itself). OWN is the whole list. A key that
is not in it keeps PPSSPP's own default: Vulkan, a picture as sharp as the screen, VSync on.

Never while PPSSPP runs: it keeps its settings in memory and writes the whole file back when it closes. It reads a missing
key as its default. It writes "Key = Value" under [Section], booleans as True and False, with a UTF-8 byte order mark
first and CRLF line ends on Windows. The file is changed line by line: every other line stays as PPSSPP wrote it.

The controller needs nothing: PPSSPP maps an XBOX controller (XInput), the handheld's own, at its first start."""

from __future__ import annotations

import os
from pathlib import Path

from . import ppsspp_install

BOM = chr(0xFEFF)
NEWLINE = "\r\n"                        # as PPSSPP writes ppsspp.ini on Windows
# (section, key, value, what it does), as PPSSPP 1.20.4 names them (Core\Config.cpp)
OWN = (("General", "CheckForNewVersion", "False", "its notice of a newer release off"),)


class IniFile:
    """An .ini as PPSSPP writes it ("Key = Value" under [Section], keys whatever their case), changed line by line;
    its byte order mark and line ends kept."""

    def __init__(self, text: str = ""):
        self.bom = text.startswith(BOM) or not text
        text = text.removeprefix(BOM)
        self.newline = "\n" if text and "\r\n" not in text else NEWLINE
        self.lines = [line.rstrip("\r") for line in text.split("\n")] if text else []

    def _find(self, section: str, key: str) -> tuple[int, int]:
        """(the section's last line, the key's line), -1 for each that is not there."""
        current, end, at = None, -1, -1
        for n, line in enumerate(self.lines):
            s = line.strip()
            if s.startswith("[") and s.endswith("]"):
                current = s[1:-1]
                continue
            if current == section:
                if s:
                    end = n
                if at < 0 and "=" in s and s.split("=", 1)[0].strip().lower() == key.lower():
                    at = n
        if end < 0:
            end = next((n for n, line in enumerate(self.lines) if line.strip() == f"[{section}]"), -1)
        return end, at

    def get(self, section: str, key: str) -> str | None:
        _end, at = self._find(section, key)
        return self.lines[at].split("=", 1)[1].strip() if at >= 0 else None

    def set(self, section: str, key: str, value: str) -> None:
        end, at = self._find(section, key)
        line = f"{key} = {value}"
        if at >= 0:
            self.lines[at] = line
        elif end >= 0:
            self.lines.insert(end + 1, line)
        else:
            while self.lines and not self.lines[-1].strip():
                self.lines.pop()
            self.lines += [f"[{section}]", line, ""]

    def text(self) -> str:
        return (BOM if self.bom else "") + self.newline.join(self.lines)


def settings_path(home: Path) -> Path:
    """ppsspp.ini in the PPSSPP folder *home*."""
    return ppsspp_install.memstick(home) / "PSP" / "SYSTEM" / "ppsspp.ini"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    work = path.with_name(f".{path.name}.{os.getpid()}")
    work.write_bytes(text.encode("utf-8"))              # as given: CRLF, not Windows' text mode doubling it
    work.replace(path)


def _read(home: Path) -> IniFile:
    path = settings_path(home)
    return IniFile(path.read_bytes().decode("utf-8", "replace") if path.is_file() else "")


def prepare(home: Path) -> list[str]:
    """Brings ppsspp.ini to OWN; what changed, [] when nothing did. OSError is the caller's, who makes sure that PPSSPP
    does not run."""
    ini = _read(home)
    done = []
    for section, key, value, what in OWN:
        if (ini.get(section, key) or "").lower() != value.lower():
            ini.set(section, key, value)
            done.append(what)
    if done:
        _write(settings_path(home), ini.text())
    return done
