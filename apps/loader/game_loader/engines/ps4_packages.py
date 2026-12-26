# SPDX-License-Identifier: GPL-3.0-or-later
"""PS4 packages (.pkg) and their unpacking (pkgxtractor\\) into the folders shadPS4 loads.

A game goes in a folder named by its title ID beside its package. An update goes beside its game, in a folder named like
the game's with -UPDATE. An update without its game is a game with its update in it, so it goes in a folder of its own.

Everything is unpacked in a folder that starts with a dot first, which gets its name when every file is there. So a game
that is not complete is never in the list, and a newer update takes the place of an older one only when it is whole.
shadPS4 keeps add-ons elsewhere, and the app does not unpack them. The rules are shadPS4 Manager's (its extract.py)."""

from __future__ import annotations

import os
import shutil
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from .base import EngineError
from .given import stamp
from .pkgxtractor.pkg import PKG, PKGError, is_pkg_file, sanitize_folder_name
from .ps4_games import version_of, walk
from .vita_games import read_sfo

PACKAGE = ".pkg"
KINDS = {"gd": False, "gp": True}       # the category: a game, or an update
PICTURES = {"icon0.png": 0x1200, "pic1.png": 0x1006}    # their entries in a package
SAY_S = 0.5                             # how often the files done are said


@dataclass(frozen=True)
class Package:
    path: Path
    title: str
    title_id: str
    version: str = ""
    update: bool = False


def read_package(path: Path) -> Package | None:
    """The game or the update in *path*; None for an add-on, and for what is no PS4 package or cannot be read."""
    try:
        if not is_pkg_file(path):
            return None
        with PKG() as pkg:
            pkg.open(path)
            sfo, title_id = read_sfo(pkg.sfo), pkg.title_id.strip()
    except (PKGError, OSError):
        return None
    kind = KINDS.get(str(sfo.get("CATEGORY") or "").lower())
    if kind is None or not title_id:
        return None
    return Package(path, " ".join(str(sfo.get("TITLE") or "").split()) or path.stem, title_id, version_of(sfo), kind)


_known: dict[tuple[str, str], Package | None] = {}      # a package's header, read once while the file stays the same


def known(path: Path) -> Package | None:
    key = (os.path.normcase(str(path)), stamp(path))
    if key not in _known:
        _known[key] = read_package(path)
    return _known[key]


def found(folders: list[Path]) -> list[Package]:
    """The packages of games and updates in the game folders."""
    paths = [path for folder in folders for path in walk(folder, lambda name: name.endswith(PACKAGE))]
    return [package for path in paths if (package := known(path)) is not None]


def newer(version: str, than: str) -> bool:
    """Whether "01.05" is newer than "01.00"."""
    def numbers(text: str) -> list[int]:
        return [int(part) if part.isdigit() else 0 for part in text.split(".")]
    return numbers(version) > numbers(than)


def picture(path: Path, name: str) -> bytes | None:
    pkg = PKG()
    pkg.path = path
    try:
        return pkg.get_entry_data_by_id(PICTURES[name])
    except (PKGError, OSError):
        return None


def folder_for(package: Package) -> Path:
    return package.path.parent / sanitize_folder_name(package.title_id)


def unpack(package: Package, folder: Path, say: Callable[[str], None], replace: bool = False) -> None:
    """*package* in *folder*, whole or not at all. *replace*: an older update there goes. EngineError says why not."""
    if not replace and _full(folder):
        raise EngineError(f"{folder.name} is already in {folder.parent.name}. Move or delete that folder first")
    work, old = folder.with_name(f".{folder.name}.new"), folder.with_name(f".{folder.name}.old")
    try:
        _clear(work)
        size, free = package.path.stat().st_size, shutil.disk_usage(folder.parent).free
        if free < size:
            raise EngineError(f"it needs about {size / 1e9:.1f} GB, and there is {free / 1e9:.1f} GB free")
        _write(package.path, work, say)
        _clear(old)
        if folder.exists():
            folder.rename(old)
        work.rename(folder)
        _clear(old)
    except OSError as error:
        raise EngineError(str(error.strerror or error)) from error
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _write(path: Path, folder: Path, say: Callable[[str], None]) -> None:
    folder.mkdir()
    said = 0.0
    with PKG() as pkg:
        try:
            pkg.extract(path, folder)
            for at in range(pkg.num_files):
                if time.monotonic() - said >= SAY_S:
                    said = time.monotonic()
                    say(f"{at + 1} of {pkg.num_files} files")
                good, why = pkg.can_extract_file(at)
                if not good:
                    raise PKGError(why)
                pkg.extract_files(at)
        except OSError:
            raise
        except Exception as error:  # noqa: BLE001  (a damaged package can fail anywhere in the reading)
            raise EngineError(f"the package may be damaged or not complete ({error})") from error


def _full(folder: Path) -> bool:
    try:
        return folder.exists() and (not folder.is_dir() or any(folder.iterdir()))
    except OSError:
        return True


def _clear(folder: Path) -> None:
    if folder.exists():
        shutil.rmtree(folder)
