# SPDX-License-Identifier: GPL-3.0-or-later
"""What RPCS3 has to install before a game can start, and what it says of it.

* A package (.pkg): a game bought digitally, a game's update, or an add-on. Its header names it, unencrypted (unpkg.h): the
  content ID with the title ID in it, the content type, and the PATCH flag of an update. The game's title is encrypted, so
  a package is named after its file, or after its game when that is there.
* A license (.rap or .edat) of a game bought digitally. RPCS3 copies it into dev_hdd0\\home\\<user>\\exdata.
* The PS3's firmware (PS3UPDAT.PUP), which comes from Sony and goes into dev_flash.

RPCS3 writes what it did in its log, as "GUI:" lines (main_window.cpp). The reading is RPCS3 Manager's (its userdata.py)."""

from __future__ import annotations

import os
import re
import struct
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from .given import stamp

PACKAGE = ".pkg"
LICENSES = (".rap", ".edat")
DEPTH = 5                               # how far below a game folder is looked, as for a disc game
PKG_MAGIC = b"\x7fPKG"
CONTENT_TYPE, PACKAGE_TYPE = 0x2, 0x3   # the metadata items read here
EXTRA_DATA, PATCH_FLAG = 0x4, 0x10      # the content type of game data; in the package type: an update
PUP_MAGIC = b"SCEUF\0\0\0"
PUP_VERSION = 0x100                     # the file in a PUP that holds its version's text
_INSTALLED = re.compile(r"GUI: Successfully installed .* \(title_id=[^,]*, title=.*, version=[^)]*\)\.$", re.MULTILINE)
_FIRMWARE = re.compile(r"GUI: Successfully installed PS3 firmware version ")
_ERROR = re.compile(r"^\S+E \S+ GUI: (.*)$", re.MULTILINE)       # an error line starts with a middle dot and E


@dataclass(frozen=True)
class Package:
    path: Path
    title_id: str = ""
    extra: str = ""                     # "update" or "add-on"; "" for a game


def read_package(path: Path) -> Package | None:
    """The package in *path*; None for a file that is no PS3 package or cannot be read."""
    try:
        with path.open("rb") as file:
            head = file.read(0x80)
            if len(head) < 0x80 or head[:4] != PKG_MAGIC:
                return None
            at, count = struct.unpack_from(">II", head, 8)
            content_id = head[0x30:0x60].split(b"\0", 1)[0].decode("ascii", "replace")
            file.seek(at)
            kind = flags = 0
            for _ in range(min(count, 64)):
                item, size = struct.unpack(">II", file.read(8))
                data = file.read(min(size, 0x1000))
                if item == CONTENT_TYPE and size == 4:
                    kind = struct.unpack(">I", data)[0]
                elif item == PACKAGE_TYPE and size == 4:
                    flags = struct.unpack(">I", data)[0]
    except (OSError, struct.error):
        return None
    return Package(path, content_id[7:16], "update" if flags & PATCH_FLAG else "add-on" if kind == EXTRA_DATA else "")


def _files(root: Path, depth: int) -> Iterator[Path]:
    """The packages and licenses in *root* and below it, never inside a disc game."""
    try:
        entries = sorted(os.scandir(root), key=lambda e: e.name.lower())
    except OSError:
        return
    for entry in entries:
        try:
            if entry.is_dir(follow_symlinks=False):
                if depth and not entry.name.startswith(".") and entry.name not in ("PS3_GAME", "USRDIR"):
                    yield from _files(Path(entry.path), depth - 1)
            elif entry.name.lower().endswith((PACKAGE, *LICENSES)):
                yield Path(entry.path)
        except OSError:
            continue


def parts(path: Path) -> list[Path]:
    """The files of a package: a large one can be split in Game_00.pkg, Game_01.pkg and so on. RPCS3 is given the first."""
    files = [path]
    if path.stem.endswith("_00"):
        while (more := path.with_name(f"{path.stem[:-3]}_{len(files):02d}{path.suffix}")).is_file():
            files.append(more)
    return files


_known: dict[tuple[str, str], Package | None] = {}      # a package's header, read once while the file stays the same


def found(folders: list[Path]) -> tuple[list[Package], list[Path]]:
    """(the packages, the licenses) in the game folders."""
    packages, licenses = [], []
    for path in (path for folder in folders for path in _files(folder, DEPTH)):
        if path.suffix.lower() != PACKAGE:
            licenses.append(path)
            continue
        key = (os.path.normcase(str(path)), stamp(path))
        if key not in _known:
            _known[key] = read_package(path)
        if (package := _known[key]) is not None:
            packages.append(package)
    return packages, licenses


def kept_licenses(hdd0: Path) -> set[str]:
    """The names of the licenses RPCS3 has, in small letters."""
    try:
        return {path.name.casefold() for path in (hdd0 / "home").glob("*/exdata/*")}
    except OSError:
        return set()


# The firmware

def firmware_version(dev_flash: Path) -> str:
    """The installed firmware's version ("4.92"), "" without one. version.txt starts with "release:04.9200:"."""
    try:
        text = (dev_flash / "vsh" / "etc" / "version.txt").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    version = re.match(r"[^:]*:\s*0*(\d+)\.(\d\d)(\d*?)0*\s*:", text)
    return f"{version[1]}.{version[2]}{version[3]}" if version else ""


def pup_version(path: Path) -> str:
    """The version of the firmware in a .PUP file ("4.92"), as RPCS3 reads it. "" for a file that is no PUP."""
    try:
        with path.open("rb") as file:
            head = file.read(48)
            if len(head) < 48 or head[:8] != PUP_MAGIC:
                return ""
            for _ in range(min(struct.unpack_from(">Q", head, 24)[0], 256)):
                entry, at, length = struct.unpack(">QQQ8x", file.read(32))
                if entry == PUP_VERSION:
                    file.seek(at)
                    return file.read(min(length, 64)).decode("ascii", "replace").split("\n", 1)[0].strip()
    except (OSError, struct.error):
        pass
    return ""


# RPCS3's log

def installed(log: str) -> bool:
    """Whether RPCS3 installed the package it was given."""
    return _INSTALLED.search(log) is not None


def firmware_problem(log: str) -> str:
    """Why RPCS3 did not install the firmware: its last error; "" when it did, or says nothing."""
    errors = [] if _FIRMWARE.search(log) else _ERROR.findall(log)
    return errors[-1].strip().rstrip(".") if errors else ""
