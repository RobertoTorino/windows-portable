# SPDX-License-Identifier: GPL-3.0-or-later
"""What the handheld runs with, read before every run: a run counts only on the handheld the series started on. The mode and
the power decide the frame rate more than anything else, so they are what two series are compared by. All of it comes from the
registry and Windows' own functions, takes a few milliseconds and needs no administrator."""

from __future__ import annotations

import ctypes
import sys
import uuid

from bc250_core import power

NONE = "—"
MODE, POWER, SCREEN, UPDATE = "Mode", "Power", "Screen", "Update waiting"
VERSION = "Version"                     # of the program that gives a score
CHARGER, BATTERY = "Charger", "Battery"
SIZE = "1920 x 1080"
UNCHANGING = (SCREEN, UPDATE)           # a game can set the screen, and an update changes nothing until a restart
START_AT, STOP_AT = 40, 20              # % of the battery a series needs to start, and a run
BIOS = r"HARDWARE\DESCRIPTION\System\BIOS"
WINDOWS = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
DISPLAY = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
RESTART = r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired"
CAPTURE = r"SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR"
# Armoury Crate's power plans on the ROG XBOX Ally X, as the portal's operating_mode.py has them
PLANS = {"64a64f24-65b9-4b56-befd-5ec1eaced9b3": "Silent", "27fa6203-3987-4dcc-918d-748559d549ec": "Performance",
         "6fecc5ae-f350-48a5-b669-b472cb895ccf": "Turbo"}
# Windows' own power mode, for every other plan and handheld
MODES = {"961cc777-2547-4f9d-8174-7d86181b8a7a": "Best power efficiency", "00000000-0000-0000-0000-000000000000": "Balanced",
         "ded574b5-45a0-4f42-8737-46345c09c238": "Best performance"}


def value(root: str, key: str, name: str) -> object | None:
    """A value of the registry; *root* is HKLM or HKCU."""
    if sys.platform != "win32":
        return None
    import winreg
    try:
        with winreg.OpenKey({"HKLM": winreg.HKEY_LOCAL_MACHINE, "HKCU": winreg.HKEY_CURRENT_USER}[root], key) as opened:
            return winreg.QueryValueEx(opened, name)[0]
    except OSError:
        return None


def there(key: str) -> bool:
    if sys.platform != "win32":
        return False
    import winreg
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key))
        return True
    except OSError:
        return False


class _Guid(ctypes.Structure):
    _fields_ = [("bytes", ctypes.c_ubyte * 16)]

    def text(self) -> str:
        return str(uuid.UUID(bytes_le=bytes(self.bytes)))


def plan_and_mode() -> tuple[str, str]:
    """The GUIDs of the active power plan and of Windows' power mode."""
    if sys.platform != "win32":
        return "", ""
    api, active, overlay = ctypes.WinDLL("powrprof"), ctypes.POINTER(_Guid)(), _Guid()
    plan = ""
    if not api.PowerGetActiveScheme(None, ctypes.byref(active)):
        plan = active.contents.text()
        ctypes.windll.kernel32.LocalFree(active)
    return plan, "" if api.PowerGetEffectiveOverlayScheme(ctypes.byref(overlay)) else overlay.text()


def mode(plan: str, overlay: str) -> str:
    return PLANS.get(plan.lower()) or MODES.get(overlay.lower(), NONE)


class _Mode(ctypes.Structure):          # DEVMODEW, up to what is read
    _fields_ = [("device", ctypes.c_wchar * 32), ("versions", ctypes.c_uint16 * 2), ("size", ctypes.c_uint16),
                ("extra", ctypes.c_uint16), ("fields", ctypes.c_uint32), ("place", ctypes.c_byte * 16),
                ("shorts", ctypes.c_int16 * 5), ("form", ctypes.c_wchar * 32), ("pixels", ctypes.c_uint16),
                ("bits", ctypes.c_uint32), ("wide", ctypes.c_uint32), ("high", ctypes.c_uint32), ("flags", ctypes.c_uint32),
                ("hertz", ctypes.c_uint32), ("rest", ctypes.c_uint32 * 8)]


def screen() -> str:
    """The main screen's size and refresh rate."""
    if sys.platform != "win32":
        return NONE
    found = _Mode()
    found.size = ctypes.sizeof(found)
    if not ctypes.WinDLL("user32").EnumDisplaySettingsW(None, -1, ctypes.byref(found)):
        return NONE
    return f"{found.wide} x {found.high}, {found.hertz} Hz"


def _graphics() -> tuple[str, str]:
    """The GPU driver's version and the memory set aside for the GPU, of the first display adapter with both."""
    for number in range(8):
        key = rf"{DISPLAY}\{number:04d}"
        size = value("HKLM", key, "HardwareInformation.qwMemorySize")
        if size and (version := value("HKLM", key, "DriverVersion")):
            return str(version), f"{int(size) / 2**30:g} GB"
    return NONE, NONE


def read() -> dict[str, str]:
    """The handheld's values, by their names in the window."""
    driver, memory = _graphics()
    state = power.battery()
    build = value("HKLM", WINDOWS, "CurrentBuild")
    return {
        MODE: mode(*plan_and_mode()),
        POWER: BATTERY if state and not state[1] else CHARGER,
        "GPU driver": driver,
        "GPU memory": memory,
        "Windows": f"{value('HKLM', WINDOWS, 'DisplayVersion')} build {build}.{value('HKLM', WINDOWS, 'UBR')}" if build else NONE,
        "BIOS": str(value("HKLM", BIOS, "BIOSVersion") or NONE),
        "Handheld": str(value("HKLM", BIOS, "SystemProductName") or NONE),
        SCREEN: screen(),
        UPDATE: "Yes" if there(RESTART) else "No",
    }


def changed(start: dict[str, str], now: dict[str, str]) -> list[str]:
    return [name for name, was in start.items() if name not in UNCHANGING and now.get(name) != was]


def saver() -> bool:
    """Whether Windows' battery saver is on, which lowers the clocks (GetSystemPowerStatus)."""
    if sys.platform != "win32":
        return False
    state = (ctypes.c_ubyte * 12)()
    return bool(ctypes.windll.kernel32.GetSystemPowerStatus(state)) and state[3] == 1


def advice(found: dict[str, str], battery: tuple[int, bool] | None, saves: bool, records: bool) -> list[str]:
    """What is not right for a fair series, a line each. The series can start all the same."""
    wrong = []
    if found[SCREEN] != NONE and not found[SCREEN].startswith(SIZE + ","):
        wrong.append(f"The screen is {found[SCREEN].split(',')[0]}. The benchmark runs at {SIZE}. Set that in Windows' settings.")
    if battery and not battery[1] and battery[0] < START_AT:
        wrong.append(f"The battery is at {battery[0]} %. A series needs {START_AT} % or the charger.")
    if saves:
        wrong.append("Windows' battery saver is on. It makes the handheld slower.")
    if records:
        wrong.append("Game Bar records in the background. Turn that off in Windows' settings, under Gaming, Captures.")
    return wrong


def check(sized: bool = True) -> list[str]:
    """*sized*: it draws in the size of the screen."""
    found = read()
    return advice(found if sized else {**found, SCREEN: NONE}, power.battery(), saver(), value("HKCU", CAPTURE, "HistoricalCaptureEnabled") == 1)
