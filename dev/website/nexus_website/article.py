# SPDX-License-Identifier: GPL-3.0-or-later
"""The article: one HTML page that presents the portal and every app in it, written from the checkout as it is now.

What it is made of, so it keeps up with the suite:
  * portal/apps.toml: the apps, in the portal's order and categories, with their names. The category names come from the
    portal's manifest.py. A category without apps is left out, as the portal has no tab for it
  * copy.md beside this file: the words, a line for each category and each app (missing() lists what lacks one)
  * the README's License and Disclaimer sections, word for word
  * the pictures of the suite: its icon, the apps' tile icons and the handheld of the wiki's home page
  * the stills of the portal (tools/portal_shots.py) in images/shots/ of the app folder

The links go to the portal's releases, the wiki with a chapter per app, the Portal Tour and the repository on GitHub. Only
the portal and its apps are in it, never the development apps in dev/."""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from bc250_core import SUITE_MANUAL_URL, SUITE_REPO_URL

from . import CHECKOUT, ROOT

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)     # a background command shows no console window

HERE = Path(__file__).resolve().parent
COPY = HERE / "copy.md"
STYLE = HERE / "article.css"
SHOTS = ROOT / "images" / "shots"                   # the stills of the portal, from tools/portal_shots.py
RELEASE_URL = f"{SUITE_REPO_URL}/releases?q=wp-portal"      # the portal's releases, as the wiki's Download button
TOUR_URL = f"{SUITE_MANUAL_URL}portal-tour/"
VIDEO_URL = f"{SUITE_MANUAL_URL}videos/portal-tour.mp4"     # the video itself, as the Portal Tour page plays it
FONTS = ("Inter-SemiBold.ttf", "Inter-Bold.ttf", "Inter-ExtraBold.ttf", "Inter-LICENSE.txt")
SECTIONS = ("Slogan", "Headline", "Claim", "Systems", "Systems title", "Systems text", "Portal", "And more", "Safety",
            "Categories", "Apps", "Video", "Get it", "Closing")
TEXT_FILES = (".css", ".txt")


@dataclass
class App:
    key: str
    name: str
    category: str


@dataclass
class Article:
    html: str
    files: dict[str, Path] = field(default_factory=dict)    # the path on the website: the file it is copied from


def suite_name(root: Path = CHECKOUT) -> str:
    """The suite's name as its portal calls itself (APP_NAME in portal/<package>/__init__.py)."""
    for init in sorted((root / "portal").glob("*/__init__.py")):
        found = re.search(r'^APP_NAME = "([^"]+)"', init.read_text(encoding="utf-8"), re.M)
        if found:
            return found.group(1)
    return root.name


def apps(root: Path = CHECKOUT) -> list[App]:
    """The portal's apps from portal/apps.toml, in its order. A withdrawn app is left out: the portal removes it."""
    data = tomllib.loads((root / "portal" / "apps.toml").read_text(encoding="utf-8")).get("apps", {})
    return [App(key, entry["name"], entry["category"]) for key, entry in data.items()
            if isinstance(entry, dict) and not entry.get("withdrawn")]


def categories(root: Path = CHECKOUT) -> dict[str, str]:
    """The portal's categories that have apps (key: name) in their order, from the portal package's manifest.py. It is
    loaded as a file, so the portal's package (and its Qt) is not imported."""
    manifest = next((root / "portal").glob("*/manifest.py"))
    spec = importlib.util.spec_from_file_location("portal_manifest", manifest)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module             # dataclasses look their module up while the class is built
    spec.loader.exec_module(module)
    used = {app.category for app in apps(root)}
    return {key: name for key, name in module.CATEGORIES.items() if key in used}


# --- the words -----------------------------------------------------------------------------------------------------

def read_copy(path: Path = COPY) -> dict[str, list[str]]:
    """copy.md by its "##" parts: each part's lines, without the comments and the blank lines."""
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    parts: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = parts.setdefault(line[3:].strip(), [])
        elif current is not None and line.strip():
            current.append(line.rstrip())
    return parts


ITEM = re.compile(r"^\s*(-|\d+\.) ")


def prose(lines: list[str]) -> str:
    """The prose of a part, its lines that are no list item, as one paragraph."""
    return " ".join(line.strip() for line in lines if not ITEM.match(line))


