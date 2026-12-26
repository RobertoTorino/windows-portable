# SPDX-License-Identifier: GPL-3.0-or-later
"""An emulator's .ini file, changed line by line: every other line stays as the emulator wrote it."""

from __future__ import annotations

import os
from pathlib import Path

BOM = chr(0xFEFF)
NEWLINE = "\r\n"                        # as the emulators write it on Windows


class IniFile:
    """"Key = Value" under [Section], keys whatever their case; the byte order mark and the line ends kept."""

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

    def keys(self, section: str) -> dict[str, str]:
        """Every key of *section*, with its value."""
        current, found = "", {}
        for line in self.lines:
            s = line.strip()
            if s.startswith("[") and s.endswith("]"):
                current = s[1:-1]
            elif current == section and "=" in s:
                key, value = s.split("=", 1)
                found.setdefault(key.strip(), value.strip())
        return found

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


def read(path: Path) -> IniFile:
    """The file; an empty one when it is not there."""
    return IniFile(path.read_bytes().decode("utf-8", "replace") if path.is_file() else "")


def write(path: Path, ini: IniFile) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    work = path.with_name(f".{path.name}.{os.getpid()}")
    work.write_bytes(ini.text().encode("utf-8"))        # as given: CRLF, not Windows' text mode doubling it
    work.replace(path)
