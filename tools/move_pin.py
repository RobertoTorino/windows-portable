#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Move pin: put the pin of one of Game Loader's emulators on its upstream's newest build, in one command.

    python tools/move_pin.py ppsspp [pcsx2] [rpcs3] [shadps4] [vita3k] [xenia] [ffmpeg]
    python tools/move_pin.py --dry-run xenia       # say what would change, write nothing

For each emulator named it asks GitHub for the newest build, as tools/check_upstream.py and Nexus Dependencies do, and
writes what GitHub publishes for it into engines/<emulator>_install.py: the version, the file, the SHA-256, the size and,
where the pin has them, the commit and the day. A build GitHub publishes without a SHA-256 is refused. Then it adds the
app's CHANGELOG entry (Added, "Not tried on the device yet.") and ends with the lines that still name the old build
(comments, tests, the wiki), to look at by hand.

What "newest" is: the latest stable release of PPSSPP, PCSX2 and shadPS4, the Windows build of RPCS3's latest tagged
version (a pin on a later build stays), and the latest build of Vita3K and Xenia Canary, which have no stable releases.

ffmpeg moves Remote Play's FFmpeg to the newest release on its pinned branch (7.1.x), never to a newer branch.
ffmpeg.org publishes no SHA-256, so the tool downloads the release's tarball and its signature. It checks the signature
against FFmpeg's release key with gpg (the one on PATH, else Git for Windows' own), in a keyring of its own, then takes
the tarball's SHA-256. It writes FFMPEG_VERSION and FFMPEG_SHA256 into native/ffmpeg/build.sh, with the day of the
check, and the version into native/build.rs. Then it adds the app's CHANGELOG entry.

It changes the working tree only. The build still has to be tried on the device, and the release is the owner's. Exits
with 0 when every pin named is on its newest build, 2 when one could not be moved."""

from __future__ import annotations

import ast
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zoneinfo
from collections.abc import Callable
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent
ENGINES = Path("apps") / "loader" / "game_loader" / "engines"
NAMES = {"pcsx2": "PCSX2", "ppsspp": "PPSSPP", "rpcs3": "RPCS3", "shadps4": "shadPS4", "vita3k": "Vita3K", "xenia": "Xenia"}
API = "https://api.github.com/repos/{repo}"
TIMEOUT = 30
SHA = "sha256:"
SHAD_ASSET = re.compile(r"shadps4-win64-sdl-(.+)\.zip")
VITA3K_ASSET = re.compile(r"vita3k-(\d+)-[0-9a-f]{7,40}-windows-x86_64\.7z")
RPCS3_ASSET = re.compile(r"rpcs3-v(\d+(?:\.\d+)+)-(\d+)-[0-9a-f]{8}_win64_msvc\.7z")
LOOK_IN = ("apps", "docs", "tools/installer-tests")                # where a line may still name the old build

Fetch = Callable[[str], bytes]
Values = dict[str, "str | int"]             # the constants of an _install.py a build gives, by name


class CheckError(Exception):
    pass


def fetch(url: str) -> bytes:
    headers = {"User-Agent": "windows-portable-move-pin"}
    github = "github" in url.split("/")[2]      # GitHub's API and raw files; PyPI and FFmpeg's site as they are
    if github:
        headers["Accept"] = "application/vnd.github+json"
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=TIMEOUT) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        raise CheckError(f"{url}: {'GitHub' if github else 'the server'} answered {error.code}") from error
    except (urllib.error.URLError, OSError) as error:
        raise CheckError(f"{url}: {getattr(error, 'reason', error)}") from error


def constants(path: Path) -> Values:
    """A module's plain constants, read without importing it."""
    values: Values = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and isinstance(node.value, ast.Constant) and isinstance(node.value.value, (str, int))):
            values[node.targets[0].id] = node.value.value
    return values


def _version(tag: str) -> tuple[int, ...]:
    parts = tag.lstrip("v.").split("-")[0].split(".")
    return tuple(int(p) for p in parts if p.isdigit())


def _file(release: dict, name: str | re.Pattern) -> tuple[re.Match | None, Values]:
    """*release*'s file of that name (or the first that matches the pattern): the match, its SHA-256 and its size, as
    GitHub publishes them."""
    tag = release.get("tag_name", "the release")
    for asset in release.get("assets", []):
        found = str(asset.get("name", ""))
        match = None if isinstance(name, str) else name.fullmatch(found)
        if found != name and match is None:
            continue
        digest = str(asset.get("digest") or "")
        if not digest.startswith(SHA):
            raise CheckError(f"{tag}'s {found} is published without a SHA-256")
        return match, {"SHA256": digest[len(SHA):], "SIZE": int(asset["size"])}
    raise CheckError(f"{tag} has no {name if isinstance(name, str) else 'Windows build'}")


