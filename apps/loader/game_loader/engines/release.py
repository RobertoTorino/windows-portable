# SPDX-License-Identifier: GPL-3.0-or-later
"""One pinned release of an emulator, the same for every engine: downloaded from GitHub, checked against the SHA-256 this
version of the app was tried with, unpacked into one folder and recorded there. A newer emulator comes with a new version
of the app.

The folder is the one the suite always had for the emulator, so the saves stay where they are (owner, 26-12-2026). The emulator keeps
its settings and saves in it too (its portable mode), so a newer release is unpacked over the older one. installed.json
records the version, the program's size and the files the archive brought. Remove deletes only those files."""

from __future__ import annotations

import ctypes
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from bc250_core.platform import NO_WINDOW, suite_data

from .. import APP_ID, SUITE, __version__
from .base import EngineError

RECORD = "installed.json"
CHUNK = 1 << 20
TIMEOUT = 30

Progress = Callable[[int], None]                        # bytes so far
Download = Callable[[str, Path, Progress], None]
Extract = Callable[[Path, Path], list[str]]             # archive, folder -> the files it brought (relative, "/")


def http_download(url: str, dest: Path, progress: Progress) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": f"{APP_ID}/{__version__}"})
    got = 0
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response, dest.open("wb") as out:
        while chunk := response.read(CHUNK):
            out.write(chunk)
            got += len(chunk)
            progress(got)


def zip_extract(archive: Path, folder: Path) -> list[str]:
    """Unpack *archive* into *folder*; the files it brought. A name that would land outside the folder (an absolute
    path, "..") stops it before anything is written."""
    try:
        with zipfile.ZipFile(archive) as zf:
            names = [info.filename for info in zf.infolist() if not info.is_dir()]
            for name in names:
                parts = PurePosixPath(name.replace("\\", "/")).parts
                if not parts or parts[0] in ("/", "") or ".." in parts or ":" in parts[0]:
                    raise EngineError(f"the archive holds a file outside its folder: {name}")
            zf.extractall(folder)
    except (zipfile.BadZipFile, EOFError) as error:
        raise EngineError(f"the archive could not be read: {error}") from error
    return names


