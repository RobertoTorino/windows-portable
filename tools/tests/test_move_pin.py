# SPDX-License-Identifier: GPL-3.0-or-later
"""tools/move_pin.py on a fake GitHub, no network: what each emulator's newest build gives, a build without a SHA-256
refused, the constants rewritten with their comments in place, and a move on a copy of an engine (the CHANGELOG entry,
the lines that still name the old build, a dry run that writes nothing). FFmpeg the same, with its signature."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import move_pin  # noqa: E402

SHA = "ab" * 32
COMMIT = "60622f44f12250c49d55bb719a1321cb48d8438e"


def engine(key: str) -> Path:
    return move_pin.SUITE / move_pin.ENGINES / f"{key}_install.py"


def github(answers: dict):
    def get(url: str) -> bytes:
        for end, answer in answers.items():
            if url.endswith(end):
                return json.dumps(answer).encode()
        raise move_pin.CheckError(f"{url}: GitHub answered 404")
    return get


def release(tag: str, *names: str, digest: str | None = "sha256:" + SHA) -> dict:
    return {"tag_name": tag, "published_at": "2027-01-02T11:02:15Z",
            "assets": [{"name": name, "size": 4042226, "digest": digest} for name in ("notes.txt", *names)]}


NEWEST = {
    "ppsspp": ({"/releases/latest": release("v3.1", "PPSSPP-v3.1-Windows-x64.zip")}, {"VERSION": "3.1"}, "3.1"),
    "pcsx2": ({"/releases/latest": release("v3.0.1", "pcsx2-v3.0.1-windows-x64-Qt.7z")}, {"VERSION": "3.0.1"}, "3.0.1"),
    "shadps4": ({"/releases/latest": release("v.0.99.0", "shadps4-win64-sdl-0.99.0.zip")},
                {"VERSION": "0.99.0", "ASSET": "shadps4-win64-sdl-0.99.0.zip"}, "0.99.0"),
    "vita3k": ({"/releases/latest": release("9999", "vita3k-9999-60622f44-windows-x86_64.7z")},
               {"VERSION": "9999", "ASSET": "vita3k-9999-60622f44-windows-x86_64.7z"}, "9999"),
    "xenia": ({"/releases/latest": release("60622f4", "xenia_canary_windows.7z")},
              {"VERSION": "60622f4", "PUBLISHED": "2027-01-02T11:02:15Z"}, "60622f4"),
    "rpcs3": ({"rpcs3-binaries-win/releases/latest": release(f"build-{COMMIT}",
                                                             "rpcs3-v0.0.99-20684-60622f44_win64_msvc.7z")},
              {"LANDMARK": "0.0.99", "BUILD": 20684, "COMMIT": COMMIT,
               "ASSET": "rpcs3-v0.0.99-20684-60622f44_win64_msvc.7z"}, "0.0.99-20684"),
}


@pytest.mark.parametrize("key", list(move_pin.NAMES))
def test_the_newest_build_gives_the_engines_constants(key):
    """What GitHub publishes, by the names the engine has: each can be rewritten in the real file, and what it has now
    changes nothing."""
    answers, values, label = NEWEST[key]
    pin = move_pin.constants(engine(key))
    found = move_pin.newest(key, pin, github(answers))
    assert found == values | {"SHA256": SHA, "SIZE": 4042226} and move_pin.label(found) == label
    text = engine(key).read_text(encoding="utf-8")
    assert move_pin.rewrite(text, {name: pin[name] for name in found}) == text
    assert move_pin.rewrite(text, found) != text


@pytest.mark.parametrize("answer, said", [
    (release("v3.1", "PPSSPP-v3.1-Windows-x64.zip", digest=None), "published without a SHA-256"),
    (release("v3.1", "PPSSPP-v3.1-Android.apk"), "has no PPSSPP-v3.1-Windows-x64.zip"), ({}, "no latest release")])
def test_a_build_that_cannot_be_checked_is_refused(answer, said):
    with pytest.raises(move_pin.CheckError, match=said):
        move_pin.newest("ppsspp", move_pin.constants(engine("ppsspp")), github({"/releases/latest": answer}))


def test_a_vita3k_release_with_another_builds_archive_is_refused():
    answer = release("9999", "vita3k-9998-60622f44-windows-x86_64.7z")
    with pytest.raises(move_pin.CheckError, match="has the archive of build 9998"):
        move_pin.newest("vita3k", move_pin.constants(engine("vita3k")), github({"/releases/latest": answer}))


def test_rewrite_keeps_the_comments_in_their_column():
    text = 'BUILD = 4464                # counted\nNAME = str(BUILD)           # follows\nSIZE = 24_871_950\nSHA256 = "aa"\n'
    new = move_pin.rewrite(text, {"BUILD": 4509, "SHA256": "bb", "SIZE": 1234567})
    assert new == text.replace("4464", "4509").replace('"aa"', '"bb"').replace("24_871_950", "1_234_567")
    assert move_pin.rewrite('NAME = "a"  # why\n', {"NAME": "a longer one"}) == 'NAME = "a longer one"  # why\n'
    with pytest.raises(move_pin.CheckError, match="NAME is written 0 times"):
        move_pin.rewrite(text, {"NAME": "1"})


def test_move_writes_the_pin_and_the_changelog_and_names_what_is_left(tmp_path, capsys):
    path = tmp_path / move_pin.ENGINES / "xenia_install.py"
    path.parent.mkdir(parents=True)
    shutil.copy(engine("xenia"), path)
    old = move_pin.label(move_pin.constants(path))
    app = tmp_path / "apps" / "loader"
    (app / "CHANGELOG").write_text("Changelog: 01-12-2026 10:00:00\n\nRelease 0.1.0.\n", encoding="utf-8", newline="\n")
    (app / "tests").mkdir()
    (app / "tests" / "test_x.py").write_text(f'FOLDER = "{old}"\n', encoding="utf-8")
    get = github(NEWEST["xenia"][0])
    before = path.read_bytes()
    assert move_pin.move("xenia", get, dry_run=True, suite=tmp_path) is True
    assert path.read_bytes() == before and "would move to 60622f4" in capsys.readouterr().out

    assert move_pin.move("xenia", get, suite=tmp_path, stamp="02-01-2027 12:00:00") is True
    values = move_pin.constants(path)
    assert (values["VERSION"], values["SHA256"], values["SIZE"]) == ("60622f4", SHA, 4042226)
    assert b"\r\n" not in path.read_bytes()
    assert (app / "CHANGELOG").read_bytes().decode() == (
        f"Changelog: 02-01-2027 12:00:00\n\nAdded. Game Loader installs Xenia 60622f4. It was {old}. Not tried on the "
        "device yet.\n\nChangelog: 01-12-2026 10:00:00\n\nRelease 0.1.0.\n")
    out = capsys.readouterr().out
    assert f"Still naming {old}" in out and "apps/loader/tests/test_x.py:1:" in out

    assert move_pin.move("xenia", get, suite=tmp_path) is False                 # on it now: nothing to do
    assert "the pin is on it" in capsys.readouterr().out


def test_main_needs_known_names(capsys):
    assert move_pin.main([]) == 2 and move_pin.main(["nintendo"]) == 2
    assert "Unknown: nintendo." in capsys.readouterr().err


def test_the_emulators_are_game_loaders():
    assert {path.name.removesuffix("_install.py") for path in (move_pin.SUITE / move_pin.ENGINES).glob("*_install.py")
            if "REPO = " in path.read_text(encoding="utf-8")} == set(move_pin.NAMES)


# --- Remote Play's FFmpeg ------------------------------------------------------------------------------------

FFMPEG_TAGS = [{"ref": f"refs/tags/n{v}"} for v in ("7.1.5", "7.1.6", "7.1.10", "9.1", "8.0.1")] + [
    {"ref": "refs/tags/n7.2-dev"}]
TARBALL = b"ffmpeg 7.1.10 sources"


def ffmpeg_get(url: str) -> bytes:
    if url == move_pin.FFMPEG_TAGS:
        return json.dumps(FFMPEG_TAGS).encode()
    return {move_pin.FFMPEG_TARBALL.format(version="7.1.10"): TARBALL, move_pin.FFMPEG_KEY: b"key",
            move_pin.FFMPEG_TARBALL.format(version="7.1.10") + ".asc": b"signature"}[url]


def ffmpeg_copy(tmp_path: Path) -> tuple[Path, Path]:
    """Remote Play's build.sh and build.rs, copied into a suite of their own, with its CHANGELOG."""
    native = tmp_path / "apps" / "rplay" / "native"
    (native / "ffmpeg").mkdir(parents=True)
    shutil.copy(move_pin.FFMPEG_BUILD, native / "ffmpeg" / "build.sh")
    shutil.copy(move_pin.FFMPEG_RS, native / "build.rs")
    (native.parent / "CHANGELOG").write_text("Changelog: 01-12-2026 10:00:00\n\nRelease 0.1.0.\n", encoding="utf-8")
    return native / "ffmpeg" / "build.sh", native / "build.rs"


