#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write ICONS.md: every icon of the Windows Portable Suite, and where it is used, and the icon copies:

    python3 tools/make_icons.py            # write ICONS.md and the icon copies
    python3 tools/make_icons.py --check    # only say whether ICONS.md is up to date; exit 1 when it is not

Pictures are shown from their own files. The listing is the data below: change it here and run the script, not
ICONS.md itself. The Nexus apps in dev/ all have one icon, icons/nexus/."""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent           # the repository: the suite
MDI = "https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg"      # Material Design Icons, as MkDocs Material bundles them
WINDOWS_PORTABLE_ICON = [
    ("icons/windows-portable-256.png",
     "`icons/windows-portable-<size>.png` (1024, 512, 256 and 128 px)",
     "The icon of the Windows Portable Suite, the owner's drawing (26-10-2026): the set its portal's and wiki's "
     "copies are made from."),
    ("icons/windows-portable-white.png", "`icons/windows-portable-white.png` "
     "(1024 x 514)", "The white handheld, the owner's picture (29-10-2026, cropped to the handheld): the hero of the "
     "suite's wiki home, as the "
     "board is the BC250 wiki's."),
    ("apps/test/images/windows-portable-test.webp",
     "`apps/test/images/windows-portable-test.webp` (512 px), `-128.png`",
     "Windows Portable Test, the suite's test app: the suite's icon (the test app is the suite's base, as BC-250 "
     "Bazzite Test is the BC250 suite's), its window header and window icon, and its Start-menu shortcut. Lossless "
     "copies of the drawing, written by this tool."),
    ("portal/images/windows-portable-suite.webp",
     "`portal/images/windows-portable-suite.webp` (512 px), `-128.png`",
     "The Windows Portable Suite's portal: its window icon and its Start-menu shortcut, and the portal's release in "
     "Nexus Release Tool. Lossless copies of the drawing, written by this tool."),
    ("docs/images/wiki-icon.webp", "`docs/images/wiki-icon.webp`, `.png` (256 px)",
     "The suite's wiki: the header logo (`.webp`) and the favicon (`.png`), written by this tool."),
    ("docs/images/home/device.webp", "`docs/images/home/device.webp` (1024 x 514)",
     "The suite's wiki home: the handheld under the headline, a WebP copy of the owner's white handheld."),
    ("docs/images/home/portal.webp", "`docs/images/home/portal.webp` (1280 x 720)",
     "The suite's wiki home, One portal for every app: the portal at the Ally's 1280 x 720, its Gaming tab, "
     "rendered offscreen by tools/portal_shots.py and scaled, as WebP."),
    ("docs/images/apps/test.webp", "`docs/images/apps/<key>.webp` (256 px)",
     "An app's chapter in the suite's wiki: its icon at the top, a WebP copy of the app's drawing."),
    ("portal/images/apps/test.webp", "`portal/images/apps/<key>.webp` (256 px)",
     "The icon on an app's tile in the portal: Windows Portable Test's is the suite's drawing, written by this tool; "
     "another app's is a copy of its own icon."),
]
WINDOWS_PORTABLE_COPIES = [
    ("icons/windows-portable-512.png", "apps/test/images/windows-portable-test.webp"),
    ("icons/windows-portable-128.png",
     "apps/test/images/windows-portable-test-128.png"),
    ("icons/windows-portable-512.png", "portal/images/windows-portable-suite.webp"),
    ("icons/windows-portable-128.png",
     "portal/images/windows-portable-suite-128.png"),
    ("icons/windows-portable-256.png", "portal/images/apps/test.webp"),
    ("icons/windows-portable-256.png", "docs/images/wiki-icon.png"),
]
# The suite's wiki: its logo, the home's handheld and the apps' icons in their chapters. Pictures on a web page, so
# lossy WebP at this quality.
WINDOWS_PORTABLE_PAGE_COPIES = [
    ("icons/windows-portable-256.png", "docs/images/wiki-icon.webp"),
    ("icons/windows-portable-white.png", "docs/images/home/device.webp"),
    ("icons/windows-portable-256.png", "docs/images/apps/test.webp"),
]
PAGE_QUALITY = 90
# The suite's category icons: icons/<category>/<category>-<size>.png (1024, 512, 256 and 128 px), each made from a
# picture of the owner's. Every app of the suite but the test app (which has the suite's drawing) takes its
# category's: windows_portable_app_copies() names the copies from the portal's apps.toml. An app with a folder of its
# own, icons/<key>/, has that icon instead (own_icon()).
WINDOWS_PORTABLE_CATEGORIES = {
    "gaming": "the owner's pictures of the handheld (29-10-2026), wide (2:1: 1024 x 512 down to 128 x 64): the tile and "
              "the wiki show them as they are, the window, program and Start-menu icons centered on a transparent "
              "square",
    "utilities": "the owner's picture of a circuit board (01-11-2026), square (1024 x 1024 down to 128 x 128)",
}
# The icons that are no category's: an app's own, by its key, and the Nexus apps' (dev/).
WINDOWS_PORTABLE_OWN = {
    "loader": "the owner's picture of a controller (26-12-2026), square (1024 x 1024 down to 128 x 128)",
}
NEXUS = "nexus"
NEXUS_SOURCE = "The owner's drawing of the N in a hexagon (26-12-2026), square (1024 x 1024 down to 128 x 128)"


def windows_portable_apps(root: Path = ROOT) -> list[tuple[str, str, str, str]]:
    """The suite's apps that take their category's icon: (key, name, category, app id), the app id from the
    package's APP_ID (apps/<key>/<package>/__init__.py)."""
    suite = root
    apps = tomllib.loads((suite / "portal" / "apps.toml").read_text(encoding="utf-8")).get("apps", {})
    found = []
    for key, entry in apps.items():
        if entry.get("required"):
            continue                                    # the test app: the suite's own drawing
        inits = sorted((suite / "apps" / key).glob("*/__init__.py"))
        ids = [m[1] for init in inits for m in [re.search(r'^APP_ID = "([^"]+)"', init.read_text(encoding="utf-8"),
                                                          re.M)] if m]
        if ids:
            found.append((key, entry.get("name", key), entry["category"], ids[0]))
    return found