def items(lines: list[str]) -> list[str]:
    """The list items of a part, bullets or numbers. A line under an item that is indented belongs to it."""
    found: list[str] = []
    for line in lines:
        if ITEM.match(line):
            found.append(ITEM.sub("", line))
        elif found and line.startswith(" "):
            found[-1] += " " + line.strip()
    return found


def table(lines: list[str]) -> dict[str, str]:
    """A part's table as key: line, without its heading and its rule."""
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines if line.startswith("|")]
    return {row[0]: row[1] for row in rows[2:] if len(row) >= 2}


def missing(root: Path = CHECKOUT, path: Path = COPY) -> list[str]:
    """What copy.md lacks for the portal as it is, and what it holds that the portal does not have: a sentence each.
    Empty when the article covers every category and app."""
    words = read_copy(path)
    problems = [f'copy.md has no "{name}" part.' for name in SECTIONS if not words.get(name)]
    for part, what, keys in (("Apps", "app", [app.key for app in apps(root)]),
                             ("Categories", "category", list(categories(root)))):
        lines = table(words.get(part, []))
        problems += [f"No line for the {what} {key}." for key in keys if not lines.get(key)]
        problems += [f"A line for the {what} {key}, which the portal does not have." for key in lines if key not in keys]
    return problems


def readme_section(heading: str, root: Path = CHECKOUT) -> list[str]:
    """The paragraphs of a "##" section of the suite's README, each on one line."""
    text = (root / "README.md").read_text(encoding="utf-8")
    found = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, flags=re.S | re.M)
    return [" ".join(block.split()) for block in re.split(r"\n\s*\n", found.group(1)) if block.strip()] if found else []


def inline(text: str) -> str:
    """A line of Markdown as HTML: links (the README's own go to the repository), bold and code."""
    def link(match: re.Match) -> str:
        target = match.group(2)
        if not re.match(r"^[a-z]+://", target):
            target = f"{SUITE_REPO_URL}/blob/main/{target}"
        return f'<a href="{target}">{match.group(1)}</a>'

    out = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, escape(text))
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return re.sub(r"\b(XBOX|PS) (360|Vita|VITA)\b", r"\1&nbsp;\2", out)     # names that never break in two


# --- the page ------------------------------------------------------------------------------------------------------

def shots(folder: Path = SHOTS) -> dict[str, Path]:
    """The stills there are: name (a category or settings): file."""
    return {path.stem: path for path in sorted(folder.glob("*.webp"))}


