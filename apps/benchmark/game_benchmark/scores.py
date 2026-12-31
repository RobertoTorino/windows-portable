# SPDX-License-Identifier: GPL-3.0-or-later
"""The tests that give a score and no frame rate: 3DMark Steel Nomad and Geekbench 7. They are series as a game's are, with one
warm-up and five runs that count. The app starts them as you would, since their free versions have no other way:

- 3DMark is started, and its button is found by reading the screen with Windows' own text recognition. The score is in the
  name of the file that 3DMark saves. The file itself is never opened: it holds an upgrade key. When the button is not
  found, the series waits for your hand. 3DMark can show Steel Nomad Light first on a handheld, which is another test.
- Geekbench has a command, and prints its score. It also prints the key of the result's page, so what it prints is never
  logged or kept.

After well_known.py of the BC250 Windows Suite's Game Benchmark, which measured both programs on 29-12-2026."""

from __future__ import annotations

import ctypes
import math
import os
import re
import subprocess
import tempfile
import threading
from collections.abc import Callable
from ctypes import wintypes
from dataclasses import dataclass
from pathlib import Path

from bc250_core.platform import NO_WINDOW, open_path, outside_bundle, powershell_argv

from . import games, hand, handheld, keys, measures, processes, runner, screen
from .history import COUNTED, DONE, GEEKBENCH, REFUSED, RUNNING, STEEL, WAITING
from .runner import POLL, RUN_WAIT, STALL, WARMING, Stopped

STEAM_IDS = (223850, 231350)            # 3DMark, and its demo
OPENS, SHOWS = 180, 90                  # s for 3DMark to open, and to show its button
LOOK_EVERY = 1.5                        # s between two readings of the screen
BEGINS, TRIES = 40, 4                   # s from the button to the test itself, and how often to press it
SAVES = 60                              # s from the end of the test to its file
CLOSES = 30                             # s for 3DMark to close
WORKER = "3DMarkSteelNomad.exe"         # the test itself, which 3DMark starts
SAVED = "3DMark-SteelNomad*.3dmark-result"
SCORE = re.compile(r"3DMark-SteelNomad-(\d+)-")
LIGHT = "3DMark-SteelNomadLight"
GPU_SCORE = re.compile(r"GPU Score\s+(\d+)")
REASON = re.compile(r"Message: ([^\r\n]+)")
LOG_END = 64 << 10                      # bytes of 3DMark's log to look for the reason in

# Windows' own text recognition, on the picture BENCHMARK_PICTURE: a line per word
_READ = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$task = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and
    $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -like 'IAsyncOperation?1' } | Select-Object -First 1
function Wait-For($asked, $type) { $one = $task.MakeGenericMethod($type).Invoke($null, @($asked)); $one.Wait(); $one.Result }
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$file = Wait-For ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:BENCHMARK_PICTURE)) ([Windows.Storage.StorageFile])
$stream = Wait-For ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$decoder = Wait-For ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Wait-For ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$found = Wait-For ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
foreach ($line in $found.Lines) { foreach ($word in $line.Words) { $box = $word.BoundingRect
    '{0}|{1}|{2}|{3}|{4}' -f [int]$box.X, [int]$box.Y, [int]$box.Width, [int]$box.Height, $word.Text } }
$stream.Dispose()
"""


@dataclass(frozen=True)
class Scored:
    """A test with a score. It has the names of a game's Profile that a series uses."""
    title: str
    program: str
    window: str                         # the title of its window; a pattern
    store: str
    how: str                            # what to know before the start
    by_hand: tuple[str, ...] = ()
    by_hand_again: tuple[str, ...] = ()


SCORED = (
    Scored(STEEL, "3DMark.exe", r"^3DMark$", "Steam or benchmarks.ul.com",
           "3DMark opens, and Benchmark presses its button. Do not touch the handheld until this window is back, after 10 to 20 "
           "minutes. Choose the mode first.",
           ("Close a message of 3DMark, if there is one.", "Choose Benchmarks, and then Steel Nomad, not Steel Nomad Light.",
            "Press Run."),
           ("Press Run again, under the result of Steel Nomad.",)),
    Scored(GEEKBENCH, "geekbench7.exe", r"^Geekbench 7", "geekbench.com",
           "It needs the internet. The free version puts every score on geekbench.com, with the model of your handheld. Everyone "
           "can see it there. Do not touch the handheld until the series is over, after 10 to 20 minutes. Choose the mode first."))


def for_title(title: str) -> Scored | None:
    return next((test for test in SCORED if test.title == title), None)


# --- Where they are ---------------------------------------------------------------------------------------------


def _folders() -> list[Path]:
    return [Path(found) for name in ("ProgramFiles", "ProgramFiles(x86)") if (found := os.environ.get(name))]


