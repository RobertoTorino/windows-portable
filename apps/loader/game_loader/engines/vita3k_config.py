# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app sets in Vita3K's settings, which are in portable\\ beside Vita3K.exe. Every other line stays as it is. Never
while Vita3K runs: it writes the files itself.

config.yml is a YAML map as Vita3K writes it: one "key: value" a line at the top level. Only those lines are read and
written, so no YAML library is needed. Vita3K keeps its default for a key the file does not name.

gui-configs\\CurrentSettings.ini has its windows' settings. Its question "Do you really want to exit?" is off, else View, LB
and RB would not close a game (owner, 05-11-2026).

The resolution is 2x the PS Vita's own, about the handheld's 1080p. Another value than Vita3K's default is one that the user
chose in Vita3K Manager, and stays. The reading and writing are Vita3K Manager's (its userdata.py)."""

from __future__ import annotations

from pathlib import Path

from .vita3k_install import PORTABLE

# (key, value, what it does)
OWN = (("boot-apps-full-screen", "true", "games full screen"),
       ("show-welcome", "false", "its welcome window off"),
       ("check-for-updates-mode", "0", "its own updates off"),
       ("discord-rich-presence", "false", "no message to Discord about the game you play"))
GUI_OWN = (("MainWindow", "confirmExitApp", "false", "no question before it closes"),)
SCALE, SCALE_DEFAULT, SCALE_OWN = "resolution-multiplier", 1.0, "2"


def config_path(home: Path) -> Path:
    return home / PORTABLE / "config.yml"


def gui_path(home: Path) -> Path:
    return home / PORTABLE / "gui-configs" / "CurrentSettings.ini"


def prepare(home: Path) -> list[str]:
    """What changed, [] when nothing did. OSError is the caller's, who makes sure that Vita3K does not run."""
    values = {key: value for key, value, _what in OWN}
    if _is_default(get(config_path(home), SCALE)):
        values[SCALE] = SCALE_OWN
    changed = set_values(config_path(home), values)
    told = {key: what for key, _value, what in OWN} | {SCALE: "the resolution at 2x"}
    return [told[key] for key in changed] + [what for section, key, value, what in GUI_OWN
                                             if set_ini_value(gui_path(home), section, key, value)]


def _is_default(value: str) -> bool:
    try:
        return not value or float(value) == SCALE_DEFAULT
    except ValueError:
        return False


def get(path: Path, key: str) -> str:
    """The value of a top-level *key*; "" when the file does not name it."""
    return next((_scalar(line.partition(":")[2]) for line in _lines(path) if line.partition(":")[0] == key), "")


def _scalar(text: str) -> str:
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] == "'":
        return text[1:-1].replace("''", "'")
    if len(text) >= 2 and text[0] == text[-1] == '"':
        return text[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return text


def _lines(path: Path) -> list[str]:
    """[] without a file. Any other OSError is the caller's: a file that cannot be read must not be replaced."""
    try:
        return path.read_text(encoding="utf-8", errors="surrogateescape").splitlines()
    except FileNotFoundError:
        return []


def set_values(path: Path, values: dict[str, str]) -> list[str]:
    """Top-level lines of *path* set to *values* ("key: value"), every other line kept; a key the file does not name
    goes before its end ("..."), and a file that is not there is made. The keys changed; the file is written only
    when one did. OSError is the caller's; the caller makes sure Vita3K does not run."""
    lines = _lines(path) or ["---", "..."]
    changed = []
    for key, value in values.items():
        line = f"{key}: {value}"
        at = next((n for n, text in enumerate(lines) if text.partition(":")[0] == key), None)
        if at is not None:
            if _scalar(lines[at].partition(":")[2]) != value:
                lines[at] = line
                changed.append(key)
            continue
        end = next((n for n, text in enumerate(lines) if text.strip() == "..."), len(lines))
        lines.insert(end, line)
        changed.append(key)
    if changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", errors="surrogateescape", newline="\n")
    return changed


def set_ini_value(path: Path, section: str, key: str, value: str) -> bool:
    """*key* in [*section*] of an .ini as Qt writes it set to *value*, every other line kept as it is (Qt's
    @ByteArray(...) values, its CRLF line ends); a section or a file that is not there is made. Whether it changed;
    the file is written only then. OSError is the caller's; the caller makes sure Vita3K does not run."""
    try:
        text = path.read_bytes().decode("utf-8", errors="surrogateescape")
    except FileNotFoundError:
        text = ""
    newline = "\r\n" if "\r\n" in text or not text else "\n"
    lines = text.splitlines()
    head = f"[{section}]"
    start = next((n for n, line in enumerate(lines) if line.strip() == head), None)
    if start is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ([""] if lines else []) + [head, f"{key}={value}"]
    else:
        end = next((n for n in range(start + 1, len(lines)) if lines[n].startswith("[")), len(lines))
        at = next((n for n in range(start + 1, end) if lines[n].partition("=")[0].strip() == key), None)
        if at is not None:
            if lines[at].partition("=")[2].strip() == value:
                return False
            lines[at] = f"{key}={value}"
        else:
            last = max((n for n in range(start, end) if lines[n].strip()), default=start)
            lines.insert(last + 1, f"{key}={value}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((newline.join(lines) + newline).encode("utf-8", errors="surrogateescape"))
    return True