def test_ffmpeg_stays_on_its_branch():
    get = lambda url: json.dumps(FFMPEG_TAGS).encode()                          # noqa: E731
    assert move_pin.newest_ffmpeg("7.1.5", get) == "7.1.10"                     # by number, not as text
    assert move_pin.newest_ffmpeg("8.0", get) == "8.0.1"
    with pytest.raises(move_pin.CheckError, match="no release tag on the 6.1 branch"):
        move_pin.newest_ffmpeg("6.1.2", get)


def test_signed_by_reads_the_good_signatures_only():
    status = ("[GNUPG:] NEWSIG\n[GNUPG:] GOODSIG B4322F04D67658D8 FFmpeg release signing key\n"
              f"[GNUPG:] VALIDSIG {'A' * 40} 2026-12-01 1796161123 0 4 0 1 10 00 {move_pin.FFMPEG_FINGERPRINT}\n")
    assert move_pin.signed_by(status) == {"A" * 40, move_pin.FFMPEG_FINGERPRINT}
    assert move_pin.signed_by("[GNUPG:] BADSIG B4322F04D67658D8 FFmpeg release signing key\n") == set()


def test_a_tarball_whose_signature_fails_is_not_pinned(tmp_path):
    build, rs = ffmpeg_copy(tmp_path)
    before = build.read_text(encoding="utf-8"), rs.read_text(encoding="utf-8")

    def refuse(data: bytes, signature: bytes, key: bytes) -> None:
        raise move_pin.CheckError("the tarball has no good signature by FFmpeg's release key")
    with pytest.raises(move_pin.CheckError, match="no good signature"):
        move_pin.move_ffmpeg(ffmpeg_get, build=build, rs=rs, verify=refuse)
    assert (build.read_text(encoding="utf-8"), rs.read_text(encoding="utf-8")) == before
    assert "Release 0.1.0." in (build.parents[2] / "CHANGELOG").read_text(encoding="utf-8").split("\n\n")[1]