def newest(key: str, pin: Values, get: Fetch = fetch) -> Values:
    """The newest build of the emulator *key*: the constants of its _install.py."""
    repo = str(pin["REPO"])
    latest = json.loads(get(f"{API.format(repo=repo)}/releases/latest"))
    tag = str(latest.get("tag_name", ""))
    if not tag:
        raise CheckError(f"{repo} has no latest release")
    version = tag.lstrip("v.")
    if key == "rpcs3":                              # the build of the tagged version is in a repository of its own
        commit = str(json.loads(get(f"{API.format(repo=repo)}/commits/{tag}"))["sha"])
        latest = json.loads(get(f"{API.format(repo=pin['BUILDS'])}/releases/tags/build-{commit}"))
        match, values = _file(latest, RPCS3_ASSET)
        return {"LANDMARK": match[1], "BUILD": int(match[2]), "COMMIT": commit, "ASSET": match[0], **values}
    if key == "shadps4":
        match, values = _file(latest, SHAD_ASSET)
        return {"VERSION": version, "ASSET": match[0], **values}
    if key == "vita3k":
        match, values = _file(latest, VITA3K_ASSET)
        if match[1] != tag:
            raise CheckError(f"build {tag} has the archive of build {match[1]}")
        return {"VERSION": tag, "ASSET": match[0], **values}
    if key == "xenia":
        return {"VERSION": tag, **_file(latest, str(pin["ASSET"]))[1], "PUBLISHED": str(latest["published_at"])}
    name = f"PPSSPP-{tag}-Windows-x64.zip" if key == "ppsspp" else f"pcsx2-{tag}-windows-x64-Qt.7z"
    return {"VERSION": version, **_file(latest, name)[1]}


def label(values: Values) -> str:
    """How the CHANGELOG names a build: "1.20.4", "0.0.43-20395"."""
    return f"{values['LANDMARK']}-{values['BUILD']}" if "LANDMARK" in values else str(values["VERSION"])


def rewrite(text: str, values: Values) -> str:
    """*text* (an _install.py) with each constant of *values* set, its comment kept in its column. A constant that is
    not there exactly once as a plain value is an error."""
    for name, value in values.items():
        line = re.compile(rf'^({name} = )("[^"\n]*"|[\d_]+)([ \t]*)(#.*)?$', re.MULTILINE)
        found = line.findall(text)
        if len(found) != 1:
            raise CheckError(f"{name} is written {len(found)} times as a plain value, not once")

        def put(match: re.Match, value: str | int = value) -> str:
            plain = isinstance(value, str) or "_" not in match[2]
            start = match[1] + (json.dumps(value) if plain else f"{value:_}")
            if not match[4]:
                return start
            column = len(match[1] + match[2] + match[3])
            return start.ljust(max(column, len(start) + 2)) + match[4]

        text = line.sub(put, text)
    return text


def now() -> str:
    """The CHANGELOG's time: Amsterdam's."""
    return datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Amsterdam")).strftime("%d-%m-%Y %H:%M:%S")


def add_entry(changelog: Path, sentence: str, stamp: str) -> None:
    """A new entry on top of *changelog*, before its newest one."""
    text = changelog.read_text(encoding="utf-8")
    at = text.find("Changelog: ")
    at = len(text) if at < 0 else at
    entry = f"Changelog: {stamp}\n\n{sentence}\n\n"
    changelog.write_text(text[:at] + entry + text[at:], encoding="utf-8", newline="\n")


def leftovers(suite: Path, old: str, skip: Path) -> list[str]:
    """The lines under the apps, the wiki and the installer tests that still name *old*, as "file:line: text". The
    CHANGELOGs are history and keep it."""
    lines = []
    for folder in LOOK_IN:
        for path in sorted((suite / folder).rglob("*")):
            if path.suffix not in (".py", ".ps1", ".md", ".toml", ".json") or path.name == "CHANGELOG" or path == skip:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            lines += [f"{path.relative_to(suite).as_posix()}:{number}: {line.strip()[:110]}"
                      for number, line in enumerate(text.splitlines(), 1) if old in line]
    return lines


