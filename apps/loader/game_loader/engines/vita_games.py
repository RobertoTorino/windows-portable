# SPDX-License-Identifier: GPL-3.0-or-later
"""The PS Vita games: those installed in Vita3K, and those put in the game folders that Vita3K has to install first.

Vita3K starts only what is in its storage: ux0\\app\\<title ID>, with eboot.bin and sce_sys\\param.sfo (the title, the title
ID PCSB00245 and the version). Updates and add-ons go to ux0\\patch and ux0\\addcont. What waits in a game folder is a .vpk
or .zip, a dumped game's folder (with sce_sys\\param.sfo) or a .pkg. A .pkg installs only with its license key (a zRIF).

param.sfo is the PSF format of the PlayStation consoles: a 20-byte header, then 16 bytes per entry (key offset u16, format
u16, length u32, room u32, data offset u32), little-endian. Format 0x0204 (and 0x0004) is UTF-8 text, 0x0404 a u32. Its
CATEGORY is "gd" for a game, "gp" for an update and "ac" for an add-on. A .pkg starts "\\x7fPKG", with its param.sfo in the
open: the entry of type 0x0E in its table of information (at the u32 at 8, as many as the u32 at 12) says where.

The reading is Vita3K Manager's (its games.py and library.py)."""

from __future__ import annotations

import os
import struct
import zipfile
from dataclasses import dataclass, replace
from pathlib import Path

TEXT, TEXT_SPECIAL, NUMBER = 0x0204, 0x0004, 0x0404
SFO = "sce_sys/param.sfo"
ARCHIVES = (".vpk", ".zip")
PACKAGE = ".pkg"
DEPTH = 3                               # how far below a game folder is looked
EXTRAS = {"gp": "update", "ac": "add-on"}
CONTENT_ID_AT = 0x30                    # a .pkg's content ID, "UP0001-PCSB00245_00-...": the title ID at 7
PKG_HEAD, PKG_SFO, SFO_MAX = 0x2000, 0x0E, 1 << 16


@dataclass(frozen=True)
class Game:
    path: Path                          # ux0\\app\\<title ID>, or what waits to be installed
    title: str
    title_id: str = ""
    version: str = ""
    extra: str = ""                     # "update", "add-on" or "package" (unknown); "" for a game


def read_sfo(data: bytes) -> dict[str, str | int]:
    """The entries of a param.sfo; {} for anything that is not one."""
    if len(data) < 20 or data[:4] != b"\0PSF":
        return {}
    try:
        _version, keys, values, count = struct.unpack_from("<4I", data, 4)
        table = len(data) - values
        offsets = sorted(struct.unpack_from("<I", data, 20 + 16 * n + 12)[0] for n in range(count))
        found: dict[str, str | int] = {}
        for n in range(count):
            key_at, kind, length, room, value_at = struct.unpack_from("<HHIII", data, 20 + 16 * n)
            start = keys + key_at
            name = data[start:data.index(b"\0", start)].decode("utf-8", "replace")
            if kind == TEXT:
                # Some param.sfo files understate a text's length: its terminator is still within the entry's room,
                # before the next entry's data, so the text is read to there and cut at its first null (as Vita3K
                # reads it since build 4282, packages/src/sfo.cpp; 4269 refused such a file).
                following = min((at for at in offsets if at > value_at), default=table)
                length = min(room, table - value_at, following - value_at)
            raw = data[values + value_at:values + value_at + length]
            if kind == NUMBER:
                found[name] = struct.unpack("<I", raw[:4])[0]
            elif kind in (TEXT, TEXT_SPECIAL):
                found[name] = raw.split(b"\0", 1)[0].decode("utf-8", "replace").strip()
        return found
    except (struct.error, ValueError):
        return {}


def _game(path: Path, sfo: dict[str, str | int], title: str, title_id: str = "") -> Game:
    text = " ".join(str(sfo.get("TITLE") or sfo.get("STITLE") or "").split())
    version = str(sfo.get("APP_VER") or "")
    return Game(path, text or title, str(sfo.get("TITLE_ID") or title_id), version[1:] if version[:1] == "0" else version,
                EXTRAS.get(str(sfo.get("CATEGORY") or "")[:2], ""))


# In Vita3K's storage

def read_installed(folder: Path) -> Game | None:
    """The game installed in *folder*; None without its param.sfo or eboot.bin."""
    try:
        sfo = read_sfo((folder / SFO).read_bytes())
    except OSError:
        return None
    if not sfo or not (folder / "eboot.bin").is_file():
        return None
    return replace(_game(folder, sfo, folder.name, folder.name), extra="")  # an update leaves its own param.sfo there