def test_move_ffmpeg_writes_both_files_and_the_changelog(tmp_path, capsys):
    build, rs = ffmpeg_copy(tmp_path)
    old = move_pin.shell_constants(build.read_text(encoding="utf-8"))["FFMPEG_VERSION"]
    checked: list[tuple[bytes, bytes, bytes]] = []
    verify = lambda *args: checked.append(args)                                 # noqa: E731
    assert move_pin.move_ffmpeg(ffmpeg_get, dry_run=True, build=build, rs=rs, verify=verify) is True
    assert not checked and old in build.read_text(encoding="utf-8")             # a dry run neither downloads nor writes
    assert "would move to 7.1.10" in capsys.readouterr().out

    assert move_pin.move_ffmpeg(ffmpeg_get, build=build, rs=rs, stamp="13-12-2026 12:00:00", verify=verify) is True
    assert checked == [(TARBALL, b"signature", b"key")]
    text = build.read_text(encoding="utf-8")
    sha = hashlib.sha256(TARBALL).hexdigest()
    assert move_pin.shell_constants(text)["FFMPEG_VERSION"] == "7.1.10"
    line = next(line for line in text.splitlines() if line.startswith("FFMPEG_SHA256="))
    original = next(line for line in move_pin.FFMPEG_BUILD.read_text(encoding="utf-8").splitlines()
                    if line.startswith("FFMPEG_SHA256="))
    assert line == f"FFMPEG_SHA256={sha}     # signature checked 13-12-2026" and line.index("#") == original.index("#")
    assert 'const FFMPEG_VERSION: &str = "7.1.10";' in rs.read_text(encoding="utf-8")
    assert (build.parents[2] / "CHANGELOG").read_text(encoding="utf-8").startswith(
        "Changelog: 13-12-2026 12:00:00\n\nFixed. The video decoder is built from FFmpeg 7.1.10, where it was built "
        f"from {old}. The tarball's signature was checked against FFmpeg's release key. Not tried on the device yet.\n\n")

    assert move_pin.move_ffmpeg(ffmpeg_get, build=build, rs=rs, verify=verify) is False   # on it now
    assert "the pin is on it" in capsys.readouterr().out


def test_gpg_is_found_where_git_for_windows_keeps_it(tmp_path, monkeypatch):
    """gpg is not on Windows' PATH; Git for Windows brings one in its usr\\bin."""
    (tmp_path / "Git" / "cmd").mkdir(parents=True)
    (tmp_path / "Git" / "usr" / "bin").mkdir(parents=True)
    (tmp_path / "Git" / "cmd" / "git.exe").write_bytes(b"")
    (tmp_path / "Git" / "usr" / "bin" / "gpg.exe").write_bytes(b"")
    found = {"git": str(tmp_path / "Git" / "cmd" / "git.exe")}
    monkeypatch.setattr(move_pin.shutil, "which", found.get)
    assert move_pin.git_tool("gpg") == str((tmp_path / "Git" / "usr" / "bin" / "gpg.exe").resolve())
    assert move_pin.git_tool("gpgconf") is None


def test_gpg_starts_no_agent_and_never_waits_forever(monkeypatch):
    """Git for Windows' gpg waits forever for the gpg-agent it starts (27-12-2026)."""
    asked = []

    def run(command, **how):
        asked.append(command)
        if "--verify" in command:
            raise move_pin.subprocess.TimeoutExpired(command, how["timeout"])
        return move_pin.subprocess.CompletedProcess(command, 0, "", "")
    monkeypatch.setattr(move_pin, "git_tool", lambda name: name)
    monkeypatch.setattr(move_pin.subprocess, "run", run)
    with pytest.raises(move_pin.CheckError, match="no answer in 60 seconds"):
        move_pin.verify_signature(b"tarball", b"signature", b"key")
    assert len(asked) == 2 and all("--no-autostart" in command for command in asked)
