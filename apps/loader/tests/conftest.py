# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared fixtures: an offscreen QApplication with bc250_core from the checkout, and the settings and the suite's folders
in a temp folder (never Windows' registry); and, as PPSSPP Manager's tests make them, PSP games made
here: a PARAM.SFO written in the PSP's layout, disc images (a small ISO 9660 with /PSP_GAME, and the same ISO as a
CSO), EBOOT.PBPs and PPSSPP's memory stick, PS2 discs (an ISO with a SYSTEM.CNF), and XBOX 360
games as Xenia Manager's tests make them (a disc image, an XEX, a package)."""

from __future__ import annotations

import gc
import os
import struct
import sys
import hashlib
import zipfile
import zlib
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
CORE = Path(__file__).resolve().parents[3] / "core"
if str(CORE) not in sys.path:
    sys.path.insert(0, str(CORE))           # bc250_core from the checkout, as a release bundles it
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SECTOR = 2048


def make_sfo(fields: dict[str, str | int]) -> bytes:
    """A PARAM.SFO: header, one 16-byte index entry per field, the key table, then the data table."""
    keys = b"".join(name.encode() + b"\0" for name in fields)
    keys += b"\0" * (-len(keys) % 4)
    index, data, key_at = b"", b"", 0
    for name, value in fields.items():
        if isinstance(value, int):
            raw, kind, room = struct.pack("<I", value), 0x0404, 4
        else:
            raw = value.encode() + b"\0"
            kind, room = 0x0204, len(raw) + (-len(raw) % 4)
        index += struct.pack("<HHIII", key_at, kind, len(raw), room, len(data))
        data += raw + b"\0" * (room - len(raw))
        key_at += len(name) + 1
    key_start = 20 + len(index)
    return b"\0PSF" + struct.pack("<4I", 0x101, key_start, key_start + len(keys), len(fields)) + index + keys + data


def game_sfo(title: str = "Game", disc_id: str = "ULUS10001", version: str = "1.00",
             category: str = "UG") -> bytes:
    return make_sfo({"BOOTABLE": 1, "CATEGORY": category, "DISC_ID": disc_id, "DISC_VERSION": version,
                     "TITLE": title})


def _png(size: tuple[int, int], color: str) -> bytes:
    from PyQt6.QtCore import QBuffer, QByteArray, QIODevice
    from PyQt6.QtGui import QColor, QImage
    image = QImage(*size, QImage.Format.Format_ARGB32)
    image.fill(QColor(color))
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(data)


def game_pictures() -> dict[str, bytes]:
    """The game's own pictures at the PSP's sizes: ICON0.PNG red, PIC1.PNG green."""
    return {"ICON0.PNG": _png((144, 80), "#ff0000"), "PIC1.PNG": _png((480, 272), "#00ff00")}


def _record(name: bytes, sector: int, size: int, directory: bool) -> bytes:
    """One ISO 9660 directory record, both byte orders in place."""
    length = 33 + len(name)
    length += length % 2
    record = bytearray(length)
    record[0] = length
    struct.pack_into("<I", record, 2, sector)
    struct.pack_into(">I", record, 6, sector)
    struct.pack_into("<I", record, 10, size)
    struct.pack_into(">I", record, 14, size)
    record[25] = 2 if directory else 0
    record[32] = len(name)
    record[33:33 + len(name)] = name
    return bytes(record)


