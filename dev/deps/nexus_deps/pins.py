# SPDX-License-Identifier: GPL-3.0-or-later
"""The other releases the suite's apps pin, and whether their upstream moved. The emulators are upstreams.py's, the
Python packages dependencies.py's. Each pin is read from the app's own file in the checkout, without importing the app:

* USB HD Cam's firmware (PINNED in firmware.py): the file must still be the pinned one at its commit, and the same on
  the repository's default branch;
* HelixSR (KNOWN_VERSION in acquire.py): the newest release Upscale Boost was checked against, among the major versions
  it sets up (SUPPORTED_MAJOR);
* Remote Play's FFmpeg (FFMPEG_VERSION in native/ffmpeg/build.sh): the newest release on its branch.

Nothing is installed or changed from here. An app that is not in the checkout has no card."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import urllib.error
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

from . import CHECKOUT
from .system import Source, Update
from .tools import tool
from .upstreams import Get, app_name, get, move_step, numbers

FIRMWARE = Path("apps/hdcam/usb_hd_cam/firmware.py")
HELIXSR = Path("apps/upscale/upscale_boost/acquire.py")
FFMPEG = Path("apps/rplay/native/ffmpeg/build.sh")
FIRMWARE_RAW = re.compile(r"https://raw\.githubusercontent\.com/([^/]+/[^/]+)/([0-9a-f]{40})/(.+)")
HELIXSR_REPO = "lonewolf0622/HelixSR"


def constants(path: Path) -> dict[str, object]:
    """A module's plain constants, and the keywords of PINNED = Pinned(...), read without running it."""
    found: dict[str, object] = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)):
            continue
        if isinstance(node.value, ast.Constant):
            found[node.targets[0].id] = node.value.value
        elif isinstance(node.value, ast.Call):
            found[node.targets[0].id] = {k.arg: k.value.value for k in node.value.keywords
                                         if isinstance(k.value, ast.Constant)}
    return found


def _about(app: str, what: str, where: Path) -> str:
    return (f"<p>{escape(what)} It is for {escape(app_name(app))}.</p><p>The pin is in {escape(where.as_posix())}. A new pin "
            "comes with a release of the app, tried on the device first. Nothing is installed from here.</p>")


def _sha256(url: str, ask: Get) -> str:
    """The file's SHA-256; "" when it is gone."""
    try:
        return hashlib.sha256(ask(url)).hexdigest()
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return ""


def firmware(checkout: Path, ask: Get) -> Source:
    pinned = constants(checkout / FIRMWARE)["PINNED"]
    where = FIRMWARE_RAW.fullmatch(str(pinned["url"]))
    if where is None:
        raise ValueError("firmware.py pins no file at a commit on GitHub")
    repo, commit, path = where.groups()
    raw = f"https://raw.githubusercontent.com/{repo}/{{}}/{path}"
    at_commit, at_head = _sha256(raw.format(commit), ask), _sha256(raw.format("HEAD"), ask)
    problem = ""
    if at_commit != pinned["sha256"]:
        problem = f"The pinned file is {'gone' if not at_commit else 'another file now'}. The app cannot download it."
    updates = () if at_head == pinned["sha256"] else (
        Update("The file on the default branch", commit[:7], "changed" if at_head else "gone"),)
    return Source("pin-firmware", "HD Camera firmware", updates, problem=problem, group="pins", detail=commit[:7],
                  about=_about("hdcam", "The firmware file for the PS5 HD Camera, pinned at a commit.", FIRMWARE),
                  links=((f"{repo} on GitHub", f"https://github.com/{repo}"),
                         ("Its changes", f"https://github.com/{repo}/commits/HEAD/{path}")))


def helixsr(checkout: Path, ask: Get) -> Source:
    values = constants(checkout / HELIXSR)
    known = str(values["KNOWN_VERSION"])
    releases = json.loads(ask(f"https://api.github.com/repos/{HELIXSR_REPO}/releases?per_page=30"))
    tags = [str(r.get("tag_name", "")) for r in releases if not r.get("prerelease") and not r.get("draft")]
    major = int(values["SUPPORTED_MAJOR"])
    newest = max((tag for tag in tags if numbers(tag)[:1] <= (major,)), key=numbers, default="").lstrip("v")
    later = max(tags, key=numbers, default="").lstrip("v")
    beyond = f" HelixSR {later} is out too." if numbers(later) > numbers(newest) else ""
    updates = (Update("HelixSR", known, newest),) if numbers(newest) > numbers(known) else ()
    return Source("pin-helixsr", "HelixSR", updates, group="pins", detail=known,
                  about=_about("upscale", "The newest HelixSR release the app was checked against. "
                               f"{major}.x is the last version the app sets up.{beyond}", HELIXSR),
                  links=(("HelixSR on GitHub", f"https://github.com/{HELIXSR_REPO}/releases"),))


def ffmpeg(checkout: Path, ask: Get) -> Source:
    pinned = tool("move_pin").shell_constants((checkout / FFMPEG).read_text(encoding="utf-8"))["FFMPEG_VERSION"]
    newest = tool("move_pin").newest_ffmpeg(pinned, ask)
    updates = (Update("FFmpeg", pinned, newest),) if numbers(newest) > numbers(pinned) else ()
    branch = ".".join(pinned.split(".")[:2])
    return Source("pin-ffmpeg", "FFmpeg", updates, group="pins", detail=pinned,
                  move=move_step("ffmpeg", f"FFmpeg {newest}") if updates else None,
                  about=_about("rplay", f"The video decoder's FFmpeg, built from source. It stays on the {branch} branch.",
                               FFMPEG)
                  + "<p><b>Move pin</b> checks the signature of the new release and writes it into this checkout.</p>",
                  links=(("FFmpeg's releases", "https://ffmpeg.org/download.html#releases"),))


PINS: tuple[tuple[str, str, Path, Callable[[Path, Get], Source]], ...] = (
    ("pin-firmware", "HD Camera firmware", FIRMWARE, firmware),
    ("pin-helixsr", "HelixSR", HELIXSR, helixsr),
    ("pin-ffmpeg", "FFmpeg", FFMPEG, ffmpeg),
)


def read(ask: Get = get, checkout: Path = CHECKOUT) -> tuple[Source, ...]:
    """Every pin's card, all asked at the same time."""
    def card(pin) -> Source:
        key, name, _path, job = pin
        try:
            return job(checkout, ask)
        except (OSError, ValueError, KeyError, TypeError, tool("move_pin").CheckError) as exc:
            return Source(key, name, error=str(exc), group="pins")
    there = [pin for pin in PINS if (checkout / pin[2]).is_file()]
    with ThreadPoolExecutor(max_workers=max(1, len(there))) as pool:
        return tuple(pool.map(card, there))