def _steam_id() -> int:
    """The number of the 3DMark that Steam installed; 0 without one."""
    libraries = games.libraries()
    return next((number for number in STEAM_IDS for apps in libraries if (apps / f"appmanifest_{number}.acf").is_file()), 0)


def program(test: Scored) -> Path | None:
    """The program, when it was not installed by Steam."""
    inside = Path("UL", "3DMark", "3DMark.exe") if test.title == STEEL else Path("Geekbench 7", "geekbench7.exe")
    return next((folder / inside for folder in _folders() if (folder / inside).is_file()), None)


def source(test: Scored) -> str:
    """Where it comes from, as the Games card shows it."""
    if program(test):
        return "UL" if test.title == STEEL else "Primate Labs"
    return "Steam" if test.title == STEEL and _steam_id() else games.NOT_INSTALLED


def _steam_program() -> Path | None:
    for apps in games.libraries():
        for name in ("3DMark", "3DMark Demo"):
            if (path := apps / "common" / name / "bin" / "x64" / "3DMark.exe").is_file():
                return path
    return None


class _Fixed(ctypes.Structure):         # VS_FIXEDFILEINFO, up to the file's version
    _fields_ = [("signature", wintypes.DWORD), ("structure", wintypes.DWORD), ("high", wintypes.DWORD), ("low", wintypes.DWORD)]


def file_version(path: Path) -> str:
    """The version in a program's file, such as 7.1.0; "—" without one."""
    api = ctypes.WinDLL("version")  # type: ignore[attr-defined]  # Windows only
    size = api.GetFileVersionInfoSizeW(str(path), None)
    data, found, length = ctypes.create_string_buffer(size or 1), ctypes.POINTER(_Fixed)(), wintypes.UINT()
    if not size or not api.GetFileVersionInfoW(str(path), 0, size, data) or not api.VerQueryValueW(
            data, "\\", ctypes.byref(found), ctypes.byref(length)) or not length.value:
        return handheld.NONE
    high, low = found.contents.high, found.contents.low
    return f"{high >> 16}.{high & 0xffff}.{low >> 16}"


# --- What is on the screen --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Word:
    x: int
    y: int
    w: int
    h: int
    text: str

    @property
    def middle(self) -> tuple[int, int]:
        return self.x + self.w // 2, self.y + self.h // 2


def words(said: str) -> list[Word]:
    """What the text recognition printed: x|y|width|height|word."""
    found = []
    for line in said.splitlines():
        cells = line.split("|", 4)
        if len(cells) == 5 and all(cell.lstrip("-").isdigit() for cell in cells[:4]):
            found.append(Word(*map(int, cells[:4]), cells[4].strip()))
    return found


def _light(name: Word, found: list[Word]) -> bool:
    """Whether *name*, a Nomad, is the one of Steel Nomad Light: Light is beside it or right under it."""
    return any(word.text.lower() == "light" and -name.h <= word.y - name.y <= 2 * name.h
               and abs(word.x - name.x) <= name.w + 4 * name.h for word in found)


def button(found: list[Word], again: bool, wide: int) -> tuple[int, int] | None:
    """Where Steel Nomad starts, on a screen *wide* pixels wide: Run again under its result when *again*, else the Run under
    its name. None when only Steel Nomad Light is there."""
    if again:
        return next((word.middle for word in found if word.text.lower() == "again"), None)
    for name in (word for word in found if word.text.lower() == "nomad" and not _light(word, found)):
        under = [word for word in found if word.text.lower() == "run" and word.y > name.y and abs(word.x - name.x) < wide // 9]
        if under:
            return min(under, key=lambda word: word.y).middle
    return None


def read_picture(path: Path) -> list[Word]:
    try:
        done = subprocess.run(powershell_argv(_READ), capture_output=True, encoding="utf-8", errors="replace", timeout=60,
                              creationflags=NO_WINDOW, env={**os.environ, "BENCHMARK_PICTURE": str(path)})
    except (OSError, subprocess.TimeoutExpired):
        return []
    return words(done.stdout)


def why(log: str) -> str:
    """The reason of the last failed test in 3DMark's *log*."""
    found = REASON.findall(log)
    if not found:
        return "3DMark gave no reason."
    if "full screen" in found[-1].lower():
        return "3DMark could not switch to full screen: another window came in front of it."
    return f"3DMark says: {found[-1].strip().rstrip('.')}."


# --- The handheld -----------------------------------------------------------------------------------------------


class Asked:
    """A command that runs without a window. What it prints is only here."""

    def __init__(self, command: list[str]) -> None:
        self.said: str | None = None            # None while it runs
        with outside_bundle():
            self.process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                            creationflags=NO_WINDOW)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        self.said = self.process.communicate()[0].decode("utf-8", "replace")


