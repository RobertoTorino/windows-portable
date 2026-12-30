# SPDX-License-Identifier: GPL-3.0-or-later
"""What happens to the windows, the screen and the devices, which Windows itself writes in no log: which program comes to the
front or is minimized, a message a program opens, a program that does not answer, one that ended and with which code, and a
screen, a sound output, a controller or a USB device that came or went. After the BC250 Windows Suite's Logwatch.

The recorder runs in the user's session, so it sees this itself. Windows calls it when something changes, which costs nothing
in between. Every few seconds it asks whether the program in front still answers and which programs ended.

A window's title is not recorded: it can be the page you read or a file you opened. Only a message's title and words are,
since those say what went wrong. A device that goes is no finding: on a handheld you unplug things, and its own controller
goes and comes back when you change its mode or let it sleep."""

from __future__ import annotations

import ctypes
import os
import re
import sys
import time as clock
from collections import deque
from ctypes import wintypes as w
from dataclasses import dataclass

from . import APP_ID
from .records import ERROR, INFO, LONGEST, WARNING, Record

MOST, WITHIN = 60, 10.0                 # lines, and in how many seconds: two windows can fight for the front
HANGS = 2                               # looks before a program counts as hanging: loading a level takes a moment too
FOLLOWED = 50                           # programs whose end is waited for
SCREEN_LOOKS = 12                       # looks between two of the screen's scale: a new scale alone comes without a call
SOUND = {1: "on", 2: "turned off", 4: "not there", 8: "unplugged"}
KINDS = ("DISPLAY#", "HID#", "USB#", "BTHENUM#", "BTHLEDEVICE#", "BTHLE#")      # the devices that are told; sound has its own
UNKNOWN = "A program of Windows"
ASKED_TO_STOP = {0xC000013A, 0xC0000142}        # Ctrl+C, and a program that starts while Windows closes
LANGUAGES = {0xE0434352, 0xE06D7363}            # an error that a .NET or a C++ program did not catch


@dataclass(frozen=True)
class Window:
    handle: int
    program: str
    message: str | None = None          # the title and the words of a message of Windows' own kind


def went_wrong(code: int) -> bool:
    """Whether a program's exit code is an error of Windows. Any other number is the program's own business, -1 too."""
    return 0xC0000000 <= code < 0xD0000000 and code not in ASKED_TO_STOP or code in LANGUAGES