def move(key: str, get: Fetch = fetch, dry_run: bool = False, suite: Path = SUITE, stamp: str | None = None) -> bool:
    """Moves an emulator's pin and says what it did. True when its _install.py changed (or would, with *dry_run*)."""
    title, path = NAMES[key], suite / ENGINES / f"{key}_install.py"
    pin = constants(path)
    values = newest(key, pin, get)
    old, new = label(pin), label(values)
    if old == new:
        print(f"{title}: {old} is the newest build, and the pin is on it.")
        return False
    if key == "rpcs3" and int(pin["BUILD"]) > int(values["BUILD"]):     # a later build than the tagged one, on purpose
        print(f"{title}: the pin is on {old}, later than the newest tagged build ({new}).")
        return False
    text = rewrite(path.read_text(encoding="utf-8"), values)
    print(f"{title}: {'would move' if dry_run else 'moved'} to {new}.")
    for constant, value in values.items():
        if pin.get(constant) != value:
            print(f"  {constant} {pin.get(constant)} -> {value}")
    if dry_run:
        return True
    path.write_text(text, encoding="utf-8", newline="\n")
    add_entry(path.parents[2] / "CHANGELOG",
              f"Added. Game Loader installs {title} {new}. It was {old}. Not tried on the device yet.", stamp or now())
    still = leftovers(suite, old, path) if len(old) >= 4 else []
    if still:
        print(f"  Still naming {old}, to look at by hand:")
        for line in still:
            print(f"    {line}")
    return True


# --- Remote Play's FFmpeg -----------------------------------------------------------------------------------------

FFMPEG_BUILD = SUITE / "apps" / "rplay" / "native" / "ffmpeg" / "build.sh"
FFMPEG_RS = SUITE / "apps" / "rplay" / "native" / "build.rs"            # names the same version
FFMPEG_TAGS = API.format(repo="FFmpeg/FFmpeg") + "/git/matching-refs/tags/n"   # as Nexus Dependencies asks
FFMPEG_TAG = re.compile(r"refs/tags/n(\d+(?:\.\d+)+)")
FFMPEG_TARBALL = "https://ffmpeg.org/releases/ffmpeg-{version}.tar.xz"     # build.sh downloads the same
FFMPEG_KEY = "https://ffmpeg.org/ffmpeg-devel.asc"
FFMPEG_FINGERPRINT = "FCF986EA15E6E293A5644F10B4322F04D67658D8"   # FFmpeg release signing key: it signed 7.1.5 and 7.1.6


def shell_constants(text: str) -> dict[str, str]:
    """A shell script's NAME=value lines."""
    return dict(re.findall(r"^([A-Z0-9_]+)=(\S+)", text, re.MULTILINE))


def newest_ffmpeg(pinned: str, get: Fetch = fetch) -> str:
    """The newest FFmpeg release on *pinned*'s branch: 7.1.6 for 7.1.5, never 8.0."""
    refs = json.loads(get(FFMPEG_TAGS))
    branch = pinned.split(".")[:2]
    versions = [m[1] for m in (FFMPEG_TAG.fullmatch(str(r.get("ref", ""))) for r in refs if isinstance(r, dict)) if m]
    on_branch = [v for v in versions if v.split(".")[:2] == branch]
    if not on_branch:
        raise CheckError(f"FFmpeg has no release tag on the {'.'.join(branch)} branch")
    return max(on_branch, key=_version)


def git_tool(name: str) -> str | None:
    """A program on PATH, else the one Git for Windows brings in its usr\\bin (gpg is not on Windows' PATH)."""
    found = shutil.which(name)
    git = shutil.which("git")
    if not found and git:
        bundled = Path(git).resolve().parents[1] / "usr" / "bin" / f"{name}.exe"
        found = str(bundled) if bundled.is_file() else None
    return found


def signed_by(status: str) -> set[str]:
    """The fingerprints of the good signatures in gpg's --status-fd output: the key that signed and its primary."""
    found = set()
    for line in status.splitlines():
        parts = line.split()
        if parts[:2] == ["[GNUPG:]", "VALIDSIG"] and len(parts) > 2:
            found.update((parts[2], parts[-1]))
    return found


def verify_signature(data: bytes, signature: bytes, key: bytes) -> None:
    """*signature* is a good signature of *data* by FFmpeg's release key (FFMPEG_FINGERPRINT). gpg checks it in a
    keyring of its own that holds *key* alone, so the user's keyring stays as it is."""
    gpg = git_tool("gpg")
    if not gpg:
        raise CheckError("gpg is needed to check FFmpeg's signature: Git for Windows brings it")
    with tempfile.TemporaryDirectory() as folder:
        files = Path(folder)
        home = files / "gnupg"
        home.mkdir(mode=0o700)
        for name, content in (("key.asc", key), ("ffmpeg.tar.xz", data), ("ffmpeg.tar.xz.asc", signature)):
            (files / name).write_bytes(content)
        # Paths relative to the folder: Git for Windows' gpg is an MSYS program and reads C:\... as a relative path
        base = [gpg, "--batch", "--no-tty", "--homedir", home.name]
        subprocess.run([*base, "--import", "key.asc"], cwd=files, capture_output=True, check=False)
        done = subprocess.run([*base, "--status-fd", "1", "--verify", "ffmpeg.tar.xz.asc", "ffmpeg.tar.xz"],
                              cwd=files, capture_output=True, text=True, check=False)
        gpgconf = git_tool("gpgconf")
        if gpgconf:
            subprocess.run([gpgconf, "--homedir", home.name, "--kill", "all"], cwd=files, capture_output=True,
                           check=False)
    if FFMPEG_FINGERPRINT not in signed_by(done.stdout):
        raise CheckError("the tarball has no good signature by FFmpeg's release key")


