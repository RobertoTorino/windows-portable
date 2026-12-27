#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Upstream check: is every emulator that Game Loader installs still the newest stable release?

    python3 tools/check_upstream.py [--report FILE] [emulator ...]      # every emulator when none is named

Game Loader pins one release of each emulator in its engines/<emulator>_install.py: REPO, its GitHub repository;
VERSION (or TAG), the release; ASSET, the file it downloads; SHA256, the checksum it was tried with; and, where the
file is published in another repository than the releases (RPCS3's
builds, in RPCS3/rpcs3-binaries-win, a release per build), BUILDS, that repository, and BUILD_TAG, the file's release there. They are read here without importing the app, from every
apps/<name>/<package>/engines/<emulator>_install.py of the suite. For each:
 * the latest stable release: newer than the pin means a new version of the app, which brings it once tried on the
   device (owner, 29-10-2026: a new emulator can break things, so it never reaches the device without a release of
   the app); the report names the release and the constant to move. An emulator that publishes a build for every
   change (CADENCE = "daily": RPCS3, Vita3K, Xenia) is compared as a build (owner,
   04-11-2026: they come in): a higher build number (RPCS3, Vita3K), or a release published after PUBLISHED (Xenia, whose
   tags are commits) is a newer build, which a new version of the app could bring once tried on the device;
 * the pinned release's asset: GitHub's published SHA-256 for it must still be the pinned one (a replaced file would
   fail every install).

Exit code 0: all in step; 1: an upstream moved (the report says what); 2: one could not be checked (network, GitHub's
rate limit). --report FILE writes what moved as Markdown, for the "Upstream review (Windows Portable Suite)" issue
(empty when all are in step). The weekly workflow .github/workflows/upstream.yml runs it; with
GITHUB_TOKEN set it asks GitHub's API as that token. Nothing is changed or published. The BC250 suite has its own
(bc250-bazzite/tools/check_upstream.py): each suite stands apart."""

from __future__ import annotations

import ast
import json
import os
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent
API = "https://api.github.com/repos/{repo}"
TIMEOUT = 30
SUFFIX = "_install.py"
TITLE = "Upstream review (Windows Portable Suite)"

Fetch = Callable[[str], bytes]


class CheckError(Exception):
    pass


def fetch(url: str) -> bytes:
    headers = {"User-Agent": "windows-portable-check-upstream", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=TIMEOUT) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        raise CheckError(f"{url}: GitHub answered {error.code}") from error
    except (urllib.error.URLError, OSError) as error:
        raise CheckError(f"{url}: {getattr(error, 'reason', error)}") from error


@dataclass(frozen=True)
class Pin:
    """What an engine pins, from its _install.py."""
    key: str                                    # the engine: "ppsspp"
    name: str                                   # the emulator, as its RELEASE names it: "PPSSPP"
    app: str                                    # the app that installs it, its APP_NAME: "Game Loader"
    repo: str                                   # "hrydgard/ppsspp"
    version: str                                # "1.20.4"
    tag: str                                    # "v1.20.4"
    asset: str                                  # "PPSSPP-v1.20.4-Windows-x64.zip"
    sha256: str
    where: str                                  # "VERSION in apps/loader/game_loader/engines/ppsspp_install.py"
    asset_repo: str = ""                        # where the file is, when not *repo*: "RPCS3/rpcs3-binaries-win"
    asset_tag: str = ""                         # its release there: "build-<commit>"
    daily: bool = False                         # a build for every change (CADENCE = "daily"): compared as a build
    published: str = ""                         # PUBLISHED: a daily build tagged with its commit (Xenia), its date

    @property
    def file_repo(self) -> str:
        return self.asset_repo or self.repo

    @property
    def file_tag(self) -> str:
        return self.asset_tag or self.tag


def _constants(path: Path) -> dict[str, str]:
    """The module's plain constants as text, f-strings and names worked out from the constants before them
    (TAG = f"v{VERSION}", TAG = VERSION)."""
    found: dict[str, str] = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)):
            continue
        value = node.value
        if isinstance(value, ast.Constant) and isinstance(value.value, (str, int)):
            found[node.targets[0].id] = str(value.value)
        elif isinstance(value, ast.Name) and value.id in found:     # TAG = VERSION
            found[node.targets[0].id] = found[value.id]
        elif isinstance(value, ast.JoinedStr):
            parts = []
            for part in value.values:
                if isinstance(part, ast.Constant):
                    parts.append(str(part.value))
                elif isinstance(part, ast.FormattedValue) and isinstance(part.value, ast.Name) \
                        and part.value.id in found:
                    parts.append(found[part.value.id])
                else:
                    break
            else:
                found[node.targets[0].id] = "".join(parts)
    return found


def _release_name(path: Path) -> str:
    """The emulator's name: the first argument of RELEASE = Release("PPSSPP", ...); "" without one."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "RELEASE" \
                and isinstance(node.value, ast.Call) and node.value.args \
                and isinstance(node.value.args[0], ast.Constant):
            return str(node.value.args[0].value)
    return ""