def own_icon(root: Path, key: str) -> bool:
    """Whether the app has an icon of its own, icons/<key>/, instead of its category's."""
    return (root / "icons" / key).is_dir()


def nexus_app_copies(root: Path = ROOT) -> list[tuple[str, str]]:
    """The icon copies of the Nexus apps (dev/<app>/images/nexus-*.webp and -128.png), all from icons/nexus/; none in
    a checkout without that folder."""
    if not (root / "icons" / NEXUS).is_dir():
        return []
    found = []
    for icon in sorted((root / "dev").glob("*/images/nexus-*.webp")):
        target = icon.relative_to(root).with_suffix("").as_posix()
        found += [(f"icons/{NEXUS}/{NEXUS}-512.png", f"{target}.webp"),
                  (f"icons/{NEXUS}/{NEXUS}-128.png", f"{target}-128.png")]
    return found


def windows_portable_app_copies(root: Path = ROOT) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """The icon copies of each app, from its category's icon or its own (lossless), and its chapter's icon in the wiki
    (a picture on a page, lossy): the 512 px icon for the window, the 128 px one for the Start menu, the 256 px one
    for the tile and the wiki. The Nexus apps' copies too."""
    exact, page = [], []
    for key, _, category, app_id in windows_portable_apps(root):         # SQUARE: the window and program icons
        name = key if own_icon(root, key) else category
        icons = f"icons/{name}/{name}"
        exact += [(f"{icons}-512.png", f"apps/{key}/images/{app_id}.webp"),
                  (f"{icons}-128.png", f"apps/{key}/images/{app_id}-128.png"),
                  (f"{icons}-256.png", f"portal/images/apps/{key}.webp")]   # sharp when wide
        page.append((f"{icons}-256.png", f"docs/images/apps/{key}.webp"))
    return exact + nexus_app_copies(root), page


def nexus_copies(root: Path = ROOT) -> list[Path]:
    """Writes Windows Portable Test's and the portal's icon copies from the suite's drawing (WINDOWS_PORTABLE_COPIES),
    lossless, so a copy's pixels are the drawing's (tests compare them); the wiki's pictures
    (WINDOWS_PORTABLE_PAGE_COPIES), lossy; and every app's category icon (windows_portable_icons()). The paths
    written."""
    return write_copies(root, WINDOWS_PORTABLE_COPIES, WINDOWS_PORTABLE_PAGE_COPIES) + windows_portable_icons(root)


def windows_portable_icons(root: Path = ROOT) -> list[Path]:
    """The copies of each Windows Portable Suite app's category icon (tools/new_app.py writes a new app's with
    this). The paths written."""
    exact, page = windows_portable_app_copies(root)
    return write_copies(root, exact, page)


def square_target(target: str) -> bool:
    """A Windows Portable Suite app's window and program icon (images/<app id>.webp, PyInstaller's --icon) and its
    Start-menu picture (-128.png): a Windows icon is square, so a wide category picture is centered on a transparent
    square there (owner, 28-10-2026: the Gaming pictures are 2:1)."""
    return target.startswith("apps/") and "/images/" in target


