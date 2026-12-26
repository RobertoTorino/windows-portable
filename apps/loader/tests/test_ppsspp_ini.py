# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app sets in ppsspp.ini, with every other line, the byte order mark and the CRLF line ends kept."""

from __future__ import annotations

from game_loader.engines import inifile, ppsspp_ini as ini

BOM = chr(0xFEFF)
WRITTEN = (BOM + "[General]\r\nFirstRun = False\r\nCheckForNewVersion = True\r\n[Graphics]\r\nInternalResolution = 3\r\n")


def write(home, text=WRITTEN):
    path = ini.settings_path(home)
    path.parent.mkdir(parents=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def test_a_new_file_holds_only_what_the_app_sets(tmp_path):
    assert ini.prepare(tmp_path) == ["its notice of a newer release off"]
    path = tmp_path / "memstick" / "PSP" / "SYSTEM" / "ppsspp.ini"
    assert path.read_bytes().decode("utf-8") == BOM + "[General]\r\nCheckForNewVersion = False\r\n"
    assert ini.prepare(tmp_path) == []                          # nothing to change the second time


def test_only_its_own_line_changes(tmp_path):
    path = write(tmp_path)
    assert ini.prepare(tmp_path) == ["its notice of a newer release off"]
    assert path.read_bytes().decode("utf-8") == WRITTEN.replace("NewVersion = True", "NewVersion = False")


def test_a_new_section_goes_at_the_end():
    file = inifile.IniFile(WRITTEN)
    file.set("Sound", "GameVolume", "100")
    assert file.text() == WRITTEN + "[Sound]\r\nGameVolume = 100\r\n"
    assert file.get("Graphics", "internalresolution") == "3" and file.get("Sound", "None") is None
