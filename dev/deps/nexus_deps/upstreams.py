# SPDX-License-Identifier: GPL-3.0-or-later
"""The emulators Game Loader installs, each with the build it was tried with and the newest one on GitHub. The pins and
the question are tools/check_upstream.py's, which the weekly Upstream workflow asks too, so there is no list to keep in
step here. A newer build comes with a release of the app, tried on the device first: nothing is installed from here.
Move pin puts it in this checkout (tools/move_pin.py).

named_once() is for the hourly check: it says each newer version once."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
import urllib.error
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import cache
from html import escape
from pathlib import Path

from nexus_shared.folders import app_data

from . import APP_ID, CHECKOUT
from .fixes import Step
from .system import Source, Update
from .tools import tool

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)     # a background command shows no console window
TIMEOUT = 15
MOVE_PIN = Path("tools") / "move_pin.py"
Get = Callable[[str], bytes]             # a URL -> its body


@cache
def github_token() -> str:
    """GITHUB_TOKEN or GH_TOKEN, else the token of a gh login (gh auth token); "" without one. With a token GitHub
    allows 5,000 requests an hour instead of 60. It is only sent to GitHub's API and never stored here."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    gh = shutil.which("gh")
    if token or not gh:
        return token
    try:
        done = subprocess.run([gh, "auth", "token"], capture_output=True, text=True, timeout=10, creationflags=NO_WINDOW)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def get(url: str, opener=urllib.request.urlopen) -> bytes:
    """A URL's body; GitHub's API signed in when the machine is. A refused token (401) is asked again without it."""
    headers = {"User-Agent": APP_ID}
    api = url.startswith("https://api.github.com/")
    if api:
        headers["Accept"] = "application/vnd.github+json"
    token = github_token() if api else ""
    for signed in ([True, False] if token else [False]):
        asked = headers | ({"Authorization": f"Bearer {token}"} if signed else {})
        try:
            with opener(urllib.request.Request(url, headers=asked), timeout=TIMEOUT) as response:
                return response.read(8 * 1024 * 1024)
        except urllib.error.HTTPError as exc:
            if signed and exc.code == 401:
                continue
            if exc.code in (403, 429) and exc.headers.get("x-ratelimit-remaining") == "0":
                raise OSError(_limit(exc.headers.get("x-ratelimit-reset"), signed)) from None
            raise
    raise OSError("no answer")              # not reached: the unsigned request returns or raises


def _limit(reset: str | None, signed: bool) -> str:
    try:
        until = time.strftime(" until %H:%M", time.localtime(int(reset or "")))
    except ValueError:
        until = ""
    more = "" if signed else ". Signed in with gh (gh auth login) it is 5,000 requests an hour instead of 60"
    return f"GitHub's hourly limit is used up{until}{more}"


def numbers(version: str) -> tuple[int, ...]:
    """"v.0.21.0" -> (0, 21), for comparing: trailing zeros dropped."""
    values = [int(found) for found in re.findall(r"\d+", version)]
    while values and values[-1] == 0:
        values.pop()
    return tuple(values)


def app_name(key: str, checkout: Path = CHECKOUT) -> str:
    """The app as the portal names it."""
    entry = tomllib.loads((checkout / "portal" / "apps.toml").read_text(encoding="utf-8"))["apps"].get(key, {})
    return str(entry.get("name", key))


def move_step(key: str, title: str, checkout: Path = CHECKOUT) -> Step | None:
    """Move pin: tools/move_pin.py for one pin. None when the checkout has no such tool."""
    path = checkout / MOVE_PIN
    return Step("pin", title, (sys.executable, str(path), key)) if path.is_file() else None


def check(pin, ask: Get = get) -> Source:
    """An emulator's card: the build the app was tried with, and the newest on GitHub."""
    key = f"upstream-{pin.key}"
    links = ((f"{pin.name} on GitHub", f"https://github.com/{pin.repo}"),
             ("Releases", f"https://github.com/{pin.repo}/releases"))
    about = (f"<p>{escape(pin.app)} installs the build it was tried with: <b>{escape(pin.version)}</b>. A newer build comes "
             f"with a release of the app, tried on the device first. Nothing is installed from here.</p>"
             f"<p>The pin is {escape(pin.where)}. <b>Move pin</b> writes the newest build into it, in this checkout.</p>")
    try:
        report = tool("check_upstream").check(pin, ask)
    except (tool("check_upstream").CheckError, OSError, ValueError) as exc:
        return Source(key, pin.name, error=str(exc), group="emulators", about=about, links=links)
    updates = (Update(pin.name, pin.version, report.latest),) if report.newer else ()
    return Source(key, pin.name, updates, group="emulators", about=about, links=links, detail=pin.version,
                  problem=" ".join(report.broken),
                  move=move_step(pin.key, f"{pin.name} {report.latest}") if updates else None)


def read(ask: Get = get, checkout: Path = CHECKOUT) -> tuple[Source, ...]:
    """Every emulator's card, all asked at the same time."""
    pins = tool("check_upstream").pins(checkout)
    with ThreadPoolExecutor(max_workers=max(1, len(pins))) as pool:
        return tuple(pool.map(lambda pin: check(pin, ask), pins))


# --- What the hourly check said before ----------------------------------------------------------------------------

def state_path() -> Path:
    return app_data(APP_ID) / "named.json"                  # %LOCALAPPDATA%\nexus-deps


def named_once(sources: tuple[Source, ...], path: Path | None = None) -> tuple[Source, ...]:
    """The cards without the news the hourly check named before; it remembers what it names now."""
    path = path or state_path()
    try:
        named = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(named, dict):
            named = {}
    except (OSError, ValueError):
        named = {}
    fresh = []
    for source in sources:
        if source.error:
            fresh.append(source)
            continue
        before = set(named.get(source.key, []))
        updates = tuple(update for update in source.updates if update.latest not in before)
        problem = "" if source.problem in before else source.problem
        fresh.append(replace(source, updates=updates, problem=problem))
        named[source.key] = sorted(before | {update.latest for update in source.updates} | ({source.problem} - {""}))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(named, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:
        pass                            # nothing remembered: the next look says it again
    return tuple(fresh)


__all__ = ["app_name", "check", "get", "move_step", "named_once", "numbers", "read"]
