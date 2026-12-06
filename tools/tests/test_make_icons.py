# SPDX-License-Identifier: GPL-3.0-or-later
"""tools/make_icons.py: ICONS.md is what the script writes, every picture it shows is in the checkout, and the
Material icons the wiki uses are all listed."""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import make_icons  # noqa: E402

SUITE = Path(__file__).resolve().parent.parent.parent


def test_icons_md_is_up_to_date():
    assert (SUITE / "ICONS.md").read_text(encoding="utf-8") == make_icons.build(), \
        "run python3 tools/make_icons.py"


def test_every_picture_shown_is_in_the_checkout():
    sources = re.findall(r'<img src="([^"]+)"', make_icons.build())
    local = [s for s in sources if not s.startswith("https://")]
    assert local and not [s for s in local if not (SUITE / s).is_file()]     # its paths are from the root
    assert "windows-portable/" not in make_icons.build()


def material_icons(folder: Path) -> set[str]:
    """The :material-name: icons the pages in *folder* use."""
    return {m for p in folder.rglob("*.md") for m in re.findall(r":material-([\w-]+):", p.read_text(encoding="utf-8"))}


def test_every_material_icon_of_the_wiki_is_listed():
    assert material_icons(SUITE / "docs") == {name for name, _ in make_icons.WINDOWS_PORTABLE_MATERIAL}
    assert "material/" not in re.sub(r"#.*", "", (SUITE / "mkdocs.yml").read_text(encoding="utf-8"))
