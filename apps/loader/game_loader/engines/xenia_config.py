# SPDX-License-Identifier: GPL-3.0-or-later
"""Xenia's settings file, xenia-canary.config.toml beside its program. It is TOML as Xenia writes it: a [Section] line, then
"name = value" a line, with "\\t# description" after it at column 50. A string is in single quotes. Only those lines are
read and written, so no TOML library is needed. Every other line stays as it is. Xenia writes the whole file again when it
starts and when it closes, so the app writes it only while Xenia does not run."""

from __future__ import annotations

from pathlib import Path

CONFIG = "xenia-canary.config.toml"
ALIGN = 50
# (section, name, value, what it does)
OWN = (("General", "discord", "false", "no message to Discord about the game you play"),)


def settings_path(home: Path) -> Path:
    return home / CONFIG


def prepare(home: Path) -> list[str]:
    """What the app sets in Xenia's settings; what changed. Xenia makes the file itself at its first start and keeps the
    values that are there. OSError is the caller's, who makes sure that Xenia does not run."""
    lines, done = read(home), []
    for section, name, value, what in OWN:
        if get(lines, section, name) != value:
            put(lines, section, name, value)
            done.append(what)
    if done:
        write(home, lines)
    return done


def read(home: Path) -> list[str]:
    """The file's lines; [] without a file. Any other OSError is the caller's: a file that is there but cannot be read
    must not be replaced by an empty one."""
    try:
        return settings_path(home).read_text(encoding="utf-8", errors="surrogateescape").splitlines()
    except FileNotFoundError:
        return []


def write(home: Path, lines: list[str]) -> None:
    path = settings_path(home)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", errors="surrogateescape", newline="\n")


def _split(line: str) -> tuple[str, str, str]:
    name, _sep, rest = line.partition("=")
    body, hash_, comment = rest.partition("\t#")
    return name.strip(), body.strip(), hash_ + comment


def _find(lines: list[str], section: str, name: str) -> tuple[int, int]:
    """(the line of *name* in [*section*] or -1, where a new one goes: the section's end, or -1 without the section)."""
    inside, end = False, -1
    for n, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if inside:
                break
            inside = stripped[1:-1].strip() == section
            if inside:
                end = n + 1
        elif inside and stripped and not stripped.startswith("#"):
            end = n + 1
            if "=" in line and _split(line)[0] == name:
                return n, end
    return -1, end


def get(lines: list[str], section: str, name: str) -> str:
    """The value without its quotes; "" when the file does not name it."""
    at, _end = _find(lines, section, name)
    return _split(lines[at])[1].strip("'\"") if at >= 0 else ""


def put(lines: list[str], section: str, name: str, value: str) -> None:
    """*name* in [*section*] set to *value* (as written, with its quotes), in place; its description stays."""
    at, end = _find(lines, section, name)
    if at >= 0:
        text, comment = f"{name} = {value}", _split(lines[at])[2]
        lines[at] = text.ljust(ALIGN) + comment if comment else text
    elif end >= 0:
        lines.insert(end, f"{name} = {value}")
    else:
        lines += [*([""] if lines and lines[-1].strip() else []), f"[{section}]", f"{name} = {value}"]
