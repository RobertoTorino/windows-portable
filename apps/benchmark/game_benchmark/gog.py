# SPDX-License-Identifier: GPL-3.0-or-later
"""The GOG games on this handheld, read from Windows' registry and from GOG's own file beside each game, so a game starts
without GOG Galaxy. Nothing is changed. After pc_games.py of the BC250 Windows Suite."""

from __future__ import annotations

import json
import shlex
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

GOG = r"SOFTWARE\GOG.com\Games"         # in the registry's 32-bit half, where GOG's installers write


@dataclass
class Game:
    key: str
    program: Path
    arguments: list[str] = field(default_factory=list)
    folder: Path | None = None          # where it starts; its program's folder when not given
    root: Path | None = None            # the folder it is installed in

    @property
    def problem(self) -> str:
        return "" if self.program.is_file() else "Its program is not there"

    @property
    def command(self) -> list[str]:
        return [str(self.program), *self.arguments]

    @property
    def starts_in(self) -> Path:
        return self.folder or self.program.parent


def words(text: object) -> list[str]:
    """A line of arguments as a list. Quotes keep words together; a backslash is a path's, not an escape."""
    if not isinstance(text, str):
        return []
    lexer = shlex.shlex(text, posix=True)
    lexer.whitespace_split, lexer.escape, lexer.commenters = True, "", ""
    try:
        return list(lexer)
    except ValueError:                  # a quote without its end
        return text.split()


def _info(folder: Path, number: str) -> dict:
    try:
        data = json.loads((folder / f"goggame-{number}.info").read_text(encoding="utf-8-sig", errors="replace"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _task(info: dict) -> dict:
    """GOG's own line for the game's program: the game itself before a launcher, then the main one."""
    listed = info.get("playTasks")
    tasks = [task for task in (listed if isinstance(listed, list) else []) if isinstance(task, dict)
             and task.get("type") == "FileTask" and str(task.get("path", "")).lower().endswith(".exe")]
    tasks.sort(key=lambda task: (task.get("category") != "game", not task.get("isPrimary")))
    return tasks[0] if tasks else {}


def registered() -> list[dict[str, str]]:
    """What GOG's installers wrote in the registry about each game and each addition, read only."""
    import winreg
    found, number = [], 0
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, GOG, 0, winreg.KEY_READ | winreg.KEY_WOW64_32KEY) as listed:
            while True:
                try:
                    name = winreg.EnumKey(listed, number)
                except OSError:
                    return found
                number += 1
                with winreg.OpenKey(listed, name) as key:
                    values = {}
                    for index in range(winreg.QueryInfoKey(key)[1]):
                        value, data, _kind = winreg.EnumValue(key, index)
                        values[value.lower()] = str(data)
                    found.append({"gameid": name, **values})
    except OSError:
        return found


def _inside(folder: Path, name: object) -> Path:
    """A path of GOG's file under the game's folder."""
    return folder.joinpath(*str(name).replace("\\", "/").split("/"))


def games(entries: Iterable[dict[str, str]] | None = None) -> list[Game]:
    """The installed GOG games. An addition to a game, such as a story, has no program and is left out."""
    found = []
    for entry in registered() if entries is None else entries:
        number, where = entry.get("gameid", ""), entry.get("path", "")
        if not number or not where or entry.get("dependson", "").strip() or not Path(where).is_dir():
            continue
        folder = Path(where)
        task, program = _task(_info(folder, number)), entry.get("exe", "")
        if not task and not program:
            continue
        found.append(Game(
            key=f"gog:{number}", program=_inside(folder, task["path"]) if task else Path(program),
            arguments=words(task.get("arguments") if task else entry.get("launchparam")),
            folder=_inside(folder, task["workingDir"]) if task.get("workingDir") else None, root=folder))
    return found