def iso_bytes(files: dict[str, bytes], root_name: bytes = b"PSP_GAME") -> bytes:
    """A small ISO 9660: the volume descriptor, a root directory with one folder (*root_name*), and *files* in it
    (PARAM.SFO, pictures). UMD video would have UMD_VIDEO as the folder."""
    sectors: dict[int, bytes] = {}
    root_dir, game_dir = 18, 19
    at = 20
    records = [_record(b"\0", game_dir, SECTOR, True), _record(b"\x01", root_dir, SECTOR, True)]
    for name, data in files.items():
        records.append(_record(name.encode() + b";1", at, len(data), False))
        for n in range(0, max(len(data), 1), SECTOR):
            sectors[at] = data[n:n + SECTOR]
            at += 1
    sectors[game_dir] = b"".join(records)
    sectors[root_dir] = b"".join([_record(b"\0", root_dir, SECTOR, True), _record(b"\x01", root_dir, SECTOR, True),
                                  _record(root_name, game_dir, SECTOR, True)])
    pvd = bytearray(SECTOR)
    pvd[0] = 1
    pvd[1:6] = b"CD001"
    pvd[156:156 + 34] = _record(b"\0", root_dir, SECTOR, True)
    sectors[16] = bytes(pvd)
    sectors[17] = b"\xff" + b"CD001"                    # the terminator
    image = bytearray((max(sectors) + 1) * SECTOR)
    for n, data in sectors.items():
        image[n * SECTOR:n * SECTOR + len(data)] = data
    return bytes(image)


def cso_bytes(iso: bytes, align: int = 0) -> bytes:
    """The ISO as a CSO v1: each 2048-byte block deflated, or stored as it is (the top bit) when deflate does not
    make it smaller."""
    blocks = [iso[n:n + SECTOR] for n in range(0, len(iso), SECTOR)]
    index: list[int] = []
    body = b""
    start = 24 + 4 * (len(blocks) + 1)
    start += -start % (1 << align)
    for block in blocks:
        packed = zlib.compress(block, 9)[2:-4]          # raw deflate: no zlib header or checksum
        plain = len(packed) >= len(block)
        at = start + len(body)
        index.append((at >> align) | (0x80000000 if plain else 0))
        data = block if plain else packed
        body += data + b"\0" * (-len(data) % (1 << align))
    index.append((start + len(body)) >> align)
    header = struct.pack("<4sIQIBBH", b"CISO", 24, len(iso), SECTOR, 1, align, 0)
    return header + struct.pack(f"<{len(index)}I", *index) + b"\0" * (start - 24 - 4 * len(index)) + body


def pbp_bytes(sfo: bytes, icon0: bytes = b"", pic1: bytes = b"") -> bytes:
    """An EBOOT.PBP: the magic, a version, eight offsets and the parts (the program a stub)."""
    parts = [sfo, icon0, b"", b"", pic1, b"", b"DATA.PSP", b"DATA.PSAR"]
    offsets, at = [], 40
    for part in parts:
        offsets.append(at)
        at += len(part)
    return b"\0PBP" + struct.pack("<I", 0x10000) + struct.pack("<8I", *offsets) + b"".join(parts)


def make_disc(path: Path, title: str = "Game", disc_id: str = "ULUS10001", version: str = "1.00",
              pictures: bool = False, cso: bool = False) -> Path:
    """A disc image on disk: an ISO with /PSP_GAME/PARAM.SFO (and the pictures), or the same as a CSO."""
    files = {"PARAM.SFO": game_sfo(title, disc_id, version)}
    if pictures:
        files.update(game_pictures())
    iso = iso_bytes(files)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(cso_bytes(iso) if cso else iso)
    return path


def make_pbp(folder: Path, title: str = "Homebrew", disc_id: str = "", version: str = "1.00",
             category: str = "MG", pictures: bool = False) -> Path:
    """A memory stick game: its folder with an EBOOT.PBP. Returns the EBOOT.PBP."""
    folder.mkdir(parents=True, exist_ok=True)
    art = game_pictures() if pictures else {}
    pbp = folder / "EBOOT.PBP"
    pbp.write_bytes(pbp_bytes(make_sfo({"BOOTABLE": 1, "CATEGORY": category, "DISC_ID": disc_id,
                                        "DISC_VERSION": version, "TITLE": title}),
                              art.get("ICON0.PNG", b""), art.get("PIC1.PNG", b"")))
    return pbp


def make_memstick(stick: Path) -> Path:
    """PPSSPP's memory stick as it leaves it: the PSP's layout."""
    for name in ("PSP/GAME", "PSP/SAVEDATA", "PSP/SYSTEM"):
        (stick / name).mkdir(parents=True, exist_ok=True)
    return stick