def installed(storage: Path) -> list[Game]:
    games = (read_installed(folder) for folder in _entries(storage / "ux0" / "app"))
    return [game for game in games if game is not None]


# In the game folders

def _entries(folder: Path) -> list[Path]:
    try:
        return sorted(folder.iterdir())
    except OSError:
        return []


def _is(what, path: Path) -> bool:
    try:
        return what(path)
    except OSError:
        return False


def is_dump(path: Path) -> bool:
    return _is(Path.is_file, path / SFO)


def stamp(path: Path) -> str:
    """What tells that a file changed: its size and its time; "" when it cannot be read."""
    try:
        there = (path / SFO if path.is_dir() else path).stat()
    except OSError:
        return ""
    return f"{there.st_size}:{int(there.st_mtime)}"


def _inside(path: Path, end: str) -> bytes:
    """The file of a .vpk or .zip whose name ends in *end*, the one nearest its top; b"" without one."""
    try:
        with zipfile.ZipFile(path) as archive:
            names = [n for n in archive.namelist() if f"/{n}".replace("\\", "/").lower().endswith(f"/{end}")]
            return archive.read(min(names, key=lambda n: n.count("/"))) if names else b""
    except (OSError, zipfile.BadZipFile, KeyError, RuntimeError, ValueError, NotImplementedError, EOFError):
        return b""


def picture(path: Path, name: str) -> bytes | None:
    """One of the game's own pictures (icon0.png: 128 x 128, pic0.png: 960 x 544), from its folder or its archive."""
    if path.suffix.lower() in ARCHIVES and _is(Path.is_file, path):
        return _inside(path, f"sce_sys/{name}") or None
    try:
        return (path / "sce_sys" / name).read_bytes()
    except OSError:
        return None


def _package(path: Path) -> Game | None:
    try:
        with path.open("rb") as file:
            head = file.read(PKG_HEAD)
            if head[:4] != b"\x7fPKG" or len(head) < 0x60:
                return None
            at, count = struct.unpack_from(">II", head, 8)
            sfo = b""
            for _ in range(min(count, 64)):
                kind, size = struct.unpack_from(">II", head, at)
                if kind == PKG_SFO:
                    start, length = struct.unpack_from(">II", head, at + 8)
                    file.seek(start)
                    sfo = file.read(min(length, SFO_MAX))
                at += 8 + size
    except struct.error:                                # its table is cut off or somewhere else
        sfo = b""
    except OSError:
        return None
    content = head[CONTENT_ID_AT:CONTENT_ID_AT + 36].split(b"\0", 1)[0].decode("ascii", "replace")
    game = _game(path, read_sfo(sfo), path.stem, content[7:16] if len(content) >= 16 and content[6] == "-" else "")
    return game if read_sfo(sfo) else replace(game, extra="package")        # a game or an update: it does not say


def _read(path: Path) -> Game | None:
    suffix = path.suffix.lower()
    if _is(Path.is_dir, path):
        try:
            sfo = read_sfo((path / SFO).read_bytes())
        except OSError:
            return None
    elif suffix == PACKAGE:
        return _package(path)
    elif suffix in ARCHIVES:
        sfo = read_sfo(_inside(path, SFO))
    else:
        return None
    return _game(path, sfo, path.stem) if sfo else None


_known: dict[tuple[str, str], Game | None] = {}     # each file read once while it stays the same


def _remembered(path: Path) -> Game | None:
    key = (os.path.normcase(str(path)), stamp(path))
    if key not in _known:
        _known[key] = _read(path)
    return _known[key]


def extra_of(path: Path) -> str:
    """"update", "add-on" or "package" for what waits at *path*; "" for a game."""
    game = _remembered(path)
    return game.extra if game is not None else ""


def waiting(folders: list[Path], skip: str) -> list[Game]:
    """What is in the game folders and up to DEPTH folders below them, not in a folder named *skip* right below one.
    Nothing below a dumped game's folder is looked at. A file that holds no PS Vita game is left out."""
    found: dict[str, Game] = {}

    def look(folder: Path, left: int, top: bool) -> None:
        for entry in _entries(folder):
            if _is(Path.is_dir, entry) and not is_dump(entry):
                if left > 0 and not entry.name.startswith(".") and not (top and entry.name.lower() == skip.lower()):
                    look(entry, left - 1, False)
                continue
            if not is_dump(entry) and entry.suffix.lower() not in (*ARCHIVES, PACKAGE):
                continue
            if (game := _remembered(entry)) is not None:
                found.setdefault(os.path.normcase(str(entry)), game)

    for folder in folders:
        look(folder, DEPTH, True)
    return list(found.values())
