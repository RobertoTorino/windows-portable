# SPDX-License-Identifier: GPL-3.0-or-later
"""What the app sets in PCSX2's settings, inis\\PCSX2.ini in PCSX2's folder: what PCSX2 Manager sets by itself. The user has
no page for them (owner, 26-12-2026). Every other key keeps the value it has. Never while PCSX2 runs: it writes the whole
file back when it closes.

* Without a file the app starts from pcsx2_defaults.ini, the file PCSX2 2.8.2 wrote at its first start on the Ally
  (28-10-2026). PCSX2 throws away a file without [UI] SettingsVersion, so an empty one would not do.
* OWN is set every time.
* PCSX2 maps only the keyboard. Player 1 goes on the first controller, by position (Cross is the bottom button), while no
  controller is mapped there.
* Select and Start together end the game. The line is set only when it is missing: an empty one means that the user
  turned it off in PCSX2 Manager.
* The resolution is 3x the PS2's own, about the handheld's 1080p (owner, 26-12-2026). Another value than PCSX2's default
  is one that the user chose in PCSX2 Manager, and stays.
* The BIOS: the first dump, when the file names none that is there."""

from __future__ import annotations

from pathlib import Path

from . import inifile, pcsx2_bios

DEFAULTS = Path(__file__).resolve().parent / "pcsx2_defaults.ini"
# (section, key, value, what it does)
OWN = (("UI", "SetupWizardIncomplete", "false", "its setup wizard skipped"),
       ("AutoUpdater", "CheckAtStartup", "false", "its own updates off"),
       ("UI", "HideMouseCursor", "true", "the mouse pointer hidden in a game"),
       ("UI", "StartBigPictureMode", "false", "its Big Picture mode off"),
       ("UI", "ConfirmShutdown", "false", "no question before a game ends"))
# As PCSX2's Automatic Mapping writes it for the first SDL controller
PAD1 = {
    "Up": "SDL-0/DPadUp", "Right": "SDL-0/DPadRight", "Down": "SDL-0/DPadDown", "Left": "SDL-0/DPadLeft",
    "Triangle": "SDL-0/FaceNorth", "Circle": "SDL-0/FaceEast", "Cross": "SDL-0/FaceSouth",
    "Square": "SDL-0/FaceWest", "Select": "SDL-0/Back", "Start": "SDL-0/Start",
    "L1": "SDL-0/LeftShoulder", "L2": "SDL-0/+LeftTrigger", "R1": "SDL-0/RightShoulder", "R2": "SDL-0/+RightTrigger",
    "L3": "SDL-0/LeftStick", "R3": "SDL-0/RightStick",
    "LUp": "SDL-0/-LeftY", "LRight": "SDL-0/+LeftX", "LDown": "SDL-0/+LeftY", "LLeft": "SDL-0/-LeftX",
    "RUp": "SDL-0/-RightY", "RRight": "SDL-0/+RightX", "RDown": "SDL-0/+RightY", "RLeft": "SDL-0/-RightX",
    "Analog": "SDL-0/Guide", "LargeMotor": "SDL-0/LargeMotor", "SmallMotor": "SDL-0/SmallMotor",
}
QUIT_CHORD = "SDL-0/Back & SDL-0/Start"         # Select (View on the handheld) and Start (Menu)
SCALE = ("EmuCore/GS", "upscale_multiplier")
SCALE_DEFAULT, SCALE_OWN = "1", "3"


def settings_path(home: Path) -> Path:
    return home / "inis" / "PCSX2.ini"


def prepare(home: Path) -> list[str]:
    """Brings PCSX2.ini to what the app sets; what changed, [] when nothing did. OSError is the caller's, who makes sure
    that PCSX2 does not run."""
    path, done = settings_path(home), []
    ini = inifile.read(path)
    if not ini.lines:
        ini = inifile.IniFile(DEFAULTS.read_text(encoding="utf-8").replace("\n", inifile.NEWLINE))
        done.append("made from its own defaults")
    for section, key, value, what in OWN:
        if ini.get(section, key) != value:
            ini.set(section, key, value)
            done.append(what)
    if (ini.get(*SCALE) or SCALE_DEFAULT) == SCALE_DEFAULT:
        ini.set(*SCALE, SCALE_OWN)
        done.append("the resolution at 3x")
    dumps = [dump.name for dump in pcsx2_bios.dumps(pcsx2_bios.folder(home))]
    if dumps and ini.get("Filenames", "BIOS") not in dumps:
        ini.set("Filenames", "BIOS", dumps[0])
        done.append(f"the BIOS {dumps[0]}")
    if not _controller_mapped(ini.keys("Pad1")):
        if not ini.get("Pad1", "Type"):
            ini.set("Pad1", "Type", "DualShock2")
        for key, value in PAD1.items():
            ini.set("Pad1", key, value)
        done.append("player 1 on the first controller")
    if ini.get("Hotkeys", "ShutdownVM") is None:
        ini.set("Hotkeys", "ShutdownVM", QUIT_CHORD)
        done.append("Select and Start end a game")
    if done:
        inifile.write(path, ini)
    return done


def _controller_mapped(pad: dict[str, str]) -> bool:
    """Whether a button of player 1 is on something other than the keyboard."""
    return any(value and not value.startswith("Keyboard/") for key, value in pad.items() if key in PAD1)
