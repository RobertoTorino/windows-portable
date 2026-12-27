# SPDX-License-Identifier: GPL-3.0-or-later
"""The emulators and the other pins on a fake GitHub, no network: what is in step, newer, broken or could not be asked,
the buttons that go with it, and the hourly check that says each news once."""

from __future__ import annotations

import email.message
import hashlib
import io
import json
import urllib.error
from dataclasses import replace

import pytest

from nexus_deps import CHECKOUT, pins, upstreams
from nexus_deps.system import Source, Update
from nexus_deps.tools import tool

PIN = tool("check_upstream").Pin("ppsspp", "PPSSPP", "Game Loader", "hrydgard/ppsspp", "1.20.4", "v1.20.4", "p.zip",
                                 "ab" * 32, "VERSION in ppsspp_install.py")


def github(latest: str = "v1.20.4", digest: str = "ab" * 32, asset: str = "p.zip"):
    def ask(url: str) -> bytes:
        if url.endswith("/releases/latest"):
            return json.dumps({"tag_name": latest}).encode()
        return json.dumps({"assets": [{"name": asset, "digest": f"sha256:{digest}"}]}).encode()
    return ask


def test_an_emulator_in_step():
    card = upstreams.check(PIN, github())
    assert (card.updates, card.problem, card.error, card.move, card.detail) == ((), "", "", None, "1.20.4")


def test_a_newer_build_can_be_moved_to():
    card = upstreams.check(PIN, github("v2.0.2"))
    assert card.updates == (Update("PPSSPP", "1.20.4", "2.0.2"),) and card.problem == "" and card.step is None
    assert card.move.kind == "pin" and card.move.command[1:] == (str(CHECKOUT / "tools" / "move_pin.py"), "ppsspp")


def test_a_replaced_or_missing_file_is_a_problem():
    assert "was replaced" in upstreams.check(PIN, github(digest="cd" * 32)).problem
    assert "is gone" in upstreams.check(PIN, github(asset="other.zip")).problem


def test_what_could_not_be_asked_says_why():
    def offline(_url: str) -> bytes:
        raise OSError("no connection")
    card = upstreams.check(PIN, offline)
    assert card.error == "no connection" and card.move is None


def test_every_emulator_of_game_loader_has_a_card():
    def offline(_url: str) -> bytes:
        raise OSError("offline")
    assert [card.name for card in upstreams.read(offline)] == ["PCSX2", "PPSSPP", "RPCS3", "shadPS4", "Vita3K", "Xenia"]


def _refused(code: int, **headers: str) -> urllib.error.HTTPError:
    message = email.message.Message()
    for name, value in headers.items():
        message[name.replace("_", "-")] = value
    return urllib.error.HTTPError("https://api.github.com/x", code, "no", message, io.BytesIO())


def test_a_refused_token_is_asked_again_without_it(monkeypatch):
    monkeypatch.setattr(upstreams, "github_token", lambda: "old")
    asked = []

    def opener(request, timeout):
        asked.append(request.get_header("Authorization"))
        if asked[-1]:
            raise _refused(401)
        return io.BytesIO(b"{}")
    assert upstreams.get("https://api.github.com/x", opener) == b"{}" and asked == ["Bearer old", None]
    asked.clear()
    assert upstreams.get("https://raw.githubusercontent.com/x", opener) == b"{}" and asked == [None]   # only the API


def test_the_hourly_limit_says_how_to_get_more():
    def opener(request, timeout):
        raise _refused(403, x_ratelimit_remaining="0", x_ratelimit_reset="1796161123")
    with pytest.raises(OSError, match="limit is used up until .*gh auth login"):
        upstreams.get("https://api.github.com/x", opener)


# --- The other pins -----------------------------------------------------------------------------------------------

def _raw(monkeypatch, head: bytes | None, commit: bytes | None = b"firmware"):
    pinned = pins.constants(CHECKOUT / pins.FIRMWARE)["PINNED"] | {"sha256": hashlib.sha256(b"firmware").hexdigest()}
    monkeypatch.setattr(pins, "constants", lambda _path: {"PINNED": pinned})

    def ask(url: str) -> bytes:
        body = head if "/HEAD/" in url else commit
        if body is None:
            raise _refused(404)
        return body
    return pins.firmware(CHECKOUT, ask)


def test_the_cameras_firmware(monkeypatch):
    with monkeypatch.context() as patch:
        card = _raw(patch, b"firmware")
        assert card.updates == () and card.problem == ""
    with monkeypatch.context() as patch:
        assert _raw(patch, b"newer").updates[0].latest == "changed"
    with monkeypatch.context() as patch:
        assert _raw(patch, None).updates[0].latest == "gone"
    with monkeypatch.context() as patch:
        assert "gone" in _raw(patch, b"firmware", None).problem


def test_helixsr_within_the_versions_the_app_sets_up():
    known = str(pins.constants(CHECKOUT / pins.HELIXSR)["KNOWN_VERSION"])

    def ask(_url: str) -> bytes:
        return json.dumps([{"tag_name": "v99.0"}, {"tag_name": "v2.99.1"}, {"tag_name": "v2.99.2", "prerelease": True},
                           {"tag_name": f"v{known}"}]).encode()
    card = pins.helixsr(CHECKOUT, ask)
    assert card.updates == (Update("HelixSR", known, "2.99.1"),) and card.move is None
    assert "2.x is the last version the app sets up. HelixSR 99.0 is out too." in card.about
    assert pins.helixsr(CHECKOUT, lambda _url: json.dumps([{"tag_name": f"v{known}"}]).encode()).updates == ()


def test_ffmpeg_stays_on_its_branch():
    pinned = tool("move_pin").shell_constants((CHECKOUT / pins.FFMPEG).read_text(encoding="utf-8"))["FFMPEG_VERSION"]
    newer = ".".join(pinned.split(".")[:2] + ["99"])
    tags = json.dumps([{"ref": f"refs/tags/n{v}"} for v in (pinned, newer, "99.0")]).encode()
    card = pins.ffmpeg(CHECKOUT, lambda _url: tags)
    assert card.updates == (Update("FFmpeg", pinned, newer),) and card.move.command[-1] == "ffmpeg"


def test_a_pin_that_cannot_be_asked_or_whose_app_is_not_here(tmp_path):
    def offline(_url: str) -> bytes:
        raise OSError("offline")
    assert [(card.name, card.error) for card in pins.read(offline)] == [
        ("HD Camera firmware", "offline"), ("HelixSR", "offline"), ("FFmpeg", "offline")]
    assert pins.read(offline, tmp_path) == ()


def test_the_hourly_check_says_each_news_once(tmp_path):
    path = tmp_path / "named.json"
    card = Source("upstream-x", "X", (Update("X", "1", "2"),), problem="gone", group="emulators")
    assert upstreams.named_once((card,), path) == (card,)
    assert upstreams.named_once((card,), path) == (replace(card, updates=(), problem=""),)
    newer = replace(card, updates=(Update("X", "1", "3"),))
    assert upstreams.named_once((newer,), path)[0].updates == newer.updates
    path.write_text("not json", encoding="utf-8")
    assert upstreams.named_once((card,), path) == (card,)
