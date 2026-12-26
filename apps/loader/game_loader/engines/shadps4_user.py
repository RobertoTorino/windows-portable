# SPDX-License-Identifier: GPL-3.0-or-later
"""shadPS4's own folder (user\\ beside shadPS4.exe): the hotkeys and the system modules that the app puts there, and the
saves. shadPS4 0.21.0's own settings suit the app: it has no updates of its own and tells Discord nothing. What the user
set in shadPS4 Manager stays, the shadNet account too.

* The save folder of player 1, so that shadPS4 does not ask about older saves on its first start.
* The quit hotkeys (input_config\\global.ini): shadPS4 opens its quit window on Ctrl+Shift+End only. View and Menu together
  open it too. Its own default goes in as well, because shadPS4 adds that only to a file without a quit hotkey.
* The system modules (.sprx) are libraries of the PS4's firmware, from the user's own console. shadPS4 has its own version
  of some. A game that needs another one does not run without it (sysmodule_internal.cpp).

The parts are shadPS4 Manager's (its userdata.py)."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

QUIT_BINDINGS = ("hotkey_quit = lctrl, lshift, end", "hotkey_quit = lctrl, lshift, kp1", "hotkey_quit = back, options")
HEADER = ("# Anything put here will be loaded for all games,\n"
          "# alongside the game's config or default.ini depending on your preference.\n")
MODULE = ".sprx"
# shadPS4 0.21.0 has no version of its own for these.
NEEDED = frozenset(f"libSce{name}.sprx" for name in (
    "Ult", "AvPlayerStreaming", "JpegDec", "Json", "Json2", "CesCs", "At9Enc", "Audiodec", "AudiodecCpu",
    "AudiodecCpuDdp", "AudiodecCpuM4aac", "AudiodecCpuDtsHdLbr", "AudiodecCpuHevag", "FreeTypeOt", "FreeTypeOl",
    "FreeTypeOptOl", "Beisobmf", "Bemp2sys", "VideoNativeExtEssential", "WkFontConfig", "PsmKitSystem", "Depth",
    "PadTracker", "MoveTracker", "Xml"))


def prepare(user: Path) -> list[str]:
    """What the app sets for shadPS4; what changed. Not while shadPS4 runs. OSError is the caller's."""
    return [*_prepare_home(user), *_prepare_hotkeys(user)]


def _home(user: Path) -> Path:
    return Path(_general(user, "home_dir") or user / "home")


def _prepare_home(user: Path) -> list[str]:
    """The folder of player 1 (user 1000), as shadPS4 makes it. Without it shadPS4 asks on its first start what to do with
    saves of an older version, also when there are none, and the game waits (user_manager.cpp)."""
    folder = _home(user) / "1000"
    if folder.exists() or _filled(user / "savedata" / "1") or _filled(user / "game_data"):
        return []                                       # with older saves the question is the user's to answer
    for name in ("savedata", "trophy", "inputs"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    return ["no question about older saves"]


def _filled(folder: Path) -> bool:
    try:
        return any(folder.iterdir())
    except OSError:
        return False


def _prepare_hotkeys(user: Path) -> list[str]:
    path = user / "input_config" / "global.ini"
    text = path.read_bytes().decode("utf-8", "surrogateescape") if path.is_file() else HEADER
    there = {"".join(line.split()) for line in text.splitlines()}
    new = [line for line in QUIT_BINDINGS if "".join(line.split()) not in there]
    if not new:
        return []
    path.parent.mkdir(parents=True, exist_ok=True)
    work = path.with_name(f".{path.name}.{os.getpid()}")
    text += "" if text.endswith("\n") or not text else "\n"
    work.write_bytes((text + "".join(f"{line}\n" for line in new)).encode("utf-8", "surrogateescape"))
    work.replace(path)
    return ["View and Menu open its quit window"]


def _general(user: Path, name: str) -> str:
    """A folder that shadPS4's config.json names; "" for its own choice."""
    try:
        config = json.loads((user / "config.json").read_text(encoding="utf-8"))
        value = config["General"][name]
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    return value if isinstance(value, str) else ""


def modules(user: Path) -> Path:
    """Where shadPS4 looks for the system modules."""
    return Path(_general(user, "sys_modules_dir") or user / "sys_modules")


def _modules_in(folder: Path) -> list[Path]:
    try:
        return sorted(path for path in folder.iterdir() if path.suffix.lower() == MODULE and path.is_file())
    except OSError:
        return []


def new_modules(source: Path, user: Path) -> list[Path]:
    """The modules in *source* that shadPS4 does not have, or has with another size or time."""
    def differs(path: Path) -> bool:
        try:
            here, there = path.stat(), (modules(user) / path.name).stat()
        except OSError:
            return True
        return here.st_size != there.st_size or int(here.st_mtime) != int(there.st_mtime)
    return [path for path in _modules_in(source) if differs(path)]


def add_modules(paths: list[Path], user: Path) -> None:
    """Copies them for shadPS4, each with its time. OSError is the caller's."""
    target = modules(user)
    target.mkdir(parents=True, exist_ok=True)
    for path in paths:
        shutil.copy2(path, target / path.name)


def needed_modules(user: Path) -> int:
    """How many of NEEDED are there."""
    return len(NEEDED & {path.name for path in _modules_in(modules(user))})


def games_with_saves(user: Path) -> int:
    """home\\<user>\\savedata\\<title ID>, a game counted once for all users."""
    try:
        return len({path.name for path in _home(user).glob("*/savedata/*") if path.is_dir()})
    except OSError:
        return 0