class Story:
    """What there is to tell, without Windows. take() gives the lines since the call before."""

    def __init__(self) -> None:
        self.lines: list[Record] = []
        self.now: Window | None = None
        self.looks, self.hangs = 0, 0.0
        self.times: deque[float] = deque()
        self.missed = 0
        self.came: list[str] = []
        self.gone: list[str] = []
        self.screens: list[str] | None = None
        self.sound: dict[str, tuple[str, int]] | None = None

    def take(self, now: float) -> list[Record]:
        self._devices(now)
        if self.missed:
            self.lines.append(Record(now, WARNING, "system", "Windows",
                                     f"{self.missed} changes of windows came too fast and are not here."))
            self.missed = 0
        found, self.lines = self.lines, []
        return found

    def write(self, time: float, level: int, name: str, text: str, finding: str = "") -> None:
        while self.times and time - self.times[0] > WITHIN:
            self.times.popleft()
        if len(self.times) >= MOST and not finding:
            self.missed += 1
            return
        self.times.append(time)
        self.lines.append(Record(time, level, "system", name, text[:LONGEST], finding))

    # --- The windows ----------------------------------------------------------------------------------------------

    def front(self, time: float, window: Window) -> None:
        if self.now is not None and self.now.handle == window.handle:
            return
        self._answers(time)
        self.now = window
        if window.message is None:
            self.write(time, INFO, window.program, f"{window.program} came to the front.")
        else:
            self.write(time, INFO, window.program, f"{window.program} opened a message: {window.message}".rstrip(": "))

    def minimized(self, time: float, window: Window, back: bool) -> None:
        self.write(time, INFO, window.program,
                   f"{window.program} was {'opened again from the taskbar' if back else 'minimized'}.")

    def look(self, time: float, hangs: bool) -> None:
        """Whether the program in front answers Windows."""
        if not hangs:
            self._answers(time)
        elif self.now is not None:
            self.looks += 1
            self.hangs = self.hangs if self.looks > 1 else time
            if self.looks == HANGS:
                self.write(time, WARNING, self.now.program, f"{self.now.program} does not answer.", "Stopped responding")

    def _answers(self, time: float) -> None:
        if self.looks >= HANGS and self.now is not None:
            self.write(time, INFO, self.now.program,
                       f"{self.now.program} did not answer for about {max(1, round(time - self.hangs))} seconds.")
        self.looks = 0

    def ended(self, time: float, program: str, code: int) -> None:
        if self.now is not None and self.now.program == program:
            self.looks = 0
        shown = f"0x{code:X}" if code > 0xFFFF else str(code)
        bad = went_wrong(code)
        self.write(time, ERROR if bad else INFO, program, f"{program} ended with code {shown}.",
                   f"Ended with error {shown}" if bad else "")

    # --- The devices and the screen -------------------------------------------------------------------------------

    def device(self, name: str, there: bool) -> None:
        """One device tells itself several times, and a wake from sleep brings them all: take() makes one line of them."""
        place = self.came if there else self.gone
        if name and name not in place:
            place.append(name)

    def _devices(self, now: float) -> None:
        for names, word in ((self.gone, "Gone"), (self.came, "There")):
            if names:
                self.write(now, INFO, "Devices", f"{word}: {', '.join(names)}")
        self.came, self.gone = [], []

    def show_screens(self, time: float, found: list[str]) -> None:
        shown = " and ".join(found) or "off"
        if self.screens is None:
            self.write(time, INFO, "Screen", f"The screen is {shown}.")
        elif found != self.screens:
            self.write(time, INFO, "Screen", f"The screen changed from {' and '.join(self.screens) or 'off'} to {shown}.")
        self.screens = found

    def show_sound(self, time: float, found: dict[str, tuple[str, int]]) -> None:
        """*found*: each sound output, its name and its state."""
        before, self.sound = self.sound, found
        if before is None:
            return
        for key, (name, state) in found.items():
            old = before.get(key, (name, 4))[1]
            if old != state:
                self.write(time, INFO, "Sound", f"{name} was {SOUND.get(old, old)} and is now {SOUND.get(state, state)}.")
        if any(state == 1 for _name, state in before.values()) and not any(state == 1 for _name, state in found.values()):
            self.write(time, WARNING, "Sound", "There is no sound output left.")


# --- Windows ----------------------------------------------------------------------------------------------------------

FOREGROUND, MINIMIZED, RESTORED = 0x0003, 0x0016, 0x0017
DISPLAYCHANGE, DEVICECHANGE = 0x007E, 0x0219
ARRIVED, REMOVED, INTERFACE = 0x8000, 0x8004, 5
LIMITED, SYNCHRONIZE = 0x1000, 0x100000
RENDER = r"SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\Render"
SOUND_NAME, SOUND_CARD = "{a45c254e-df1c-4efd-8020-67d146a850e0},2", "{b3f8fa53-0004-438e-9003-51a46e139bfc},6"
_INTERFACE = re.compile(r"^\\\\[?.]\\")
_CALL = ctypes.WINFUNCTYPE if sys.platform == "win32" else ctypes.CFUNCTYPE
_HOOK = _CALL(None, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, w.LONG, w.LONG, w.DWORD, w.DWORD)
_PROCEDURE = _CALL(ctypes.c_ssize_t, ctypes.c_void_p, w.UINT, w.WPARAM, w.LPARAM)


class _Class(ctypes.Structure):                         # WNDCLASSW
    _fields_ = [("style", w.UINT), ("call", _PROCEDURE), ("extra", ctypes.c_int), ("more", ctypes.c_int),
                ("instance", ctypes.c_void_p), ("icon", ctypes.c_void_p), ("cursor", ctypes.c_void_p),
                ("back", ctypes.c_void_p), ("menu", w.LPCWSTR), ("name", w.LPCWSTR)]


