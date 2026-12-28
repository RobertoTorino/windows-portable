# SPDX-License-Identifier: GPL-3.0-or-later
"""What went wrong, in a few words: from an event of Windows, a crash report of Windows or a line of one of our own apps.
Only what is known to mean trouble is here: Windows writes many warnings and errors on a handheld that works well."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .records import CRITICAL, ERROR, WARNING

GPU, HANDHELD, DRIVE, UPDATE = "GPU driver", "Windows", "Drive", "Windows Update"
# Windows' own codes: a blue screen, or a report of the kernel that Windows survived
CODES = {0x116: "the GPU did not recover from a timeout", 0x117: "GPU timeout", 0x141: "GPU timeout",
         0x9F: "a driver did not follow Windows into or out of sleep", 0x124: "the hardware reported an error",
         0x1A8: "black screen", 0x1B0: "the GPU driver failed", 0x1B8: "black screen"}
GPU_CODES = {0x116, 0x117, 0x141, 0x1A8, 0x1B0, 0x1B8}
_DLL = re.compile(r"([\w.+-]+\.dll)\b", re.IGNORECASE)
_CODE = re.compile(r"^\s*0x([0-9a-f]+)", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    level: int
    name: str
    text: str


def of_code(code: int, blue: bool) -> Finding:
    """A blue screen, or a report of the kernel, by its code."""
    what = CODES.get(code, "")
    name = GPU if code in GPU_CODES else HANDHELD
    if blue:
        return Finding(CRITICAL, name, f"Blue screen 0x{code:X}" + (f": {what}" if what else ""))
    return Finding(ERROR, name, f"{what[0].upper() + what[1:]}, Windows report 0x{code:X}" if what else
                   f"Windows report 0x{code:X}")


def _number(text: str) -> int:
    try:
        return int(text, 0)
    except ValueError:
        return 0


def of_event(provider: str, number: int, data: dict[str, str]) -> Finding | None:
    """*data*: the event's values by their names, or by "0", "1" and so on for an event without names."""
    values = list(data.values())
    if provider == "Microsoft-Windows-Kernel-Power" and number == 41:
        if _number(data.get("BugcheckCode", "")):
            why = " after a blue screen"
        elif _number(data.get("PowerButtonTimestamp", "")):
            why = ": the power button was held"
        elif _number(data.get("SleepInProgress", "")):
            why = " while it went to sleep or woke"
        else:
            why = ""
        return Finding(CRITICAL, HANDHELD, f"Stopped without a normal shutdown{why}")
    if provider == "Microsoft-Windows-WER-SystemErrorReporting" and number == 1001 and values:
        code = _CODE.match(values[0])
        return of_code(int(code[1], 16), blue=True) if code else Finding(CRITICAL, HANDHELD, "Blue screen")
    if provider == "Application Error" and number == 1000 and values:
        module = data.get("ModuleName", values[3] if len(values) > 3 else "")
        return Finding(ERROR, data.get("AppName", values[0]), f"Crashed in {module}" if module else "Crashed")
    if provider == "Application Hang" and number == 1002 and values:
        return Finding(ERROR, data.get("AppName", values[0]), "Stopped responding and was closed")
    if provider == "Display" and number == 4101:
        return Finding(ERROR, GPU, "GPU timeout, the driver recovered")
    if provider == "Microsoft-Windows-WHEA-Logger" and number in (1, 18, 19, 20, 46, 47):
        return Finding(ERROR, HANDHELD, "The hardware reported an error")
    if provider == "Application Popup" and number == 26:
        caption, text = (values + ["", ""])[:2]
        missing = _DLL.search(text)
        if missing and " - " in caption:
            return Finding(ERROR, caption.split(" - ")[0], f"Missing DLL: {missing[1]}")
    if provider == "SideBySide" and number in (33, 59, 72, 80):
        return Finding(ERROR, re.split(r"[\\/]", values[0])[-1] if values else HANDHELD, "A runtime it needs is missing")
    if provider in ("disk", "stornvme", "storahci") and number in (7, 11, 51, 129, 153):
        return Finding(ERROR, DRIVE, "The drive reported an error")
    if provider in ("Ntfs", "Microsoft-Windows-Ntfs") and number == 55:
        return Finding(ERROR, DRIVE, "The file system is damaged")
    if provider == "Microsoft-Windows-WindowsUpdateClient" and number == 20:
        return Finding(WARNING, UPDATE, "An update was not installed")
    return None


def of_app(level: int, text: str) -> str:
    """The finding of a line of our own apps: its last line names an uncaught error."""
    lines = [line for line in text.splitlines() if line.strip()]
    if level == CRITICAL:
        return "The app stopped by itself"
    if level != ERROR or not lines:
        return ""
    if lines[0].startswith("Uncaught error") and len(lines) > 1:
        return f"Error in the code: {lines[-1].strip()}"[:160]
    return lines[0][:160]