def write_copies(root: Path, exact: list[tuple[str, str]], page: list[tuple[str, str]]) -> list[Path]:
    """Each (source, target): *exact* lossless (a PNG, or WebP with the pixels under alpha 0 too), *page* as a
    picture on a web page (lossy WebP at PAGE_QUALITY). A wide picture for a square target (square_target()) is
    centered on a transparent square."""
    from PIL import Image
    written = []
    for (source, target), lossy in [*((pair, False) for pair in exact), *((pair, True) for pair in page)]:
        path = root / target
        path.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(root / source) as image:
            image = image.convert("RGBA")
            if square_target(target) and image.width != image.height:
                side = max(image.size)
                canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
                canvas.paste(image, ((side - image.width) // 2, (side - image.height) // 2))
                image = canvas
            if lossy:
                image.save(path, "WEBP", quality=PAGE_QUALITY, method=6)
            elif path.suffix == ".png":
                image.save(path, "PNG", optimize=True)
            else:
                image.save(path, "WEBP", lossless=True, exact=True, method=6)
        written.append(path)
    return written


WINDOWS_PORTABLE_MATERIAL = [
    ("stethoscope", "Home: the card \"Sustainable\"."),
    ("gamepad-variant", "Home: the card \"Gaming\"."),
    ("toolbox", "Home: the card \"Utilities\"."),
    ("download", "Home: the Download button."),
    ("code-braces", "Development: the chapter's page."),
    ("sitemap-outline", "Development: Architecture and consistency."),
    ("view-dashboard-outline", "Development: Dashboard."),
    ("tag-outline", "Development: Releases."),
    ("github", "Development: GitHub settings."),
]


def img(path: str, width: int = 48) -> str:
    return f'<img src="{path}" width="{width}" alt="">'


def table(header: str, rows) -> list[str]:
    return [f"| {' | '.join(header.split(','))} |", "| --- | --- | --- |",
            *(f"| {' | '.join(row)} |" for row in rows), ""]



def build(root: Path = ROOT) -> str:
    """ICONS.md's text, from the data above, its paths from the repository's root."""
    out = ["<!-- SPDX-License-Identifier: GPL-3.0-or-later -->", "", "# Icons", "",
           "The icons of the Windows Portable Suite, and where each is used. Written by `tools/make_icons.py`: change "
           "the listing\nthere and run it. The paths are relative to this repository's root.", "",
           "## The suite's icon", ""]
    out += table("Icon,File,Used for", ((img(path), file, use) for path, file, use in WINDOWS_PORTABLE_ICON))
    by_category: dict[str, list[str]] = {}
    for key, name, category, _ in windows_portable_apps(root):
        if own_icon(root, key):
            continue
        by_category.setdefault(category, []).append(f"{name} (`{key}`)")
    out += ["## The category icons", "",
            "Every app but Windows Portable Test and the apps under Own icons has the icon of its category:\n"
            "`icons/<category>/` at 1024, 512, 256 and 128 px (PNG), copied by this tool from the portal's `apps.toml` to the app's "
            "`images/<app id>.webp` (512 px)\nand `-128.png`, its tile `portal/images/apps/<key>.webp` (256 px) and its "
            "chapter's icon `docs/images/apps/<key>.webp`\n(256 px). A new picture for a category is converted by "
            "`tools/sync_icons.py` (the\ndashboard's Convert icons), as "
            "`icons/categories.toml` says: PNG, the Gaming pictures 2:1.", ""]
    out += table("Icon,Category,Apps", (
        (img(f"icons/{category}/{category}-128.png", 64),
         f"{category.title()}: {source}", "<br>".join(by_category.get(category, [])))
        for category, source in sorted(WINDOWS_PORTABLE_CATEGORIES.items())))
    names = {key: name for key, name, _, _ in windows_portable_apps(root)}
    out += ["## Own icons", "",
            "An app with a folder of its own, `icons/<key>/`, has that icon instead of its category's. Its sizes, its "
            "copies and\nhow a new picture is converted are the same.", ""]
    out += table("Icon,Source,Apps", (
        (img(f"icons/{key}/{key}-128.png", 64), source[0].upper() + source[1:], f"{names[key]} (`{key}`)")
        for key, source in sorted(WINDOWS_PORTABLE_OWN.items()) if key in names))
    out += ["## The Nexus icon", "",
            f"The apps in `dev/` all have one icon, `icons/{NEXUS}/`, copied by this tool to `images/<app id>.webp` "
            "(512 px) and\n`-128.png`.", ""]
    out += table("Icon,Source,Apps", [
        (img(f"icons/{NEXUS}/{NEXUS}-128.png", 64), NEXUS_SOURCE,
         "<br>".join(f"`{target.split('/')[1]}`" for _, target in nexus_app_copies(root) if target.endswith(".webp")))])
    out += ["## Material Design icons in the wiki", "", "Drawn by MkDocs Material in the wiki's colors.", ""]
    out += table("Icon,Name,Used for", ((img(f"{MDI}/{name}.svg", 24), f"`material-{name}`", use)
                                        for name, use in WINDOWS_PORTABLE_MATERIAL))
    return "\n".join(out).rstrip("\n").replace(f"", "") + "\n"



def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="only say whether ICONS.md is up to date")
    args = parser.parse_args(argv)
    text = build()
    if args.check:
        if (ROOT / "ICONS.md").is_file() and (ROOT / "ICONS.md").read_text(encoding="utf-8") == text:
            print("ICONS.md is up to date")
            return 0
        print("ICONS.md is out of date: run python3 tools/make_icons.py")
        return 1
    nexus_copies()
    (ROOT / "ICONS.md").write_text(text, encoding="utf-8", newline="\n")
    print("wrote ICONS.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