class Machine(runner.Machine):
    """What a series does on the handheld, the tests with a score included."""

    def installed(self, profile) -> bool:
        return source(profile) != games.NOT_INSTALLED if isinstance(profile, Scored) else super().installed(profile)

    def launch(self, profile) -> str:
        if not isinstance(profile, Scored):
            return super().launch(profile)
        path = program(profile)
        if path is None:
            return "" if open_path(f"steam://rungameid/{_steam_id()}") else "Steam did not open 3DMark. Start Steam first."
        ctypes.windll.user32.AllowSetForegroundWindow(-1)  # type: ignore[attr-defined]  # its window may come to the front
        try:
            with outside_bundle():
                subprocess.Popen([str(path)], cwd=path.parent, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
        except OSError as error:
            return f"3DMark did not start: {error.strerror}."
        return ""

    def kill(self, profile) -> None:
        """A test runs in programs that its own one started, so those end too."""
        if isinstance(profile, Scored):
            processes.end(processes.family(processes.find(profile.program)))
        else:
            super().kill(profile)

    def version(self, test: Scored) -> str:
        path = program(test) or (_steam_program() if test.title == STEEL else None)
        return file_version(path) if path else handheld.NONE

    def saved(self) -> set[str]:
        """The names of Steel Nomad's results. The files are not opened."""
        return {path.name for path in (games.documents_folder(self.home) / "3DMark").glob(SAVED)}

    def reason(self) -> str:
        """Why 3DMark's last test failed. 3DMark says it only in its log."""
        try:
            with (games.documents_folder(self.home) / "3DMark" / "3DMark.log").open("rb") as file:
                file.seek(max(0, file.seek(0, os.SEEK_END) - LOG_END))
                return why(file.read().decode("utf-8", "replace"))
        except OSError:
            return why("")

    def button(self, again: bool) -> tuple[float, float] | None:
        """Where the button of Steel Nomad is, as parts of the screen. The picture is gone right after: anything can be on a
        screen."""
        image = screen.grab()
        if image is None:
            return None
        handle, name = tempfile.mkstemp(suffix=".png", prefix="benchmark-")
        os.close(handle)
        try:
            image.save(name)
            found = button(read_picture(Path(name)), again, image.width())
        finally:
            Path(name).unlink(missing_ok=True)
        return (found[0] / image.width(), found[1] / image.height()) if found else None

    def click_at(self, x: float, y: float) -> bool:
        """A click at a part of the screen, from 0 to 1."""
        return self.keys.click(round(x * 10_000), round(y * 10_000), (10_000, 10_000))

    def front(self, title: str) -> bool:
        return keys.front(title)

    def close_window(self, title: str) -> None:
        keys.close(title)

    def ask(self, test: Scored) -> Asked | None:
        path = program(test)
        try:
            return Asked([str(path), "--gpu", "Vulkan"]) if path else None
        except OSError:
            return None


# --- The series -------------------------------------------------------------------------------------------------


class Series(runner.Series):
    """A series of one of the tests. What differs from a game's is how a run starts, how it ends and what it gives."""

    def _store(self) -> str:
        return self.profile.store

    def _handheld(self) -> dict[str, str]:
        """Two versions of a test do not always give the same score, so its version has to stay too."""
        return {**self.machine.handheld(), handheld.VERSION: self.machine.version(self.profile)}

    def _series(self) -> int:
        self._prepare()
        if self.profile.title == GEEKBENCH:
            return self._rounds(self._geekbench)
        self._open()
        counted = self._rounds(self._steel)
        self._leave()
        return counted

    def _begin(self, run: int, counts: bool) -> tuple[str, str]:
        warm = "" if counts else "Warm-up, does not count"
        self._record(run, RUNNING, warm, warm=not counts)
        called = f"{self._called(run)} of {COUNTED}" if counts else WARMING
        self.said.emit(called)
        return warm, called

    def _end_run(self, run: int, warm: str, score: int, samples: list[measures.Sample]) -> bool:
        self._record(run, DONE, warm, counts=not warm, stats={"score": float(score)}, values=measures.means(measures.busy(samples)))
        if not warm:
            self._keep(run, None, samples)
        return not warm

    def _during(self, run: int, ended: Callable[[], bool], still: Callable[[], bool] = lambda: False) -> list[measures.Sample]:
        """Until the run ends; the readings of it. *still*: whether the test stands still."""
        m = self.machine
        ends = m.now() + RUN_WAIT
        m.start_reading()
        samples = [m.reading()]
        while not ended():
            self._check()
            if still():
                self._hung(run, f"the test stood still for {STALL} s")
            if m.now() >= ends:
                self._hung(run, f"it did not end in {RUN_WAIT // 60} minutes")
            m.sleep(POLL)
            samples.append(m.reading())
        m.stop_reading()
        return samples

    def _refuse(self, run: int, note: str, told: str) -> None:
        self._record(run, REFUSED, note)
        raise Stopped(told)

    # --- Geekbench ----------------------------------------------------------------------------------------------

    def _geekbench(self, run: int, _later: bool, counts: bool) -> bool:
        warm, _called = self._begin(run, counts)
        asked = self.machine.ask(self.profile)
        if asked is None:
            self._refuse(run, "It did not start", "Geekbench did not start.")
        self.opened = True
        samples = self._during(run, lambda: asked.said is not None)
        score = GPU_SCORE.search(asked.said)
        if score is None:
            self._refuse(run, "No score", "Geekbench gave no score. The free version needs the internet.")
        return self._end_run(run, warm, int(score[1]), samples)

    # --- Steel Nomad --------------------------------------------------------------------------------------------

    def _open(self) -> None:
        self.said.emit("Starting 3DMark")
        self.starting.emit()
        if problem := self.machine.launch(self.profile):
            raise Stopped(problem)
        self.opened = True
        self._wait(lambda: self.machine.window(self.profile.window) is not None, OPENS, "Waiting for 3DMark", "3DMark did not open.",
                   game=False)

    def _steel(self, run: int, later: bool, counts: bool) -> bool:
        m = self.machine
        before = m.saved()

        def begun() -> bool:
            return m.running(WORKER) or bool(m.saved() - before)
        warm, called = self._begin(run, counts)
        if not self._press_run(later, begun):
            self._record(run, WAITING, "Start the test by hand")
            self.hand.emit(hand.todo(called, self.profile.by_hand_again if later else self.profile.by_hand, "3DMark"))
            self._wait(begun, None, "", "")                 # as long as it takes
            self._record(run, RUNNING, warm)
            self.said.emit(called)
        used, since, gone = m.cpu_time(WORKER), m.now(), None

        def still() -> bool:
            """The test uses no processor time. Once it is over, 3DMark gets a while to save its result."""
            nonlocal used, since, gone
            now, cpu = m.now(), m.cpu_time(WORKER)
            if cpu is None:
                gone = now if gone is None else gone
                if now - gone >= SAVES:
                    self._refuse(run, "No result", f"Steel Nomad gave no result. {m.reason()}")
                self._alive()
                return False
            if cpu != used or gone is not None:
                used, since, gone = cpu, now, None
            return now - since >= STALL
        samples = self._during(run, lambda: bool(m.saved() - before), still)
        name = max(m.saved() - before)
        if name.startswith(LIGHT):
            self._refuse(run, "Another test", "3DMark ran Steel Nomad Light, which is another test. Start again, and choose Steel Nomad.")
        score = SCORE.match(name)
        if score is None:
            self._refuse(run, "No score", f"Steel Nomad failed. {m.reason()}")
        return self._end_run(run, warm, int(score[1]), samples)

    def _press_run(self, again: bool, begun: Callable[[], bool]) -> bool:
        """Presses the button until the test begins: 3DMark shows it before it listens to it. False without a button."""
        m = self.machine
        for _ in range(TRIES):
            place = self._button(again)
            if place is None:
                return False
            self._log(f"Click at {place[0]:.2f}, {place[1]:.2f}: {'sent' if m.click_at(*place) else 'NOT sent'}")
            ends = m.now() + BEGINS
            while m.now() < ends:
                if begun():
                    return True
                self._alive()
                m.sleep(POLL)
        return False

    def _button(self, again: bool) -> tuple[float, float] | None:
        """The button, once it is twice at the same place: the page slides in while 3DMark opens."""
        m, before = self.machine, None
        ends = m.now() + SHOWS
        while m.now() < ends:
            self._alive()
            place = m.button(again) if m.front(self.profile.window) else None
            if place and before and math.dist(place, before) < 0.003:
                return place
            before = place
            m.sleep(LOOK_EVERY)
        self._log(f"Button {'Run again' if again else 'Run'}: NOT seen in {SHOWS} s")
        return None

    def _leave(self) -> None:
        self.said.emit("Closing 3DMark")
        self.machine.close_window(self.profile.window)
        ends = self.machine.now() + CLOSES
        while self.machine.running(self.profile.program) and self.machine.now() < ends:
            self.machine.sleep(POLL)


def series(profile, *args) -> runner.Series:
    """The series of a game, or of a test with a score."""
    return (Series if isinstance(profile, Scored) else runner.Series)(profile, *args)
