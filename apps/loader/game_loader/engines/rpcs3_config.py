# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app sets in RPCS3's settings before a game starts. Every other setting is RPCS3's own choice, and what the user
set in RPCS3 Manager stays.

* GuiConfigs\\CurrentSettings.ini (a Qt INI): no welcome window, no updates of its own, no question before a game closes
  (View, LB and RB close it), and nothing to Discord.
* config\\input_configs\\global\\Default.yml: the first controller is player 1, through RPCS3's XInput handler with its own
  button layout. Without this file RPCS3 plays with the keyboard. A file that is there already stays.

The resolution stays the PS3's own, 720p: a PS3 game asks a lot of a handheld, and a higher one breaks some games."""

from __future__ import annotations

import os
from pathlib import Path

GUI = Path("GuiConfigs") / "CurrentSettings.ini"
OWN = (("main_window", "infoBoxEnabledWelcome", "false", "its welcome window off"),
       ("main_window", "confirmationBoxExitGame", "false", "no question before a game closes"),
       ("Meta", "checkUpdateStart", "false", "its own updates off"),
       ("Meta", "useRichPresence", "false", "no message to Discord about the game you play"))
PADS = Path("config") / "input_configs" / "global" / "Default.yml"
# RPCS3's own layout for its XInput handler (xinput_pad_handler::init_config). "PS Button": View and Menu together.
LAYOUT = (("Left Stick Left", "LS X-"), ("Left Stick Down", "LS Y-"), ("Left Stick Right", "LS X+"),
          ("Left Stick Up", "LS Y+"), ("Right Stick Left", "RS X-"), ("Right Stick Down", "RS Y-"),
          ("Right Stick Right", "RS X+"), ("Right Stick Up", "RS Y+"), ("Start", "Start"), ("Select", "Back"),
          ("PS Button", '"Guide,Back&Start"'), ("Square", "X"), ("Cross", "A"), ("Circle", "B"), ("Triangle", "Y"),
          ("Left", "Left"), ("Down", "Down"), ("Right", "Right"), ("Up", "Up"), ("R1", "RB"), ("R2", "RT"), ("R3", "RS"),
          ("L1", "LB"), ("L2", "LT"), ("L3", "LS"), ("Left Stick Deadzone", "7849"), ("Right Stick Deadzone", "8689"),
          ("Left Stick Anti-Deadzone", "4259"), ("Right Stick Anti-Deadzone", "4259"), ("Left Trigger Threshold", "30"),
          ("Right Trigger Threshold", "30"))


def prepare(home: Path) -> list[str]:
    """RPCS3's files brought to what the app sets; what changed. Not while RPCS3 runs. OSError is the caller's."""
    return [*_prepare_gui(home / GUI), *_prepare_pads(home / PADS)]


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    work = path.with_name(f".{path.name}.{os.getpid()}")
    work.write_bytes(text.encode("utf-8", "surrogateescape"))
    work.replace(path)


def _prepare_gui(path: Path) -> list[str]:
    raw = path.read_bytes().decode("utf-8", "surrogateescape") if path.is_file() else ""
    end = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.replace("\r\n", "\n").rstrip("\n").split("\n") if raw.strip() else []
    done = [said for section, key, value, said in OWN if _set(lines, section, key, value)]
    if done:
        _write(path, end.join(lines) + end)
    return done


def _set(lines: list[str], section: str, key: str, value: str) -> bool:
    """One key of a Qt INI; whether it changed. Every other line stays."""
    head = f"[{section}]"
    at = next((n for n, line in enumerate(lines) if line.strip() == head), -1)
    if at < 0:
        lines += [*([""] if lines else []), head, f"{key}={value}"]
        return True
    last = at
    for n in range(at + 1, len(lines)):
        line = lines[n].strip()
        if line.startswith("[") and line.endswith("]"):
            break
        if line.split("=", 1)[0].strip() == key and "=" in line:
            if line.split("=", 1)[1].strip() == value:
                return False
            lines[n] = f"{key}={value}"
            return True
        if line:
            last = n
    lines.insert(last + 1, f"{key}={value}")
    return True


def _prepare_pads(path: Path) -> list[str]:
    try:
        if path.read_bytes().strip():
            return []
    except OSError:
        pass
    _write(path, "\n".join(["# Player 1 on the first controller. RPCS3's own Pads settings replace this file.",
                            "Player 1 Input:", "  Handler: XInput", '  Device: "XInput Pad #1"', "  Config:",
                            *(f"    {key}: {value}" for key, value in LAYOUT), '  Buddy Device: ""']) + "\n")
    return ["the first controller as player 1"]