def build(root: Path = CHECKOUT, shot_folder: Path = SHOTS, copy: Path = COPY) -> Article:
    words = read_copy(copy)
    entries, names = apps(root), categories(root)
    app_lines, category_lines = table(words.get("Apps", [])), table(words.get("Categories", []))
    stills = shots(shot_folder)
    suite = suite_name(root)
    fonts = next((root / "core").glob("*/fonts"))
    files: dict[str, Path] = {"article.css": STYLE, "images/suite.webp": next((root / "portal" / "images").glob("*-suite.webp")),
                              "images/device.webp": root / "docs" / "images" / "home" / "device.webp"}
    files |= {f"fonts/{name}": fonts / name for name in FONTS}

    def text(part: str) -> str:
        return inline(prose(words.get(part, [])))

    def listed(part: str) -> str:
        return "".join(f"<li>{inline(item)}</li>" for item in items(words.get(part, [])))

    def still(name: str, alt: str) -> str:
        if name not in stills:
            return ""
        files[f"images/portal-{name}.webp"] = stills[name]
        return (f'<img class="shot" src="images/portal-{name}.webp" width="1920" height="1080" alt="{escape(alt)}" '
                'loading="lazy">')

    nav = (f'<a class="on" href="index.html">Home</a><a href="#apps">Apps</a><a href="{VIDEO_URL}">Tour</a><a href="{SUITE_MANUAL_URL}">Wiki</a>'
           f'<a href="{SUITE_REPO_URL}">GitHub</a>')
    buttons = (f'<a class="button button--primary" href="{RELEASE_URL}">Download the portal</a>'
               f'<a class="button" href="{VIDEO_URL}">Watch the tour</a>'
               f'<a class="button" href="{SUITE_MANUAL_URL}">Read the wiki</a>'
               f'<a class="button" href="{SUITE_REPO_URL}">View on GitHub</a>')
    stage = f'<p class="stage">{text("Stage")}</p>\n' if words.get("Stage") else ""
    page = [f"""<nav class="site"><div class="inner"><a class="name" href="index.html"><img src="images/suite.webp" alt="">{escape(suite)}</a>{nav}</div></nav>
<header class="hero"><div class="inner">
<div class="hero__text">
<ul class="slogan">{listed("Slogan")}</ul>
<h1>{"<br>".join(inline(line.strip()) for line in words.get("Headline", []))}</h1>
<p class="lead">{text("Claim")}</p>
<div class="buttons">{buttons}</div>
{stage}</div>
<img class="hero__device" src="images/device.webp" width="1024" height="514" alt="A Windows handheld">
</div></header>
<section class="systems"><div class="inner">
<ul>{listed("Systems")}</ul>
<h2>{text("Systems title")}</h2>
<p class="lead">{text("Systems text")}</p>
</div></section>
<section class="dark"><div class="inner split">
<div>
<p class="kicker">The portal</p>
<h2>One place for every app</h2>
<p class="lead">{text("Portal")}</p>
<ul class="features">{listed("Portal")}</ul>
</div>
<div>{still("gaming", "The portal with its app tiles")}</div>
</div></section>"""]

    page.append('<div id="apps"></div>')
    for index, (key, name) in enumerate(names.items()):
        cards = []
        for app in (app for app in entries if app.category == key):
            files[f"images/apps/{app.key}.webp"] = root / "portal" / "images" / "apps" / f"{app.key}.webp"
            cards.append(f"""<a class="card" href="{SUITE_MANUAL_URL}apps/{app.key}/">
<img src="images/apps/{app.key}.webp" width="56" height="56" alt=""><h3>{escape(app.name)}</h3>
<p>{inline(app_lines.get(app.key, ""))}</p>
</a>""")
        part = f"""<p class="kicker">{escape(name)}</p>
<h2>{inline(category_lines.get(key, ""))}</h2>
<div class="cards">{"".join(cards)}</div>"""
        beside = still(key, f"The portal's {name} tab") if len(cards) == 1 else ""
        if beside:                                  # one card alone looks lost: its tab stands beside it
            part = f'<div class="split one"><div>{part}</div><div>{beside}</div></div>'
        page.append(f"""<section class="{"glow" if index % 2 == 0 else "dark"}" id="{key}"><div class="inner">
{part}
</div></section>""")

    page.append(f"""<section class="dark"><div class="inner split split--even">
<div>{still("settings", "The portal's Settings page")}</div>
<div>
<p class="kicker">And more</p>
<h2>Made for a handheld</h2>
<p class="lead">{text("And more")}</p>
<ul class="features">{listed("And more")}</ul>
</div>
</div></section>
<section class="safety"><div class="inner">
<p class="kicker">Your device stays yours</p>
<p class="lead">{text("Safety")}</p>
</div></section>
<section class="glow"><div class="inner split">
<div>
<p class="kicker">The Portal Tour</p>
<h2>See it in action</h2>
<p class="lead">{text("Video")}</p>
<a class="button button--primary" href="{VIDEO_URL}">Watch the tour</a>
</div>
<a class="video" href="{VIDEO_URL}">{still("utilities", "Watch the Portal Tour")}</a>
</div></section>
<section class="dark" id="get-it"><div class="inner">
<p class="kicker">Get it</p>
<h2>{text("Get it")}</h2>
<ol class="steps">{listed("Get it")}</ol>
<div class="buttons">{buttons}</div>
</div></section>
<footer><div class="inner">
<p class="closing">{text("Closing")}</p>
<div class="links"><a href="{RELEASE_URL}">Releases</a><a href="{SUITE_MANUAL_URL}">Wiki</a><a href="{TOUR_URL}">Portal Tour</a><a href="{SUITE_REPO_URL}">GitHub</a></div>
<h4 id="license">License</h4>
{"".join(f"<p>{inline(p)}</p>" for p in readme_section("License", root))}
<h4>Disclaimer</h4>
{"".join(f"<p>{inline(p)}</p>" for p in readme_section("Disclaimer", root))}
<h4>This website and its design</h4>
{"".join(f"<p>{inline(item)}</p>" for item in items(words.get("Website license", [])))}
</div></footer>""")

    html = f"""<!DOCTYPE html>
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(suite)}</title>
<meta name="description" content="{escape(prose(words.get("Claim", [])))}">
<link rel="icon" href="images/suite.webp">
<link rel="stylesheet" href="{style_link()}">
</head>
<body>
{chr(10).join(page)}
</body>
</html>
"""
    return Article(html, files)