def ps2_iso_bytes(files: dict[str, bytes]) -> bytes:
    """A small ISO 9660 with *files* in its root directory, as a PS2 DVD holds SYSTEM.CNF."""
    sectors: dict[int, bytes] = {}
    root_dir = 18
    at = 19
    records = [_record(b"\0", root_dir, SECTOR, True), _record(b"\x01", root_dir, SECTOR, True)]
    for name, data in files.items():
        records.append(_record(name.encode() + b";1", at, len(data), False))
        for n in range(0, max(len(data), 1), SECTOR):
            sectors[at] = data[n:n + SECTOR]
            at += 1
    sectors[root_dir] = b"".join(records)
    pvd = bytearray(SECTOR)
    pvd[0] = 1
    pvd[1:6] = b"CD001"
    pvd[156:156 + 34] = _record(b"\0", root_dir, SECTOR, True)
    sectors[16] = bytes(pvd)
    sectors[17] = b"\xff" + b"CD001"                    # the terminator
    image = bytearray((max(sectors) + 1) * SECTOR)
    for n, data in sectors.items():
        image[n * SECTOR:n * SECTOR + len(data)] = data
    return bytes(image)


def system_cnf(boot: str = "cdrom0:\\SLUS_123.45;1", version: str = "1.00") -> bytes:
    return f"BOOT2 = {boot}\r\nVER = {version}\r\nVMODE = NTSC\r\n".encode()


def make_ps2_disc(path: Path, serial_file: str = "SLUS_123.45", version: str = "1.00") -> Path:
    """A PS2 disc image on disk: an ISO whose SYSTEM.CNF boots *serial_file*."""
    path.parent.mkdir(parents=True, exist_ok=True)
    files = {"SYSTEM.CNF": system_cnf(f"cdrom0:\\{serial_file};1", version)}
    path.write_bytes(ps2_iso_bytes(files))
    return path


def make_bios(folder: Path, name: str = "SCPH-70012.bin") -> Path:
    """A BIOS dump, with a file that a dump brings beside it."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(b"\0" * 64)
    (folder / name).with_suffix(".nvm").write_bytes(b"\0" * 16)
    return folder / name


def make_x360_disc(path: Path, partition: int = 0) -> Path:
    """An XBOX 360 disc image: "MICROSOFT*XBOX*MEDIA" in sector 32 of a game partition at *partition* (a sparse
    file where the file system makes one)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as file:
        file.seek(partition + 32 * 2048)
        file.write(b"MICROSOFT*XBOX*MEDIA" + b"\0" * 2028)
    return path


def xex_bytes(title_id: int = 0x4D5307E6) -> bytes:
    """An XEX's start: the XEX2 header with two optional headers, the second the execution info."""
    data = bytearray(0x100)
    data[0:4] = b"XEX2"
    struct.pack_into(">I", data, 0x14, 2)
    struct.pack_into(">II", data, 0x18, 0x00010001, 0)
    struct.pack_into(">II", data, 0x20, 0x00040006, 0x80)
    struct.pack_into(">I", data, 0x80 + 0xC, title_id)
    return bytes(data)


def make_xex(path: Path, title_id: int = 0x4D5307E6) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(xex_bytes(title_id))
    return path


def package_bytes(name: str = "Halo 3", content_type: int = 0x00007000, title_id: int = 0x4D5307E6,
                  magic: bytes = b"LIVE") -> bytes:
    """An STFS package's header: its magic, content type, title ID and name (UTF-16, big-endian)."""
    data = bytearray(0xB000)
    data[0:4] = magic
    struct.pack_into(">I", data, 0x344, content_type)
    struct.pack_into(">I", data, 0x360, title_id)
    encoded = name.encode("utf-16-be")
    data[0x411:0x411 + len(encoded)] = encoded
    return bytes(data)


def make_package(folder: Path, name: str = "Halo 3", content_type: int = 0x00007000, title_id: int = 0x4D5307E6,
                 file: str = "A1B2C3D4E5F6") -> Path:
    """A package as the console keeps it: <title ID>/<content type>/<file>."""
    path = folder / f"{title_id:08X}" / f"{content_type:08X}" / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(package_bytes(name, content_type, title_id))
    return path