def _value(key, name: str):
    import winreg
    try:
        return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def device_name(path: str) -> str:
    """What Windows calls the device of an interface: HID#VID_054C&PID_0CE6#7&1&0&0000#{class}. "" for one not told."""
    import winreg
    if not path.upper().startswith(KINDS):
        return ""
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            "SYSTEM\\CurrentControlSet\\Enum\\" + "\\".join(path.split("#")[:3])) as key:
            name = str(_value(key, "FriendlyName") or _value(key, "DeviceDesc") or "").rpartition(";")[2]
    except OSError:
        return ""
    return name[1:-1] if name.startswith("(") and name.endswith(")") else name


def sound_outputs() -> dict[str, tuple[str, int]]:
    import winreg
    found: dict[str, tuple[str, int]] = {}
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, RENDER) as top:
            for place in range(winreg.QueryInfoKey(top)[0]):
                key = winreg.EnumKey(top, place)
                with winreg.OpenKey(top, key) as one, winreg.OpenKey(one, "Properties") as about:
                    names = [str(name) for name in (_value(about, SOUND_NAME), _value(about, SOUND_CARD)) if name]
                    found[key] = (" on ".join(names) or "A sound output", int(_value(one, "DeviceState") or 0) & 0xF)
    except OSError:
        pass
    return found


