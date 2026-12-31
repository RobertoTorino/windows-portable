# SPDX-License-Identifier: GPL-3.0-or-later
"""A series of runs of a game's own benchmark, with nobody at the buttons. The agreed settings are written first. The handheld is
read before every run and must stay as it was at the start: its mode, its power, its driver. The first run builds the shaders
and warms the handheld, so it does not count: the result is the average of the five after it. The game's results file must show the agreed settings, or the series stops. When
the keys do not reach the benchmark, the series waits for it to be started by hand.

The series watches every run. A run that does not end in time, or whose game stops using the processor, hung: the game is ended
by force. The series is saved after every step (history.py). After a hang, a stop or a restart it goes on with the runs that are
left, after a new warm-up. After the runner of the BC250 Windows Suite's Game Benchmark."""

from __future__ import annotations

import ctypes
import datetime
import logging
import shutil
import subprocess
import threading
import time
from collections.abc import Callable
from ctypes import wintypes
from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal

from bc250_core import applog, power
from bc250_core.platform import NO_WINDOW, open_path, outside_bundle

from . import APP_ID, frames, games, hand, handheld, history, keys, measures, places, processes, restarts, screen
from .history import ALL_DONE, CLOSED, COUNTED, DONE, HUNG, REFUSED, RUNNING, WAITING, WARM_UP, Run, Series as Saved
from .profiles import POINTER, Click, If, Profile, See

WARMING = "The warm-up"
STEPS = "steps.log"                     # in the runs folder: every step of the series, with its time
STEPS_MOST = 2 << 20                    # bytes: the file begins again above it
STALL = 60                              # s without processor time for the game: it hung
POLL = 1.0                              # s between two looks at the game
WINDOW_WAIT = 180                       # s for the launcher
START_AGAIN = 60                        # s without the game before Ubisoft Connect is asked once more
START_WAIT = 30                         # s for a run to start after its keys
RUN_WAIT = 900                          # s for a run to end
RESULTS_WAIT = 30                       # s for its results file
SHOWN_WAIT = 60                         # s for the results screen
SETTLE = 3                              # s after it shows, before a key
RETRY = 15                              # s before the keys of a run that did not start are pressed once more
QUIT_WAIT = 60                          # s for the game to end
AGAIN = 0.5                             # s between two presses of one key that belong together
# A run that ended, in the app's own log: its state and how bad that is
STATES = {DONE: logging.INFO, WAITING: logging.WARNING, REFUSED: logging.ERROR, CLOSED: logging.ERROR, HUNG: logging.ERROR}
SEE_EVERY = 1.2                         # s between two screenshots while a screen is waited for: a menu needs time to move
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
STILL_ACTIVE = 259
AWAKE, AS_BEFORE = 0x80000003, 0x80000000       # SetThreadExecutionState: the handheld and its screen stay on


class Stopped(Exception):
    """Why the series stopped, as the window says it."""


def _text(path: Path) -> str:
    try:
        return path.read_bytes().replace(b"\0", b" ").decode("utf-8", errors="replace")
    except OSError:
        return ""


