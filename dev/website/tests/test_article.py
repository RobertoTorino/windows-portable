# SPDX-License-Identifier: GPL-3.0-or-later
"""The article: every app and category of the portal is in it with its line, its links and pictures are there, and
Publish touches only the article's own files."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from nexus_website import CHECKOUT, article


def git(folder, *args):
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                    *args], check=True, capture_output=True)


def test_every_app_and_category_has_its_line():
    assert article.missing() == []


def test_missing_names_what_copy_md_lacks_and_what_it_has_too_many(tmp_path):
    text = article.COPY.read_text(encoding="utf-8")
    text = re.sub(r"\| loader \|.*\n", "| pcsx2 | PS2 games. |\n", text).replace("## Closing", "## Another")
    copy = tmp_path / "copy.md"
    copy.write_text(text, encoding="utf-8")
    assert article.missing(path=copy) == ['copy.md has no "Closing" part.', "No line for the app loader.",
                                          "A line for the app pcsx2, which the portal does not have."]


def test_the_page_has_every_app_with_its_chapter_and_icon():
    built = article.build()
    for app in article.apps():
        assert f'href="{article.SUITE_MANUAL_URL}apps/{app.key}/"' in built.html
        assert (CHECKOUT / "docs" / "apps" / f"{app.key}.md").is_file()
        assert built.files[f"images/apps/{app.key}.webp"].is_file()


def test_the_menu_and_the_buttons_are_as_on_the_other_suites_websites():
    """Home comes first in the menu, as the page you are on, and View on GitHub is the last button (owner,
    27-12-2026)."""
    page = article.build().html
    assert re.findall(r">([^<>]+)</a>", page.split("</nav>")[0]) == [
        "Windows Portable Suite", "Home", "Apps", "Tour", "Wiki", "GitHub"]
    assert '<a class="on" href="index.html">Home</a>' in page
    assert page.count(f'<a class="button" href="{article.SUITE_REPO_URL}">View on GitHub</a></div>') == 2


def test_a_category_without_apps_is_left_out():
    """The portal has no tab for it."""
    used = {app.category for app in article.apps()}
    assert set(article.categories()) == used
    assert re.findall(r'<section class="(?:glow|dark)" id="(\w+)"', article.build().html) == list(article.categories())


def test_every_picture_of_the_page_goes_along():
    built = article.build()
    assert set(re.findall(r'(?:src|href)="(images/[^"]+)"', built.html)) == {n for n in built.files if n.startswith("images/")}
    fonts = set(re.findall(r'url\("(fonts/[^"]+)"\)', article.STYLE.read_text(encoding="utf-8")))
    assert fonts | {"fonts/Inter-LICENSE.txt"} == {n for n in built.files if n.startswith("fonts/")}
    assert all(path.is_file() for path in built.files.values())


def test_without_stills_the_page_still_builds(tmp_path):
    assert "portal-gaming" not in article.build(shot_folder=tmp_path).html


def test_the_page_is_about_this_suite_alone():
    """The app came from another suite: nothing of that suite is on the page, and no development app."""
    page = article.build().html
    assert "<title>Windows Portable Suite</title>" in page
    assert not re.search(r"BC-?250|Bazzite|Nexus|ASRock", page)


def test_the_license_and_the_disclaimer_are_the_readmes():
    page = article.build().html
    for heading in ("License", "Disclaimer"):
        paragraphs = article.readme_section(heading)
        assert paragraphs and all(article.inline(p) in page for p in paragraphs)
    assert "not affiliated with, endorsed by, or sponsored by ASUS" in page
    words = article.items(article.read_copy()["Website license"])
    assert len(words) == 3 and "This website and its design</h4>" in page and all(article.inline(word) in page for word in words)


def test_a_readme_link_points_at_the_repository():
    assert article.inline("See [LICENSE](LICENSE).") == (
        f'See <a href="{article.SUITE_REPO_URL}/blob/main/LICENSE">LICENSE</a>.')


def test_the_preview_is_one_file():
    page = article.single(article.build())
    assert 'src="images/' not in page and "url(\"fonts/" not in page and "article.css" not in page


def test_a_new_style_has_a_new_address(tmp_path, monkeypatch):
    """A browser that has the old one must not keep it for the new page."""
    old = article.style_link()
    assert re.fullmatch(r"article\.css\?v=[0-9a-f]{8}", old) and f'href="{old}"' in article.build().html
    changed = tmp_path / "article.css"
    changed.write_text(article.STYLE.read_text(encoding="utf-8") + "/* new */", encoding="utf-8")
    monkeypatch.setattr(article, "STYLE", changed)
    assert article.style_link() != old and f'href="{article.style_link()}"' in article.build().html


def test_publish_touches_only_the_articles_files(tmp_path):
    (tmp_path / "README.md").write_text("mine", encoding="utf-8")
    (tmp_path / "images").mkdir()
    (tmp_path / "images" / "gone.webp").write_bytes(b"old")
    built = article.build()
    changed = article.publish(built, tmp_path)
    assert "images/gone.webp" in changed and not (tmp_path / "images" / "gone.webp").exists()
    assert (tmp_path / "README.md").read_text(encoding="utf-8") == "mine"
    assert (tmp_path / ".nojekyll").is_file() and (tmp_path / "index.html").is_file()
    assert article.changes(built, tmp_path) == []


def test_text_goes_out_with_lf(tmp_path):
    sheet = tmp_path / "a.css"
    sheet.write_bytes(b"a {\r\n}\r\n")
    assert article.content(sheet) == b"a {\n}\n"


@pytest.mark.parametrize("commit", (True, False))
def test_the_publish_commands_end_with_the_push(tmp_path, commit):
    commands = [command[3:] for command in article.publish_commands(tmp_path, commit)]
    assert commands[-1] == ["push"]
    assert commands[:-1] == ([["add", "-A"], ["commit", "-m", "see changelog"]] if commit else [])


def test_what_github_lacks(tmp_path):
    origin, site = tmp_path / "origin.git", tmp_path / "site"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    git(tmp_path, "init", "-q", "-b", "main", str(site))
    (site / "README.md").write_text("one", encoding="utf-8")
    git(site, "add", "-A")
    git(site, "commit", "-qm", "first")
    git(site, "remote", "add", "origin", str(origin))
    git(site, "push", "-qu", "origin", "main")
    assert article.unsent(site) == [] and not article.uncommitted(site)
    (site / "CHANGELOG").write_text("new", encoding="utf-8")
    assert article.unsent(site) == ["CHANGELOG"] and article.uncommitted(site)
    git(site, "add", "-A")
    git(site, "commit", "-qm", "second")
    assert article.unsent(site) == ["CHANGELOG"] and not article.uncommitted(site)      # committed, not pushed
    assert article.unsent(tmp_path / "nowhere") == []


def test_a_row_of_a_list_is_one_line(qapp):
    """Owner, 27-12-2026: a list's row never runs to a second line. Measured in the page's own font at its size, in
    the narrowest column the style gives it on a screen: 474 px for the lists beside a picture (they lie under each
    other below 1280 px), 232 px in a step's box."""
    from bc250_core import portable
    from PyQt6.QtGui import QFont, QFontDatabase, QFontMetricsF
    face = QFont(QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(
        str(Path(portable.__file__).with_name("fonts") / "Inter-SemiBold.ttf")))[0])
    face.setPixelSize(170)                              # the page's 17 px, ten times, to measure finely
    face.setWeight(QFont.Weight.DemiBold)
    width = QFontMetricsF(face).horizontalAdvance
    copy = article.read_copy()
    for part, room in (("Portal", 474), ("And more", 474), ("Get it", 232)):
        for row in article.items(copy[part]):
            assert width(row) / 10 <= room, f"{part}: {row}"
    style = article.STYLE.read_text(encoding="utf-8")
    assert "@media (max-width: 1279px)" in style and "minmax(280px, 1fr)" in style