def ffmpeg_sha256(version: str, get: Fetch = fetch,
                  verify: Callable[[bytes, bytes, bytes], None] = verify_signature) -> str:
    """The SHA-256 of FFmpeg *version*'s tarball, once its signature checks out."""
    url = FFMPEG_TARBALL.format(version=version)
    data = get(url)
    verify(data, get(url + ".asc"), get(FFMPEG_KEY))
    return hashlib.sha256(data).hexdigest()


def rewrite_ffmpeg(build: str, rs: str, version: str, sha256: str, day: str) -> tuple[str, str]:
    """build.sh with FFMPEG_VERSION, and FFMPEG_SHA256 with the day its signature was checked, its comment kept in
    its column; build.rs with the same version. A line that is not there exactly once is an error."""
    lines = (
        (re.compile(r"^FFMPEG_VERSION=\S+$", re.MULTILINE), lambda m: f"FFMPEG_VERSION={version}"),
        (re.compile(r"^(FFMPEG_SHA256=)[0-9a-f]+([ \t]*)#.*$", re.MULTILINE),
         lambda m: f"{m[1]}{sha256}{m[2]}# signature checked {day}"),
    )
    for line, put in lines:
        if len(line.findall(build)) != 1:
            raise CheckError(f"build.sh has {line.pattern} {len(line.findall(build))} times, not once")
        build = line.sub(put, build)
    const = re.compile(r'(const FFMPEG_VERSION: &str = ")[^"]+(";)')
    if len(const.findall(rs)) != 1:
        raise CheckError("build.rs does not name FFMPEG_VERSION once")
    return build, const.sub(lambda m: f"{m[1]}{version}{m[2]}", rs)


def move_ffmpeg(get: Fetch = fetch, dry_run: bool = False, build: Path = FFMPEG_BUILD, rs: Path = FFMPEG_RS,
                stamp: str | None = None, verify: Callable[[bytes, bytes, bytes], None] = verify_signature) -> bool:
    """Moves Remote Play's FFmpeg to the newest release on its branch and says what it did. True when build.sh
    changed (or would, with *dry_run*)."""
    old = shell_constants(build.read_text(encoding="utf-8"))["FFMPEG_VERSION"]
    version = newest_ffmpeg(old, get)
    if _version(version) <= _version(old):
        print(f"FFmpeg: {old} is the newest release on its branch, and the pin is on it.")
        return False
    if dry_run:
        print(f"FFmpeg: would move to {version}, after its signature checks out.")
        return True
    stamp = stamp or now()
    sha256 = ffmpeg_sha256(version, get, verify)
    new_build, new_rs = rewrite_ffmpeg(build.read_text(encoding="utf-8"), rs.read_text(encoding="utf-8"), version,
                                       sha256, stamp[:10])
    build.write_text(new_build, encoding="utf-8", newline="\n")
    rs.write_text(new_rs, encoding="utf-8", newline="\n")
    print(f"FFmpeg: moved to {version}. Its signature checks out.")
    print(f"  FFMPEG_VERSION {old} -> {version}")
    print(f"  FFMPEG_SHA256 -> {sha256}")
    app = build.parents[2]
    add_entry(app / "CHANGELOG", f"Fixed. The video decoder is built from FFmpeg {version}, where it was built from "
              f"{old}. The tarball's signature was checked against FFmpeg's release key. Not tried on the device yet.",
              stamp)
    still = leftovers(app.parents[1], old, build)
    if still:
        print(f"  Still naming {old}, to look at by hand:")
        for line in still:
            print(f"    {line}")
    return True


def main(argv: list[str] | None = None) -> int:
    argv = list(argv or [])
    dry_run = "--dry-run" in argv
    names = [a for a in argv if a != "--dry-run"]
    unknown = [n for n in names if n not in NAMES and n != "ffmpeg"]
    if not names or unknown:
        print(f"Name the pins to move ({', '.join([*NAMES, 'ffmpeg'])}), with --dry-run to only look."
              + (f" Unknown: {', '.join(unknown)}." if unknown else ""), file=sys.stderr)
        return 2
    code = 0
    for name in names:
        try:
            if name == "ffmpeg":
                move_ffmpeg(dry_run=dry_run)
            else:
                move(name, dry_run=dry_run)
        except (CheckError, KeyError, ValueError) as error:
            print(f"{NAMES.get(name, 'FFmpeg')} could not be moved: {error}", file=sys.stderr)
            code = 2
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