def _cpu_time(pid: int) -> int | None:
    """The CPU time process *pid* used, in units of 100 ns (GetProcessTimes); None when it ended or cannot be read."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]  # Windows only
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return None
    try:
        code = wintypes.DWORD()
        if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)) or code.value != STILL_ACTIVE:
            return None                             # it ended; its number stays while another program holds it
        times = [wintypes.FILETIME() for _ in range(4)]
        if not kernel32.GetProcessTimes(handle, *(ctypes.byref(time_) for time_ in times)):
            return None
        return sum(time_.dwHighDateTime << 32 | time_.dwLowDateTime for time_ in times[2:])     # kernel and user
    finally:
        kernel32.CloseHandle(handle)


class Machine:
    """What a series does on the handheld. Tests use one of their own."""

    def __init__(self, home: Path) -> None:
        self.home, self.keys = home, keys.Keys()
        self.reader: measures.Reader | None = None
        self.game: tuple[str, list[int]] = "", []   # the program cpu_time() found last, and its processes

    def handheld(self) -> dict[str, str]:
        return handheld.read()

    def battery(self) -> tuple[int, bool] | None:
        return power.battery()

    def check(self, sized: bool = True) -> list[str]:
        return handheld.check(sized)

    def running(self, program: str) -> bool:
        return bool(processes.find(program))

    def installed(self, profile: Profile) -> bool:
        return games.place(profile) is not None

    def documents(self, profile: Profile) -> Path:
        return games.documents(self.home, profile)

    def write_settings(self, profile: Profile) -> None:
        """The agreed settings: into the game's settings file, or into its key in the registry."""
        if profile.settings.endswith(".xml"):
            games.write_attributes(self.documents(profile) / profile.settings, profile)
        elif profile.settings:
            games.write_settings(self.home / profile.settings, profile)
        else:
            games.write_values(profile)

    def launch(self, profile: Profile) -> str:
        """Starts the game: GOG's by itself, Steam's through Steam and Ubisoft's through Ubisoft Connect. Why it cannot
        start, or ""."""
        game = None if profile.ubisoft else games.gog_game(profile)
        if game is None:
            starter = "Ubisoft Connect" if profile.ubisoft else "Steam"
            return "" if open_path(games.launch_address(profile)) else f"{starter} did not open the game. Start {starter} first."
        if game.problem:
            return f"{profile.title} cannot start. {game.problem}."
        ctypes.windll.user32.AllowSetForegroundWindow(-1)  # type: ignore[attr-defined]  # its window may come to the front
        try:
            with outside_bundle():                  # the game does not see what the app set up for itself
                subprocess.Popen(game.command, cwd=game.starts_in, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, creationflags=NO_WINDOW)
        except OSError as error:
            return f"{profile.title} did not start: {error.strerror}."
        return ""

    def window(self, title: str) -> tuple[int, int] | None:
        return keys.window(title)

    def focus(self, title: str) -> str:
        return keys.focus(title)

    def press(self, name: str) -> bool:
        return self.keys.press(name)

    def click(self, x: int, y: int) -> bool:
        return self.keys.click(x, y, (screen.SIZE.width(), screen.SIZE.height()))

    def nudge(self) -> None:
        self.keys.nudge()

    def pointer_away(self) -> None:
        self.keys.pointer_away()

    def look(self, marks: list[screen.Mark]) -> dict[screen.Mark, float]:
        """How much each of the marks is on the screen now."""
        return screen.scores(screen.capture(), marks)

    def cpu_time(self, program: str) -> float | None:
        """The processor time of the game's processes; None when none runs."""
        name, pids = self.game
        used = [_cpu_time(pid) for pid in pids] if name == program else []
        if not used or None in used:                # the list of every process takes longer: only when one of ours is gone
            self.game = program, processes.find(program)
            used = [_cpu_time(pid) for pid in self.game[1]]
        found = [value for value in used if value is not None]
        return sum(found) if found else None

    def kill(self, profile: Profile) -> None:
        """Ends the game by force."""
        processes.end(processes.find(profile.program))

    def restart_events(self, since: float) -> str:
        """What Windows logged about a restart, as JSON (restarts.py)."""
        return restarts.ask(since)

    def boot(self) -> str:
        """When Windows started, to the minute: it differs after a restart."""
        ticks = ctypes.windll.kernel32.GetTickCount64  # type: ignore[attr-defined]
        ticks.restype = ctypes.c_ulonglong
        return str(int((time.time() - ticks() / 1000) // 60))

    def awake(self, on: bool) -> None:
        """The handheld does not go to sleep during a series, and Logwatch sees that one runs."""
        ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint32(AWAKE if on else AS_BEFORE))  # type: ignore[attr-defined]
        try:
            if on:
                places.running().parent.mkdir(parents=True, exist_ok=True)
                places.running().write_text("", encoding="utf-8")
            else:
                places.running().unlink(missing_ok=True)
        except OSError:
            pass

    def start_reading(self) -> None:
        self.stop_reading()
        self.reader = measures.Reader()

    def reading(self) -> measures.Sample:
        return self.reader.read(time.time())

    def stop_reading(self) -> None:
        if self.reader is not None:
            self.reader.close()
            self.reader = None

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def now(self) -> float:
        return time.time()


class Series(QObject):
    """One series; its signals reach the window from the series' own thread."""

    ran = pyqtSignal()                      # a run changed: the saved series has it
    said = pyqtSignal(str)                  # what it does now
    hand = pyqtSignal(str)                  # the series needs your hand: what to do
    starting = pyqtSignal()                 # the game starts: the window steps aside
    done = pyqtSignal(bool, str)            # all runs done, and what to say

    def __init__(self, profile: Profile, machine: Machine, folder: Path, saved: Saved | None = None,
                 wrong: list[str] | None = None) -> None:
        super().__init__()
        self.profile, self.machine, self.folder = profile, machine, folder
        self.saved, self.wrong = saved or history.new(profile.title, machine.now()), wrong or []
        self.goes_on = saved is not None
        self.stopping = False                   # no run after this one
        self.abandoned = False                  # the game is ended now
        self.cancelled = False                  # the window closes: the game is left as it is
        self.opened = False                     # the game was started by this series
        self.seen: tuple[int, int] | None = None

    def start(self, threaded: bool = True) -> None:
        if threaded:
            threading.Thread(target=self.work, daemon=True).start()
        else:
            self.work()

    # --- The series ----------------------------------------------------------------------------------------------

    def _log(self, text: str) -> None:
        """A line in the runs folder's steps.log: what the series does or sees, and when."""
        stamp = datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S.%f")[:-3]
        try:
            with (self.folder / STEPS).open("a", encoding="utf-8") as fh:
                fh.write(f"{stamp}  {text}\n")
        except OSError as error:
            applog.once(f"{STEPS} could not be written: {error.strerror or error}.")

    def _begin_log(self) -> None:
        steps = self.folder / STEPS
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            if steps.is_file() and steps.stat().st_size > STEPS_MOST:
                steps.replace(steps.with_name(f"{STEPS}.1"))
        except OSError:
            pass
        self._log(f"{'Goes on' if self.goes_on else 'Start'}: {self.profile.title}")
        for line in self.wrong:
            self._log(f"Started anyway: {line}")

    def work(self) -> None:
        self._begin_log()
        try:
            self.machine.awake(True)
            counted = self._series()
        except Stopped as error:
            self._stopped(str(error))
        except Exception as error:  # noqa: BLE001  (a run that is lost is told, and the rest goes on)
            applog.logger(APP_ID).exception("The series stopped")
            self._stopped(f"The series stopped: {type(error).__name__}: {error}")
        else:
            finished = not self.saved.left
            self._end(ALL_DONE if finished else "Stopped after a run")
            text = f"{counted} {'run counts' if counted == 1 else 'runs count'}"
            applog.result(f"{self.profile.title}: {text}.")
            self._log(f"Done: {text}")
            self.done.emit(True, f"{text}.")
        finally:
            self.machine.stop_reading()
            self.machine.awake(False)

    def _stopped(self, why: str) -> None:
        """A game this series started ends too: it would stay on its benchmark, and use the battery."""
        self._log(f"Stopped: {why}")
        if self.opened and not self.cancelled and self.machine.running(self.profile.program):
            self.machine.kill(self.profile)
        applog.result(f"{self.profile.title}: {why}", logging.WARNING)
        if self.saved.handheld:                 # a series that began can go on
            self._end(why)
        self.done.emit(False, why)

    def _save(self, busy: bool) -> None:
        self.saved.busy = busy
        history.save(self.folder, self.saved)

    def _end(self, outcome: str) -> None:
        self.saved.ended, self.saved.outcome = self.machine.now(), outcome
        self._save(busy=False)

    def _called(self, row: int) -> str:
        """The run in *row*, as the window and the log name it: The warm-up, or Run 2."""
        place = self.saved.places()[row]
        return f"Run {place}" if place else WARMING

    def _record(self, row: int, state: str, note: str = "", **more) -> None:
        runs = self.saved.runs
        while len(runs) <= row:
            runs.append(Run())
        run = runs[row]
        run.state, run.note = state, note
        for name, value in more.items():
            setattr(run, name, value)
        average = f", {found}" if (found := history.told(run.stats)) else ""
        self._log(f"{self._called(row)}: {state}{average}. {note}".rstrip())
        if state in STATES:
            applog.result(f"{self.profile.title}, {self._called(row).lower()}: {state}{average}" + (f". {note}." if note else "."), STATES[state])
        self._save(busy=True)
        self.ran.emit()

    def _battery(self, least: int) -> None:
        state = self.machine.battery()
        if state and not state[1] and state[0] < least:
            raise Stopped(f"The battery is at {state[0]} %. Charge the handheld first.")

    def _store(self) -> str:
        return games.store(self.profile)

    def _handheld(self) -> dict[str, str]:
        """What has to stay as it is during the series."""
        return self.machine.handheld()

    def _prepare(self) -> None:
        """The handheld is ready, and it is the one the series started on."""
        m, profile, saved = self.machine, self.profile, self.saved
        if not m.installed(profile):
            raise Stopped(f"{profile.title} is not installed. Install it from {self._store()} first.")
        if m.running(profile.program):
            raise Stopped(f"{profile.title} is running. Close it first.")
        now = self._handheld()
        self._log("Handheld: " + ", ".join(f"{name} {value}" for name, value in now.items()))
        if now.get(handheld.UPDATE) == "Yes":
            raise Stopped("A Windows update waits for a restart. Restart the handheld first.")
        self._battery(handheld.STOP_AT)
        if self.goes_on and (changed := handheld.changed(saved.handheld, now)):
            raise Stopped(f"The handheld differs from the start of the series: {_changes(changed, saved.handheld, now)}. "
                          "Change it back, or start a new series.")
        saved.handheld = saved.handheld or now
        saved.boot, saved.ended, saved.outcome = m.boot(), 0.0, ""
        self._save(busy=True)
        self.ran.emit()

    def _rounds(self, one: Callable[[int, bool, bool], bool]) -> int:
        """The warm-up and the runs that are left, each by *one*: its row, whether it is a later one, and whether it counts.
        How many counted."""
        saved = self.saved
        counted, first = 0, len(saved.runs)                     # the rows of the series so far
        plan = [False] * WARM_UP + [True] * saved.left          # every start of the game warms up first
        for step, counts in enumerate(plan):
            if step:
                self._battery(handheld.STOP_AT)
                if changed := handheld.changed(saved.handheld, now := self._handheld()):
                    raise Stopped(f"The handheld changed: {_changes(changed, saved.handheld, now)}.")
            counted += one(first + step, bool(step), counts)
            if self.stopping:
                break
        return counted

    def _series(self) -> int:
        self._prepare()
        m, profile = self.machine, self.profile
        try:
            m.write_settings(profile)
        except games.GameError as error:
            raise Stopped(f"{error}.") from error
        self.said.emit(f"Starting {profile.title}")
        self.starting.emit()
        self._open()
        m.sleep(2)
        self._keys(profile.launcher)
        m.pointer_away()                                        # no pointer over the game
        self.said.emit("Waiting for the main menu")
        self._pause(profile.menu_wait)
        folder = m.documents(profile)
        log = folder / profile.log if profile.log else folder / ".no-log"
        if profile.desktop and profile.desktop not in _text(log):
            raise Stopped(f"The game did not see a screen of {handheld.SIZE}. Set that in Windows' settings.")
        counted = self._rounds(lambda run, later, counts: self._run(run, later, counts, folder, log))
        self._quit()
        return counted

    def _run(self, run: int, later: bool, counts: bool, folder: Path, log: Path) -> bool:
        """One run, from its keys to its numbers. Whether it counts."""
        m, profile = self.machine, self.profile
        began = m.now()
        starts, stops = self._counts(folder, log)
        warm = "" if counts else "Warm-up, does not count"
        m.pointer_away()
        self._record(run, RUNNING, warm, warm=not counts)
        called = f"{self._called(run)} of {COUNTED}" if counts else WARMING
        self.said.emit(called)
        route = profile.again if later else profile.to_benchmark
        if not (self._keys(route) and self._started(folder, log, starts, route)):
            self._record(run, WAITING, "Start the benchmark by hand")
            todo = hand.todo(called, profile.by_hand_again if later else profile.by_hand)
            self.hand.emit(todo)
            self._wait(lambda: self._begun(folder, log, starts), None, "", "")      # as long as it takes
            self._record(run, RUNNING, warm)
        if profile.running:
            m.pointer_away()                    # the game puts it back in the middle while it loads
        self.said.emit(called)
        samples = self._watch(run, lambda: self._counts(folder, log)[1] > stops)
        shown = len(_text(log))
        result = self._result(folder, began)
        self._shown(log, shown)
        times = frames.read(result.frametimes) if result.frametimes else []
        found = frames.stats(times)
        numbers = {"avg": result.average}
        if found:
            numbers |= {"low1": found.low1, "low01": found.low01, "stutter": found.stutter}
        lasted = sum(times) / 1000 if times else float(len(result.seconds))
        written = (result.frametimes or result.path).stat().st_mtime    # the game writes them as the benchmark ends
        values = measures.means(measures.during(samples, written, lasted) if lasted else samples)
        if wrong := games.differences(result, profile):
            self._record(run, REFUSED, "Other settings", stats=numbers, values=values)
            raise Stopped(f"The run had other settings: {', '.join(wrong)}.")
        self._record(run, DONE, warm, counts=counts, stats=numbers, values=values)
        if counts:
            self._keep(run, result.frametimes, samples)
        return counts

    def _keep(self, run: int, frametimes: Path | None, samples: list[measures.Sample]) -> None:
        """The frame times and the readings of a run that counts, beside the series."""
        name = f"{self.saved.id}-{run + 1}"
        try:
            if frametimes:
                shutil.copy2(frametimes, self.folder / f"{name}-frames.csv")
            measures.write(self.folder / f"{name}-readings.csv", samples)
        except OSError as error:
            applog.once(f"The frame times of a run could not be kept: {error}")

    def _open(self) -> None:
        """Starts the game and waits for its window. Ubisoft Connect gets a second start when the game is not there after
        START_AGAIN seconds: it can crash and start itself again, and then the game it was starting closes."""
        m, profile = self.machine, self.profile
        if problem := m.launch(profile):
            raise Stopped(problem)
        again = m.now() + START_AGAIN if profile.ubisoft else None

        def opened() -> bool:
            nonlocal again
            if m.window(profile.window) is not None:
                return True
            if again is not None and m.now() >= again and not m.running(profile.program):
                again = None
                self._log(f"{profile.title} is not there after {START_AGAIN} s. Ubisoft Connect is asked once more")
                if problem := m.launch(profile):
                    raise Stopped(problem)
            return False
        self.opened = True
        self._wait(opened, WINDOW_WAIT, "Waiting for the game's launcher", "The game's launcher did not open.", game=False)

    def _watch(self, run: int, ended: Callable[[], bool]) -> list[measures.Sample]:
        """Until the run ends; the readings of it. The run hung when it takes too long, or when the game uses no CPU time
        for a while."""
        m = self.machine
        ends = m.now() + RUN_WAIT
        used, since = m.cpu_time(self.profile.program), m.now()
        m.start_reading()
        samples = [m.reading()]
        while not ended():
            self._check()
            now, cpu = m.now(), m.cpu_time(self.profile.program)
            if cpu is None:
                self._record(run, CLOSED, "The game closed")
                raise Stopped(f"{self.profile.title} closed during {self._called(run).lower()}.")
            if cpu != used:
                used, since = cpu, now
            elif now - since >= STALL:
                self._hung(run, f"the game stood still for {STALL} s")
            if now >= ends:
                self._hung(run, f"it did not end in {RUN_WAIT // 60} minutes")
            m.sleep(POLL)
            samples.append(m.reading())
        m.stop_reading()
        return samples

    def _hung(self, run: int, why: str) -> None:
        self.machine.kill(self.profile)
        self._record(run, HUNG, why[0].upper() + why[1:])
        raise Stopped(f"{self._called(run)} hung: {why}. {self.profile.title} was ended.")

    def _keys(self, steps) -> bool:
        """Presses the keys of *steps*. False when a screen they wait for did not come: the keys after it would be lost."""
        found = self.machine.focus(self.profile.window)
        if found:
            self._log(found)
        for step in steps:
            self._check()
            if isinstance(step, See):
                if not self._see(step):
                    return False
                continue
            if isinstance(step, If):
                if self._see(See(step.mark, step.wait, then=0)) and not self._keys(step.steps):
                    return False
                continue
            if isinstance(step, Click):
                sent = "sent" if self.machine.click(step.x, step.y) else "NOT sent"
                self._log(f"Click at {step.x}, {step.y}: {sent}, then {step.wait:g} s")
                self.machine.sleep(step.wait)
                continue
            name, wait = step
            if name == POINTER:
                self.machine.pointer_away()
                self._log("Pointer to the corner")
            else:
                self._press(name, f", then {wait:g} s")
            self.machine.sleep(wait)
        return True

    def _press(self, name: str, then: str = "") -> None:
        self._log(f"Key {name}: {'sent' if self.machine.press(name) else 'NOT sent'}{then}")

    def _see(self, see: See) -> bool:
        """Until the screen shows the mark, see.wait seconds at most. The log keeps how sure it was."""
        m, began, best, looks = self.machine, self.machine.now(), 0.0, 0
        while (waited := m.now() - began) < see.wait:
            self._alive()
            found = m.look([mark for mark in (see.mark, see.other, see.skip) if mark])
            there = max(found[see.mark], found[see.other] if see.other else 0.0)
            best, looks = max(best, there), looks + 1
            if see.skip and found[see.skip] >= screen.SEEN:
                self._press(see.skip_key, f", on {see.skip.name}, {found[see.skip]:.2f}")
            elif there >= screen.SEEN:
                self._log(f"Screen {see.mark.name}: seen after {waited:.1f} s, {there:.2f}")
                m.sleep(see.then)
                return True
            elif see.press:
                for number in range(see.times):
                    if number:
                        m.sleep(AGAIN)
                        shown = m.look([mark for mark in (see.mark, see.skip) if mark])
                        if max(shown.values()) >= screen.SEEN:
                            break                   # the first press did it, and the key does something else here
                    self._press(see.press, f", until {see.mark.name}")
            m.nudge()
            m.sleep(SEE_EVERY)
        self._log(f"Screen {see.mark.name}: NOT seen in {see.wait:g} s, {best:.2f} at most, {looks} looks")
        return False

    def _counts(self, folder: Path, log: Path) -> tuple[int, int]:
        """How many runs began and ended: by the game's folder per run, or by its log's lines."""
        if self.profile.results:
            found = games.run_folders(folder / self.profile.results, self.profile.report)
        else:
            text = _text(log)
            found = text.count(self.profile.started), text.count(self.profile.stopped)
        if found != self.seen:
            self._log(f"Runs begun {found[0]}, ended {found[1]}")
            self.seen = found
        return found

    def _begun(self, folder: Path, log: Path, starts: int) -> bool:
        """Whether a run goes on: the game says so in its files, or shows it on the screen when its files come at the end."""
        if mark := self.profile.running:
            return self.machine.look([mark])[mark] >= screen.SEEN
        return self._counts(folder, log)[0] > starts

    def _started(self, folder: Path, log: Path, starts: int, keys) -> bool:
        """Whether the run started. Keys that do not look at the screen are pressed once more when it did not start
        soon. The second round gets a full START_WAIT of its own, since it can last longer than the first one's rest. Keys that look at the screen were not lost, so they are not pressed again."""
        blind = not any(isinstance(step, See) for step in keys)
        again = self.machine.now() + RETRY if blind else None
        ends = self.machine.now() + START_WAIT
        while self.machine.now() < ends:
            if self._begun(folder, log, starts):
                return True
            self._alive()
            if again is not None and self.machine.now() >= again:
                again = None
                self._keys(keys)
                ends = self.machine.now() + START_WAIT
            self.machine.sleep(POLL)
        return self._begun(folder, log, starts)

    def _shown(self, log: Path, mark: int) -> None:
        """Until the results are on screen, and a moment more."""
        if self.profile.shown:
            ends = self.machine.now() + SHOWN_WAIT
            while self.profile.shown not in _text(log)[mark:] and self.machine.now() < ends:
                self._alive()
                self.machine.sleep(POLL)
        self.machine.sleep(self.profile.settle or SETTLE)

    def _result(self, folder: Path, began: float) -> games.Result:
        ends = self.machine.now() + RESULTS_WAIT
        per_run = bool(self.profile.results)
        while True:
            found = games.results(folder / self.profile.results if per_run else folder, began,
                                  self.profile.report if per_run else "")
            if found:
                try:
                    return games.read_result(found[-1])
                except games.GameError:
                    pass                        # still being written
            if self.machine.now() >= ends:
                raise Stopped("The game wrote no results.")
            self.machine.sleep(POLL)

    def _quit(self) -> None:
        self.said.emit(f"Quitting {self.profile.title}")
        self._keys(self.profile.quit)
        ends = self.machine.now() + QUIT_WAIT
        while self.machine.running(self.profile.program) and self.machine.now() < ends:
            self.machine.sleep(POLL)
        if self.machine.running(self.profile.program):
            self.said.emit(f"Quit {self.profile.title} yourself.")

    def _check(self) -> None:
        if self.abandoned:
            self.machine.kill(self.profile)
            raise Stopped(f"Stopped by hand. {self.profile.title} was ended.")
        if self.cancelled:
            raise Stopped("Canceled.")

    def _pause(self, seconds: float) -> None:
        self._log(f"Wait {seconds:.1f} s")
        ends = self.machine.now() + seconds
        while self.machine.now() < ends:
            self._alive()
            self.machine.sleep(POLL)

    def _alive(self) -> None:
        self._check()
        if not self.machine.running(self.profile.program):
            raise Stopped(f"{self.profile.title} closed.")

    def _wait(self, ready: Callable[[], bool], seconds: float | None, doing: str, failed: str, game: bool = True) -> None:
        """Until *ready*, without an end when *seconds* is None; with *game* the game must run all the while."""
        if doing:
            self.said.emit(doing)
        ends = None if seconds is None else self.machine.now() + seconds
        while not ready():
            if ends is not None and self.machine.now() >= ends:
                raise Stopped(failed)
            if game:
                self._alive()
            else:
                self._check()
            self.machine.sleep(POLL)


def _changes(names: list[str], before: dict[str, str], now: dict[str, str]) -> str:
    return ", ".join(f"{name} was {before.get(name)} and is {now.get(name)}" for name in names)
