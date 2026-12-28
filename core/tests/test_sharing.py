# SPDX-License-Identifier: GPL-3.0-or-later
"""Copies of logs without what is private (sharing.py)."""

from __future__ import annotations

import zipfile

from bc250_core import sharing


def test_what_says_who_or_which_pc_gets_a_word():
    known = {"Someone": "<user>", "ALLY-1": "<pc>"}
    text = (r"Someone on ALLY-1 at 192.168.1.20, card 0a:1b:2c:3d:4e:5f, mail a.b@example.com, "
            r"S-1-5-21-1-2-3-1001, serial: AB12345, D:\Users\Other\x.txt")
    masked = sharing.mask(text, known)
    for private in ("Someone", "ALLY-1", "192.168.1.20", "0a:1b", "example.com", "S-1-5-21", "AB12345", "Other"):
        assert private not in masked
    assert "<address>" in masked and "<serial>" in masked


def test_a_version_is_no_address():
    text = "AMD Radeon driver 32.0.21025.1024 and driver version 32.0.12.24, at 127.0.0.1"
    assert sharing.mask(text, {}) == text


def test_the_zip_has_masked_copies(tmp_path):
    log = tmp_path / "Someone.txt"
    log.write_bytes(b"Someone was here\n")
    count = sharing.pack([log], tmp_path / "out.zip", {"Someone": "<user>"})
    with zipfile.ZipFile(tmp_path / "out.zip") as archive:
        assert archive.namelist() == ["user.txt"] and archive.read("user.txt") == b"<user> was here\n"
    assert count["<user>"] == 1 and log.read_text(encoding="utf-8").startswith("Someone")