MIME = {".webp": "image/webp", ".ttf": "font/ttf"}


def content(source: Path) -> bytes:
    """A file as the website has it: text with LF, whatever the line endings of this checkout."""
    data = source.read_bytes()
    return data.replace(b"\r\n", b"\n") if source.suffix in TEXT_FILES else data


def style_link() -> str:
    """The style sheet with its content's mark behind it. A browser keeps the file for a while, and would show a new page with
    the old style after a publish. With another mark it reads the new one."""
    return f"article.css?v={hashlib.sha256(content(STYLE)).hexdigest()[:8]}"


def single(article: Article) -> str:
    """The article as one HTML file for the preview: the style sheet, the fonts and the pictures are inside it."""
    def data(name: str) -> str:
        source = article.files[name]
        return f"data:{MIME[source.suffix]};base64,{base64.b64encode(source.read_bytes()).decode('ascii')}"

    style = re.sub(r'url\("(fonts/[^"]+)"\)', lambda m: f'url("{data(m.group(1))}")', content(STYLE).decode("utf-8"))
    html = article.html.replace(f'<link rel="stylesheet" href="{style_link()}">', f"<style>\n{style}</style>")
    html = html.replace('href="index.html"', 'href="#"')
    return re.sub(r'(src|href)="(images/[^"]+)"', lambda m: f'{m.group(1)}="{data(m.group(2))}"', html)


# --- the website: a checkout of the repository GitHub Pages serves --------------------------------------------------

OWNED = ("images", "fonts")                         # the folders that hold only the article's files
COMMIT_MESSAGE = "see changelog"                    # every publish, as the suite's own commits


def wanted(article: Article) -> dict[str, bytes]:
    """The website's files. .nojekyll makes GitHub Pages serve them as they are."""
    return {**{name: content(source) for name, source in article.files.items()},
            "index.html": article.html.encode("utf-8"), ".nojekyll": b""}


def changes(article: Article, folder: Path) -> list[str]:
    """The files that differ between the article as built now and *folder*: new, changed and gone ones. Other files
    there (a README, .git) are not the article's."""
    files = wanted(article)
    changed = [name for name, data in files.items()
               if not (folder / name).is_file() or (folder / name).read_bytes() != data]
    present = {path.relative_to(folder).as_posix() for sub in OWNED for path in (folder / sub).rglob("*") if path.is_file()}
    return sorted(changed + [name for name in present if name not in files])


def publish(article: Article, folder: Path) -> list[str]:
    """Writes the article into *folder* and removes the pictures and fonts it no longer has. Only the article's own
    files are touched. Returns what changed (changes())."""
    changed = changes(article, folder)
    files = wanted(article)
    for name in changed:
        target = folder / name
        if name in files:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(files[name])
        else:
            target.unlink()
    return changed


def _git(folder: Path, *args: str) -> str | None:
    """The output of git in *folder*; None when git fails."""
    try:
        done = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", creationflags=NO_WINDOW)
    except OSError:
        return None
    return done.stdout if done.returncode == 0 else None


def unsent(folder: Path) -> list[str]:
    """The files in *folder* that GitHub lacks: written but not committed, or committed but not pushed. Every file
    counts, the CHANGELOG and the README too, as Publish sends them all. The pushed state is the upstream branch as last
    fetched, or the last commit without one. Empty when git fails."""
    base = "@{u}" if _git(folder, "rev-parse", "--verify", "-q", "@{u}") is not None else "HEAD"
    tracked = _git(folder, "diff", "-z", "--no-renames", "--name-only", base)
    untracked = _git(folder, "ls-files", "-z", "--others", "--exclude-standard")
    if tracked is None or untracked is None:
        return []
    return sorted({name for name in (tracked + untracked).split("\0") if name})


def uncommitted(folder: Path) -> bool:
    """Whether *folder* has changes that are not committed yet, in any of its files."""
    return bool(_git(folder, "status", "--porcelain"))


def publish_commands(folder: Path, commit: bool = True) -> list[list[str]]:
    """The git commands that send the folder to GitHub: stage every change in it, commit them with COMMIT_MESSAGE, and
    push. Without *commit* only the push: the commit is there already."""
    git = ["git", "-C", str(folder)]
    sending = [[*git, "add", "-A"], [*git, "commit", "-m", COMMIT_MESSAGE]] if commit else []
    return [*sending, [*git, "push"]]