def vita_sfo(title: str, title_id: str, category: str = "gd") -> bytes:
    return make_sfo({"APP_VER": "01.00", "CATEGORY": category, "STITLE": title[:10], "TITLE": title, "TITLE_ID": title_id})


def make_vpk(path: Path, title: str, title_id: str, category: str = "gd", icon: bytes = b"") -> Path:
    """A .vpk (or .zip: the same archive) of a dumped PS Vita game."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("eboot.bin", b"SCE\0")
        archive.writestr("sce_sys/param.sfo", vita_sfo(title, title_id, category))
        if icon:
            archive.writestr("sce_sys/icon0.png", icon)
    return path


def make_dump(folder: Path, title: str, title_id: str) -> Path:
    """A dumped PS Vita game's folder: eboot.bin and sce_sys\\param.sfo."""
    (folder / "sce_sys").mkdir(parents=True)
    (folder / "eboot.bin").write_bytes(b"SCE\0")
    (folder / "sce_sys" / "param.sfo").write_bytes(vita_sfo(title, title_id))
    return folder


def make_pkg(path: Path, title_id: str, sfo: bytes = b"") -> Path:
    """The head of a PS Vita .pkg: its magic, its table with where param.sfo is, its content ID, and param.sfo."""
    head = bytearray(0x200)
    head[0:4] = b"\x7fPKG"
    struct.pack_into(">II", head, 8, 0x100, 2)
    head[0x30:0x54] = f"UP0001-{title_id}_00-0000000000000000".encode()
    struct.pack_into(">III", head, 0x100, 0x02, 4, 0x15)
    struct.pack_into(">IIII", head, 0x10C, 0x0E if sfo else 0x03, 8, 0x200, len(sfo))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(head) + sfo)
    return path


def make_vita_game(storage: Path, title: str, title_id: str, kind: str = "app") -> Path:
    """A game as Vita3K installs it, in ux0\\app\\<title ID> (or an update in ux0\\patch)."""
    return make_dump(storage / "ux0" / kind / title_id, title, title_id)


def make_firmware(storage: Path, *parts: str) -> None:
    """What Vita3K leaves of the firmware: vs0 and sa0 with something in them."""
    for part in parts or ("vs0", "sa0"):
        (storage / part / "data").mkdir(parents=True, exist_ok=True)


def ps3_sfo(title: str, title_id: str, category: str = "DG", version: str = "01.00") -> bytes:
    return make_sfo({"APP_VER": version, "CATEGORY": category, "TITLE": title, "TITLE_ID": title_id, "VERSION": "01.00"})


def make_ps3_game(content: Path, title: str, title_id: str, category: str = "HG") -> Path:
    """A folder with PARAM.SFO and USRDIR\\EBOOT.BIN, as in RPCS3's dev_hdd0\\game; its EBOOT.BIN."""
    (content / "USRDIR").mkdir(parents=True)
    (content / "PARAM.SFO").write_bytes(ps3_sfo(title, title_id, category))
    (content / "USRDIR" / "EBOOT.BIN").write_bytes(b"SCE\0")
    return content / "USRDIR" / "EBOOT.BIN"


def make_ps3_disc(folder: Path, title: str, title_id: str, sfb: bytes = b".SFB") -> Path:
    """A disc game copied from its disc; its EBOOT.BIN."""
    eboot = make_ps3_game(folder / "PS3_GAME", title, title_id, "DG")
    if sfb:
        (folder / "PS3_DISC.SFB").write_bytes(sfb + b"\0" * 60)
    return eboot


