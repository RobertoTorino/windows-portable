# SPDX-License-Identifier: GPL-3.0-or-later
"""MkDocs hook: the wiki's All tests page is ALL-TESTS.md of the repository, read where it is, so there is no copy to
keep up to date (tools/all_tests.py writes it)."""

from __future__ import annotations

from pathlib import Path

from mkdocs.structure.files import File

ALL_TESTS = Path(__file__).resolve().parents[2] / "ALL-TESTS.md"
PAGE = "development/all-tests.md"


def on_files(files, config):
    files.append(File.generated(config, PAGE, abs_src_path=str(ALL_TESTS)))
    return files