def pins(suite: Path = SUITE) -> list[Pin]:
    """Every engine whose _install.py pins a release (REPO, VERSION or TAG, ASSET, SHA256), by name."""
    found = []
    for path in sorted(suite.glob(f"apps/*/*/engines/*{SUFFIX}")):
        values = _constants(path)
        if not {"REPO", "ASSET", "SHA256"} <= set(values) or not ({"VERSION", "TAG"} & set(values)):
            continue
        package = path.parent.parent
        init = _constants(package / "__init__.py") if (package / "__init__.py").is_file() else {}
        key = path.name.removesuffix(SUFFIX)
        version = values.get("VERSION") or values["TAG"].lstrip("v")
        constant = "VERSION" if "VERSION" in values else "TAG"
        found.append(Pin(key, _release_name(path) or key, init.get("APP_NAME", package.name), values["REPO"],
                         version, values.get("TAG", f"v{version}"), values["ASSET"], values["SHA256"].lower(),
                         f"{constant} in {path.relative_to(suite).as_posix()}",
                         values.get("BUILDS", ""), values.get("BUILD_TAG", ""), values.get("CADENCE") == "daily",
                         values.get("PUBLISHED", "")))
    return found


def _version(tag: str) -> tuple[int, ...]:
    parts = tag.lstrip("v.").split("-")[0].split(".")
    return tuple(int(p) for p in parts if p.isdigit())


@dataclass
class Report:
    pin: Pin
    latest: str = ""
    drift: list[str] = field(default_factory=list)
    fine: list[str] = field(default_factory=list)
    newer: bool = False                         # a newer release or build is out (Nexus Dependencies' arrow)
    broken: list[str] = field(default_factory=list)     # of drift: why every install of the pin fails now

    def text(self) -> str:
        latest = f"{'newest build' if self.pin.daily else 'latest stable'} {self.latest or 'unknown'}"
        head = f"{self.pin.name}: pinned {self.pin.version}, {latest}. " + ("In step." if not self.drift else "Moved:")
        return "\n".join([head] + [f"  - {line}" for line in self.drift] + [f"  ok {line}" for line in self.fine])


def _newer_build(pin: Pin, tag: str, published: str) -> bool:
    """Whether the newest daily build *tag* (published at *published*) is newer than the pin: published later for a
    build tagged with its commit (PUBLISHED, ISO 8601 in UTC, compared as text), else a higher build number."""
    if pin.published:
        return bool(tag) and tag != pin.tag and published > pin.published
    number, pinned = _build(tag), _build(pin.version)
    return number > pinned > 0


def _build(version: str) -> int:
    """The build number at the end: 4282, and 20783 of RPCS3's "0.0.44-20783". 0 without one."""
    last = version.rsplit("-", 1)[-1]
    return int(last) if last.isdigit() else 0