def make_ps3_pkg(path: Path, title: str, title_id: str, kind: int = 5, flags: int = 0) -> Path:
    """A PS3 debug package that RPCS3 installs: PARAM.SFO and USRDIR\\EBOOT.BIN. *kind*: the content type (5 a game, 4 game
    data), *flags*: 0x10 an update."""
    category = "HG" if title_id.startswith("NP") else "GD"          # an update of a digital game is an HG too
    files = [(b"PARAM.SFO", ps3_sfo(title, title_id, category), 3), (b"USRDIR", b"", 4),
             (b"USRDIR/EBOOT.BIN", b"SCE\0" * 8, 3)]
    table, body, at = b"", b"", 32 * len(files)
    for name, data, sort in files:
        padded = name.ljust(-(-len(name) // 16) * 16, b"\0")
        start = at + len(body) + len(padded)
        table += struct.pack(">IIQQII", at + len(body), len(name), start, len(data), 0x80000000 | sort, 0)
        body += padded + data.ljust(-(-len(data) // 16) * 16, b"\0")
    plain, digest = table + body, b"0123456789abcdef"
    seed = digest[:8] * 2 + digest[8:] * 2 + b"\0" * 24
    data = b"".join(bytes(a ^ b for a, b in zip(plain[n:n + 16], hashlib.sha1(seed + struct.pack(">Q", n // 16)).digest()))
                    for n in range(0, len(plain), 16))
    items = struct.pack(">III", 1, 4, 3) + struct.pack(">III", 2, 4, kind) + struct.pack(">III", 3, 4, flags)
    head = struct.pack(">4sHHIIIIQQQ", b"\x7fPKG", 0, 1, 0xC0, 3, len(items), len(files), 0x140 + len(data), 0x140, len(data))
    head += f"UP0001-{title_id}_00-0000000000000000".encode().ljust(48, b"\0") + digest + b"\0" * 16
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((head.ljust(0xC0, b"\0") + items).ljust(0x140, b"\0") + data)
    return path


def make_pup(path: Path, version: str) -> Path:
    """The head of a PS3 firmware file, with its version."""
    text = version.encode() + b"\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"SCEUF\0\0\0" + struct.pack(">5Q", 1, 1, 1, 80, len(text)) + struct.pack(">4Q", 0x100, 80, len(text), 0)
                     + text)
    return path


def make_ps3_firmware(home: Path, version: str = "04.9200") -> None:
    folder = home / "dev_flash" / "vsh" / "etc"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "version.txt").write_text(f"release:{version}:\nbuild:1\n")


def make_ps4_game(folder: Path, title: str, title_id: str, version: str = "01.00", category: str = "gd") -> Path:
    """An unpacked PS4 game; its eboot.bin."""
    (folder / "sce_sys").mkdir(parents=True)
    (folder / "sce_sys" / "param.sfo").write_bytes(make_sfo(
        {"APP_VER": version, "CATEGORY": category, "TITLE": title, "TITLE_ID": title_id, "VERSION": "01.00"}))
    (folder / "eboot.bin").write_bytes(b"\x7fELF")
    return folder / "eboot.bin"


def make_ps4_pkg(path: Path, title: str, title_id: str, category: str = "gd", version: str = "01.00") -> Path:
    """A small PS4 package, encrypted as a real one (pkg_builder.py)."""
    from pkg_builder import build_pkg, default_tree
    path.parent.mkdir(parents=True, exist_ok=True)
    build_pkg(path, default_tree(), content_id=f"UP9000-{title_id}_00-SYNTHETICPKG0001", title=title, category=category,
              app_ver=version)
    return path


@pytest.fixture(scope="session")
def qapp():
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from bc250_core import portable
    portable.pin_scale((1280, 720))     # the Ally's screen, not the offscreen one (800 x 800): the windows fit-tested
    yield app
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    # create_app() (test_main_window.py) installs the tooltip filter on this app, and no aboutToQuit takes it off
    # without an event loop: left on, it can crash pytest's final garbage collection (core's conftest, 06-11-2026).
    from bc250_core.widgets import RoundedToolTip
    RoundedToolTip.uninstall()
    gc.collect()


@pytest.fixture(autouse=True)
def settings_in_tmp(tmp_path, monkeypatch):
    from PyQt6.QtCore import QSettings
    QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(tmp_path / "settings"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
