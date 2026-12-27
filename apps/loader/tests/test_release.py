# SPDX-License-Identifier: GPL-3.0-or-later
"""A pinned release of an emulator (engines/release.py) and what each emulator adds: the download checked against the pin,
the unpacking, the portable mode, the record, and Remove keeping what the player made. The real downloads only with
WPS_LIVE_DOWNLOAD=1."""

from __future__ import annotations

import hashlib
import io
import os
import shutil
import subprocess
import sys
import zipfile
from dataclasses import replace
from pathlib import Path

import pytest

from game_loader.engines import ENGINES, EngineError, pcsx2_install, ppsspp_install, release

PSP, PS2 = ppsspp_install.RELEASE, pcsx2_install.RELEASE
FILES = {PSP.exe: b"ppsspp program", "assets/ppge_atlas.zim": b"zim", "assets/lang/en_US.ini": b"[x]"}
TAR = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"


def zip_bytes(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return buffer.getvalue()


def install(home: Path, data: bytes, how=ppsspp_install.install, **more) -> str:
    def download(url: str, dest: Path, progress) -> None:
        dest.write_bytes(data)
        progress(len(data))
    return how(home, download=download, expected=hashlib.sha256(data).hexdigest(), **more)


def left(home: Path) -> list[str]:
    return sorted(p.relative_to(home).as_posix() for p in home.rglob("*") if p.is_file())


def test_the_pins():
    assert PSP.url == f"https://github.com/hrydgard/ppsspp/releases/download/v{PSP.version}/PPSSPP-v{PSP.version}-Windows-x64.zip"
    assert PS2.url == f"https://github.com/PCSX2/pcsx2/releases/download/v{PS2.version}/pcsx2-v{PS2.version}-windows-x64-Qt.7z"
    for engine in ENGINES:
        assert len(engine.release.sha256) == 64 and engine.release.folder.startswith("windows-portable-")


def test_install_and_its_record(tmp_path):
    home, got, said, data = tmp_path / "emulator", [], [], zip_bytes(FILES)
    assert install(home, data, progress=got.append, say=said.append) == PSP.version == PSP.installed(home)
    assert got == [len(data)] and said == ["Checking the download…", "Unpacking…"]
    assert sorted(PSP.record(home)["files"]) == sorted(FILES) and not list(tmp_path.glob("*.part"))
    assert ppsspp_install.memstick(home).is_dir()


def test_an_installed_txt_would_move_the_memory_stick_and_goes(tmp_path):
    install(tmp_path / "e", zip_bytes({**FILES, ppsspp_install.PORTABLE_OFF: b""}))
    assert not (tmp_path / "e" / ppsspp_install.PORTABLE_OFF).exists()


def test_a_download_that_is_not_the_pinned_release_is_refused(tmp_path):
    with pytest.raises(EngineError, match="SHA-256 differs"):
        ppsspp_install.install(tmp_path / "e", download=lambda url, dest, progress: dest.write_bytes(b"changed"))
    assert PSP.installed(tmp_path / "e") == "" and not list(tmp_path.glob("*.part"))


def test_a_failed_download_says_why(tmp_path):
    def offline(url: str, dest: Path, progress) -> None:
        raise OSError("getaddrinfo failed")
    with pytest.raises(EngineError, match="getaddrinfo failed"):
        ppsspp_install.install(tmp_path / "e", download=offline)


def test_an_archive_that_is_no_zip_or_leaves_its_folder_is_refused(tmp_path):
    with pytest.raises(EngineError, match="could not be read"):
        install(tmp_path / "a", b"not a zip at all")
    with pytest.raises(EngineError, match="outside its folder"):
        install(tmp_path / "b", zip_bytes({**FILES, "../evil.txt": b"x"}))
    assert not (tmp_path / "evil.txt").exists() and PSP.installed(tmp_path / "b") == ""
    with pytest.raises(EngineError, match="has no PPSSPPWindows64.exe"):
        install(tmp_path / "c", zip_bytes({"assets/x": b"x"}))


def test_remove_keeps_what_the_player_made(tmp_path):
    home = tmp_path / "emulator"
    install(home, zip_bytes(FILES))
    save = home / "memstick" / "PSP" / "SAVEDATA" / "ULUS10041" / "DATA.BIN"
    save.parent.mkdir(parents=True)
    save.write_bytes(b"x")
    PSP.remove(home)
    assert PSP.installed(home) == "" and left(home) == ["memstick/PSP/SAVEDATA/ULUS10041/DATA.BIN"]
    shutil.rmtree(home)
    PSP.remove(home)                                            # nothing there: nothing to do


def test_a_newer_release_is_unpacked_over_the_older(tmp_path):
    home = tmp_path / "emulator"
    install(home, zip_bytes({**FILES, "assets/vfpu/sin.dat": b"only in the older one"}))
    (home / "memstick" / "save").write_bytes(b"mine")
    install(home, zip_bytes({**FILES, PSP.exe: b"a newer program"}))
    assert PSP.program(home).read_bytes() == b"a newer program" and (home / "memstick" / "save").read_bytes() == b"mine"
    PSP.remove(home)
    assert left(home) == ["memstick/save"]                      # the older release's own file is gone too


@pytest.mark.skipif(sys.platform != "win32" or not TAR.is_file(), reason="Windows' tar.exe unpacks the 7z")
def test_pcsx2_from_its_7z_in_portable_mode_and_removed(tmp_path):
    source = tmp_path / "source"
    (source / "resources").mkdir(parents=True)
    (source / PS2.exe).write_bytes(b"pcsx2 program")
    (source / "resources" / "GameIndex.yaml").write_bytes(b"#")
    archive = tmp_path / "t.7z"
    subprocess.run([str(TAR), "--format", "7zip", "-cf", str(archive), PS2.exe, "resources"], cwd=source, check=True)
    home = tmp_path / "emulator"
    assert install(home, archive.read_bytes(), pcsx2_install.install) == PS2.version
    assert (home / pcsx2_install.MARKER).is_file() and sorted(PS2.record(home)["files"]) == [
        PS2.exe, "resources/GameIndex.yaml"]
    for made in ("bios/a.bin", "memcards/Mcd001.ps2", "inis/PCSX2.ini"):
        (home / made).parent.mkdir()
        (home / made).write_bytes(b"x")
    pcsx2_install.remove(home)
    assert left(home) == ["bios/a.bin", "inis/PCSX2.ini", "memcards/Mcd001.ps2"]
    with pytest.raises(EngineError, match="could not be unpacked"):
        install(home, b"not a 7z", pcsx2_install.install)


def test_an_emulator_that_replaced_itself(tmp_path):
    home = tmp_path / "emulator"
    install(home, zip_bytes(FILES))
    assert not PSP.replaced(home)
    PSP.program(home).write_bytes(b"a newer build from its own updater")
    assert PSP.replaced(home) and PSP.installed(home)
    record = home / release.RECORD                              # the record of a manager without the size
    record.write_text('{"version": "1.20.4", "files": []}')
    assert not PSP.replaced(home)


def test_running_looks_for_this_folders_emulator(tmp_path, monkeypatch):
    assert not PSP.running(tmp_path)
    own = replace(PSP, exe=Path(sys.executable).name)
    monkeypatch.setattr(release, "processes", lambda name: [str(tmp_path / name).upper()])
    assert own.running(tmp_path) and not own.running(tmp_path / "other")


@pytest.mark.skipif(os.environ.get("WPS_LIVE_DOWNLOAD") != "1", reason="the real downloads: WPS_LIVE_DOWNLOAD=1")
@pytest.mark.parametrize("kind", ENGINES)
def test_the_real_release(tmp_path, kind):
    engine = kind(tmp_path / "emulator", user_home=tmp_path / "me", drives=lambda: [])
    assert engine.install(lambda got: None, lambda text: None) == engine.version == engine.installed()