def tar_extract(archive: Path, folder: Path) -> list[str]:
    """Unpack *archive* (a .7z) into *folder* with Windows' own tar.exe (bsdtar); the files it brought."""
    tar = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
    if sys.platform != "win32" or not tar.is_file():
        tar = Path(shutil.which("bsdtar") or shutil.which("tar") or "tar")

    def run(*args: str) -> str:
        done = subprocess.run([str(tar), *args], capture_output=True, text=True,
                              creationflags=NO_WINDOW if sys.platform == "win32" else 0)
        if done.returncode != 0:
            raise EngineError(f"the archive could not be unpacked: {done.stderr.strip() or done.returncode}")
        return done.stdout
    names = run("-tf", str(archive))
    run("-xf", str(archive), "-C", str(folder))
    return [name.rstrip("/") for name in names.splitlines() if name and not name.endswith("/")]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class Release:
    name: str                           # the emulator: "PPSSPP"
    folder: str                         # its folder in the suite's data: "windows-portable-ppsspp"
    version: str
    url: str
    sha256: str
    size: int                           # bytes
    exe: str
    extract: Extract = zip_extract

    def default_home(self) -> Path:
        return suite_data(SUITE) / self.folder / "emulator"

    def program(self, home: Path) -> Path:
        return home / self.exe

    def record(self, home: Path) -> dict:
        """What install() recorded: {"version", "exe_size", "files"}; {} when nothing is installed."""
        try:
            data = json.loads((home / RECORD).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def installed(self, home: Path) -> str:
        """The installed version; "" when the emulator is not installed or its program is gone."""
        version = str(self.record(home).get("version") or "")
        return version if version and self.program(home).is_file() else ""

    def replaced(self, home: Path) -> bool:
        """The emulator's own updater put another build there: the program is not the size install() recorded."""
        size = self.record(home).get("exe_size")
        try:
            return bool(size and self.installed(home)) and self.program(home).stat().st_size != size
        except OSError:
            return False

    def install(self, home: Path, progress: Progress = lambda got: None, say: Callable[[str], None] = lambda text: None,
                download: Download = http_download, expected: str = "") -> str:
        """Download the release, check it, unpack it into *home* and record it; its version. What the player made stays.
        *expected* is the tests'."""
        home.mkdir(parents=True, exist_ok=True)
        before = self.record(home).get("files") or []   # what only an older release brought, Remove deletes too
        asset = self.url.rsplit("/", 1)[-1]
        part = home.parent / f"{asset}.part"
        try:
            download(self.url, part, progress)
            say("Checking the download…")
            if sha256(part) != (expected or self.sha256):
                raise EngineError(f"{asset} is not the release this app was tried with (its SHA-256 differs)")
            say("Unpacking…")
            files = self.extract(part, home)
        except OSError as error:
            raise EngineError(str(getattr(error, "reason", "") or error) or type(error).__name__) from error
        finally:
            part.unlink(missing_ok=True)
        if not self.program(home).is_file():
            raise EngineError(f"the release has no {self.exe}")
        data = {"version": self.version, "exe_size": self.program(home).stat().st_size, "files": sorted({*before, *files})}
        (home / RECORD).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        return self.version

    def remove(self, home: Path, *more: str) -> None:
        """Delete what the archive brought, the record and *more* (files the engine added), then the folders that are
        empty; the settings and the saves stay."""
        for name in [*(self.record(home).get("files") or []), *more, RECORD]:
            path = home / name
            if path.is_file():
                path.unlink()
        for folder in sorted((p for p in home.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
            _rmdir(folder)
        _rmdir(home)

    def running(self, home: Path) -> bool:
        """Whether this folder's emulator runs, not another copy of it. It writes its settings back when it closes, so
        the app writes none meanwhile."""
        target = os.path.normcase(str(self.program(home)))
        return any(os.path.normcase(path) == target for path in processes(self.exe))


def _rmdir(folder: Path) -> None:
    try:
        folder.rmdir()                                  # only when empty
    except OSError:
        pass


class _Entry(ctypes.Structure):                 # PROCESSENTRY32W
    _fields_ = [("size", ctypes.c_ulong), ("usage", ctypes.c_ulong), ("pid", ctypes.c_ulong),
                ("heap", ctypes.c_size_t), ("module", ctypes.c_ulong), ("threads", ctypes.c_ulong),
                ("parent", ctypes.c_ulong), ("priority", ctypes.c_long), ("flags", ctypes.c_ulong),
                ("exe", ctypes.c_wchar * 260)]


def processes(name: str) -> list[str]:
    """The programs' paths of the running processes named *name*; [] off Windows. A process
    whose path cannot be read (another user's) counts with ""."""
    if sys.platform != "win32":
        return []
    k32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
    k32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
    k32.OpenProcess.restype = ctypes.c_void_p
    snapshot = k32.CreateToolhelp32Snapshot(0x2, 0)    # TH32CS_SNAPPROCESS
    if not snapshot or snapshot == ctypes.c_void_p(-1).value:
        return []
    found = []
    try:
        entry = _Entry()
        entry.size = ctypes.sizeof(_Entry)
        more = k32.Process32FirstW(ctypes.c_void_p(snapshot), ctypes.byref(entry))
        while more:
            if entry.exe.lower() == name.lower():
                path = ""
                handle = k32.OpenProcess(0x1000, False, entry.pid)     # PROCESS_QUERY_LIMITED_INFORMATION
                if handle:
                    buffer, size = ctypes.create_unicode_buffer(1024), ctypes.c_ulong(1024)
                    if k32.QueryFullProcessImageNameW(ctypes.c_void_p(handle), 0, buffer, ctypes.byref(size)):
                        path = buffer.value
                    k32.CloseHandle(ctypes.c_void_p(handle))
                found.append(path)
            more = k32.Process32NextW(ctypes.c_void_p(snapshot), ctypes.byref(entry))
    finally:
        k32.CloseHandle(ctypes.c_void_p(snapshot))
    return found