def check(pin: Pin, get: Fetch = fetch) -> Report:
    report = Report(pin)
    if pin.daily:
        latest = json.loads(get(f"{API.format(repo=pin.file_repo)}/releases/latest"))
        # RPCS3's builds are tagged with their commit, and named "0.0.44-20783"
        tag, published = str(latest.get("name" if pin.asset_repo else "tag_name", "")), str(latest.get("published_at", ""))
        report.latest = tag
        if _newer_build(pin, tag, published):
            report.newer = True
            later = f", {_build(tag) - _build(pin.version)} builds later" if not pin.published else ""
            report.drift.append(f"build {tag} is out ({published[:10]}{later}): a new version of {pin.app} could "
                                f"bring it, once tried on the device ({pin.where}). "
                                f"{latest.get('html_url', '')}")
        else:
            report.fine.append(f"no build newer than {pin.version}")
    else:
        latest = json.loads(get(f"{API.format(repo=pin.repo)}/releases/latest"))
        tag = str(latest.get("tag_name", ""))
        report.latest = tag.lstrip("v.")            # v1.20.4, and shadPS4's v.0.20.0
        if tag and _version(tag) > _version(pin.version):
            report.newer = True
            report.drift.append(f"{tag} is out ({str(latest.get('published_at', ''))[:10]}): a new version of "
                                f"{pin.app} brings it, once tried on the device ({pin.where}). "
                                f"{latest.get('html_url', '')}")
        else:
            report.fine.append(f"no stable release newer than {pin.version}")
    pinned = json.loads(get(f"{API.format(repo=pin.file_repo)}/releases/tags/{pin.file_tag}"))
    asset = next((a for a in pinned.get("assets", []) if a.get("name") == pin.asset), None)
    if asset is None:
        report.broken.append(f"{pin.asset} is gone from {pin.file_tag}: every install of {pin.name} fails now.")
    else:
        digest = str(asset.get("digest") or "")
        if digest.startswith("sha256:") and digest[7:].lower() != pin.sha256:
            report.broken.append(f"{pin.asset} of {pin.file_tag} was replaced: GitHub publishes {digest[7:]}, the app pins "
                                f"{pin.sha256}; every install of {pin.name} fails now.")
        else:
            report.fine.append(f"{pin.asset} is the pinned file" if digest else f"{pin.asset} is there")
    report.drift += report.broken
    return report


def markdown(reports: list[Report], failed: list[str]) -> str:
    """The issue's body: each emulator that moved with what to do, and those that could not be checked."""
    parts = [f"### {report.pin.name}\n\nPinned {report.pin.version}, "
             + f"{'newest build' if report.pin.daily else 'latest stable'} {report.latest or 'unknown'}"
             + ".\n\n" + "\n".join(f"- {line}" for line in report.drift) for report in reports if report.drift]
    if parts and failed:
        parts.append("Not checked this week: " + "; ".join(failed))
    if parts:
        parts.insert(0, "The weekly upstream check (tools/check_upstream.py) found emulators that "
                        "moved since the apps pinned them. A newer emulator reaches the device only with a new "
                        "release of its app, tried first. Close this issue once they are handled; next week opens a "
                        "new one when something moved again.")
    return "\n\n".join(parts) + ("\n" if parts else "")


def main(argv: list[str] | None = None, get: Fetch = fetch, suite: Path = SUITE) -> int:
    argv = list(argv or [])
    report_file = None
    if "--report" in argv:
        at = argv.index("--report")
        if at + 1 >= len(argv):
            print("--report needs a file", file=sys.stderr)
            return 2
        report_file = Path(argv[at + 1])
        del argv[at:at + 2]
    found = {pin.key: pin for pin in pins(suite)}
    unknown = [name for name in argv if name not in found]
    if unknown:
        print(f"Unknown: {', '.join(unknown)}; known: {', '.join(found)}", file=sys.stderr)
        return 2
    code = 0
    reports, failed = [], []
    for name in argv or list(found):
        pin = found[name]
        try:
            report = check(pin, get)
        except (CheckError, ValueError) as error:
            print(f"{pin.name} could not be checked: {error}", file=sys.stderr)
            failed.append(f"{pin.name} ({error})")
            code = 2
            continue
        reports.append(report)
        text = report.text()
        print(text)
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as out:
                out.write("```\n" + text + "\n```\n")
        if report.drift and code == 0:
            code = 1
    if report_file is not None:
        report_file.write_text(markdown(reports, failed), encoding="utf-8")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