class Windows:
    """The source. Windows calls it on the recorder's own thread, while that waits (background.Host.wait)."""

    def __init__(self) -> None:
        self.story = Story()
        self.followed: dict[int, tuple[int, str]] = {}  # a program's number: its handle and its name
        self.looks = 0
        self.changed = True                             # the screen: ask at the next look
        self.hooks: list[int] = []
        self._load()
        self._listen()
        self.sound_key, self.sound_changed = self._sound()

    def _load(self) -> None:
        self.user, self.kernel = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
        self.advapi, self.shcore = ctypes.WinDLL("advapi32"), ctypes.WinDLL("shcore")
        user, kernel, pointer = self.user, self.kernel, ctypes.c_void_p
        for call in (user.GetForegroundWindow, user.CreateWindowExW, user.RegisterDeviceNotificationW, user.SetWinEventHook,
                     user.FindWindowExW, user.MonitorFromPoint, kernel.OpenProcess, kernel.CreateEventW, kernel.GetModuleHandleW):
            call.restype = pointer
        user.DefWindowProcW.restype = ctypes.c_ssize_t
        user.DefWindowProcW.argtypes = [pointer, w.UINT, w.WPARAM, w.LPARAM]
        user.CreateWindowExW.argtypes = [w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD, *[ctypes.c_int] * 4, *[pointer] * 4]
        user.RegisterDeviceNotificationW.argtypes = [pointer, pointer, w.DWORD]
        user.SetWinEventHook.argtypes = [w.UINT, w.UINT, pointer, _HOOK, w.DWORD, w.DWORD, w.UINT]
        user.GetWindowThreadProcessId.argtypes = [pointer, pointer]
        user.GetWindowTextW.argtypes = user.GetClassNameW.argtypes = [pointer, w.LPWSTR, ctypes.c_int]
        user.SendMessageTimeoutW.argtypes = [pointer, w.UINT, w.WPARAM, pointer, w.UINT, w.UINT, pointer]
        user.FindWindowExW.argtypes = [pointer, pointer, w.LPCWSTR, w.LPCWSTR]
        user.MonitorFromPoint.argtypes = [w.POINT, w.DWORD]
        user.UnregisterClassW.argtypes = [w.LPCWSTR, pointer]
        for call in (user.IsHungAppWindow, user.DestroyWindow, user.UnhookWinEvent, user.UnregisterDeviceNotification,
                     kernel.CloseHandle):
            call.argtypes = [pointer]
        kernel.GetModuleHandleW.argtypes = [w.LPCWSTR]
        kernel.GetTickCount.restype = w.DWORD
        kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
        kernel.QueryFullProcessImageNameW.argtypes = [pointer, w.DWORD, w.LPWSTR, pointer]
        kernel.GetExitCodeProcess.argtypes = [pointer, pointer]
        kernel.GetProcessTimes.argtypes = [pointer] * 5
        kernel.WaitForSingleObject.argtypes = [pointer, w.DWORD]
        kernel.CreateEventW.argtypes = [pointer, w.BOOL, w.BOOL, w.LPCWSTR]
        self.shcore.GetDpiForMonitor.argtypes = [pointer, ctypes.c_int, pointer, pointer]
        self.advapi.RegNotifyChangeKeyValue.argtypes = [pointer, w.BOOL, w.DWORD, pointer, w.BOOL]

    # --- What Windows tells -----------------------------------------------------------------------------------------

    def _listen(self) -> None:
        self.hook, self.procedure = _HOOK(self._window_changed), _PROCEDURE(self._called)   # kept while Windows has them
        for first, last in ((FOREGROUND, FOREGROUND), (MINIMIZED, RESTORED)):
            if hook := self.user.SetWinEventHook(first, last, None, self.hook, 0, 0, 0x2):  # not for its own windows
                self.hooks.append(hook)
        instance = self.kernel.GetModuleHandleW(None)
        self.made = _Class(call=self.procedure, instance=instance, name=f"{APP_ID}-windows")
        self.user.RegisterClassW(ctypes.byref(self.made))
        # A hidden window of its own: Windows tells only those about the screen
        self.window = self.user.CreateWindowExW(0, self.made.name, None, 0, 0, 0, 0, 0, None, None, instance, None)
        wanted = ctypes.create_string_buffer(32)                        # DEV_BROADCAST_DEVICEINTERFACE_W
        ctypes.c_uint32.from_buffer(wanted, 0).value, ctypes.c_uint32.from_buffer(wanted, 4).value = 32, INTERFACE
        self.devices = self.user.RegisterDeviceNotificationW(self.window, wanted, 0x4) if self.window else None

    def _window_changed(self, _hook, event, handle, thing, _child, _thread, tick) -> None:
        if not handle or thing:                                         # 0: the window itself
            return
        time = clock.time() - ((self.kernel.GetTickCount() - tick) & 0xFFFFFFFF) / 1000
        if event == FOREGROUND:
            self.story.front(time, self._window(handle))
        elif event in (MINIMIZED, RESTORED):
            self.story.minimized(time, self._window(handle), event == RESTORED)

    def _called(self, handle, message, what, about) -> int:
        if message == DISPLAYCHANGE:
            self.changed = True
        elif message == DEVICECHANGE and what in (ARRIVED, REMOVED) and about:
            if ctypes.c_uint32.from_address(about + 4).value == INTERFACE:
                self.story.device(device_name(_INTERFACE.sub("", ctypes.wstring_at(about + 28))), what == ARRIVED)
        return self.user.DefWindowProcW(handle, message, what, about)

    # --- What it asks -----------------------------------------------------------------------------------------------

    def poll(self, now: float) -> list[Record]:
        front = self.user.GetForegroundWindow()
        if front and (self.story.now is None or self.story.now.handle != front):
            self.story.front(now, self._window(front))
        self.story.look(now, bool(front) and bool(self.user.IsHungAppWindow(front)))
        self._ends(now)
        if self.changed or self.looks % SCREEN_LOOKS == 0:
            self.changed = False
            self.story.show_screens(now, self.screens())
        self.looks += 1
        if self.story.sound is None or self.sound_changed and self.kernel.WaitForSingleObject(self.sound_changed, 0) == 0:
            self._ask_sound()
            self.story.show_sound(now, sound_outputs())
        return self.story.take(now)

    def _window(self, handle: int) -> Window:
        number, room = w.DWORD(), ctypes.create_unicode_buffer(512)
        self.user.GetWindowThreadProcessId(handle, ctypes.byref(number))
        program = self._follow(number.value)
        self.user.GetClassNameW(handle, room, 512)
        if room.value != "#32770":                                      # a message of Windows' own kind
            return Window(handle, program)
        self.user.GetWindowTextW(handle, room, 512)     # of another program Windows gives it without asking that program
        words = [" ".join(room.value.split()), *self._words(handle)]
        return Window(handle, program, " | ".join(word for word in words if word)[:1000])

    def _words(self, handle: int) -> list[str]:
        found, child, room, got = [], None, ctypes.create_unicode_buffer(1024), ctypes.c_size_t()
        for _ in range(8):
            child = self.user.FindWindowExW(handle, child, "Static", None)
            if not child:
                break
            # WM_GETTEXT, and no waiting for a program that hangs
            if self.user.SendMessageTimeoutW(child, 0x000D, 1024, room, 0x2, 100, ctypes.byref(got)):
                found.append(" ".join(room.value.split()))
        return found

    def _follow(self, number: int) -> str:
        """The program's name. Its handle stays open, so its end and its exit code are seen."""
        if number in self.followed:
            return self.followed[number][1]
        for rights in (LIMITED | SYNCHRONIZE, LIMITED):         # one with more rights does not let itself be waited for
            if handle := self.kernel.OpenProcess(rights, False, number):
                break
        else:
            return UNKNOWN
        room, size = ctypes.create_unicode_buffer(1024), w.DWORD(1024)
        self.kernel.QueryFullProcessImageNameW(handle, 0, room, ctypes.byref(size))
        name = room.value.rpartition("\\")[2] or UNKNOWN
        if rights & SYNCHRONIZE and number != os.getpid():
            if len(self.followed) >= FOLLOWED:
                self.kernel.CloseHandle(self.followed.pop(next(iter(self.followed)))[0])
            self.followed[number] = (handle, name)
        else:
            self.kernel.CloseHandle(handle)
        return name

    def _ends(self, now: float) -> None:
        for number, (handle, name) in list(self.followed.items()):
            if self.kernel.WaitForSingleObject(handle, 0) != 0:
                continue
            code, times = w.DWORD(), [ctypes.c_uint64() for _ in range(4)]
            self.kernel.GetExitCodeProcess(handle, ctypes.byref(code))
            done = self.kernel.GetProcessTimes(handle, *(ctypes.byref(time) for time in times))
            self.kernel.CloseHandle(handle)
            del self.followed[number]
            ended = times[1].value / 1e7 - 11644473600          # Windows counts from 1601
            self.story.ended(ended if done and 0 <= now - ended < 3600 else now, name, code.value)

    def screens(self) -> list[str]:
        """The resolution, the refresh rate and the scale of each screen in use."""
        found = []
        for number in range(16):
            about = ctypes.create_string_buffer(840)                    # DISPLAY_DEVICEW: its size, name, text and flags
            ctypes.c_uint32.from_buffer(about).value = 840
            if not self.user.EnumDisplayDevicesW(None, number, about, 0):
                break
            name = about.raw[4:68].decode("utf-16-le").partition("\0")[0]
            mode = ctypes.create_string_buffer(220)                     # DEVMODEW
            ctypes.c_uint16.from_buffer(mode, 68).value = 220
            if not int.from_bytes(about.raw[324:328], "little") & 1 or not self.user.EnumDisplaySettingsW(
                    ctypes.c_wchar_p(name), -1, mode):
                continue
            wide, high, hertz = (int.from_bytes(mode.raw[at:at + 4], "little") for at in (172, 176, 184))
            left, top = (int.from_bytes(mode.raw[at:at + 4], "little", signed=True) for at in (76, 80))
            dots, same = w.UINT(), w.UINT()
            screen = self.user.MonitorFromPoint(w.POINT(left, top), 0)
            known = screen and self.shcore.GetDpiForMonitor(screen, 0, ctypes.byref(dots), ctypes.byref(same)) == 0
            found.append(f"{wide}x{high} at {hertz} Hz" + (f", scale {round(dots.value / 0.96)}%" if known else ""))
        return found

    def _sound(self) -> tuple[object, int | None]:
        import winreg
        try:
            return (winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, RENDER, 0, winreg.KEY_READ),
                    self.kernel.CreateEventW(None, False, False, None))
        except OSError:
            return None, None

    def _ask_sound(self) -> None:
        """Windows sets the event at the next change of the sound outputs."""
        if self.sound_key is not None:
            self.advapi.RegNotifyChangeKeyValue(int(self.sound_key), True, 0x1 | 0x4, self.sound_changed, True)

    def close(self) -> None:
        for hook in self.hooks:
            self.user.UnhookWinEvent(hook)
        if self.devices:
            self.user.UnregisterDeviceNotification(self.devices)
        if self.window:
            self.user.DestroyWindow(self.window)
        self.user.UnregisterClassW(self.made.name, self.made.instance)
        for handle, _name in self.followed.values():
            self.kernel.CloseHandle(handle)
        if self.sound_key is not None:
            self.sound_key.Close()
            self.kernel.CloseHandle(self.sound_changed)
        self.hooks, self.followed, self.devices, self.window, self.sound_key = [], {}, None, None, None
