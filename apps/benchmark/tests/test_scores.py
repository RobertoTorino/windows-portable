# SPDX-License-Identifier: GPL-3.0-or-later
"""The tests with a score, on a handheld with a 3DMark and a Geekbench of our own: how a run starts, what it gives and what goes
wrong. The scores are made up; nothing of the real programs runs here."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from fake_game import HANDHELD, FakeMachine
from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QColor, QFont, QImage, QPainter
from test_main_window import make

from game_benchmark import handheld, history, keys, measures, places, processes, report, scores
from game_benchmark.history import GEEKBENCH, STEEL
from game_benchmark.scores import Word, button, words

LONG = 60                               # s of one run
SAID = ("Geekbench 7.1.0 : https://www.geekbench.com/\n  Running Background Blur\n\nBenchmark Summary\n  GPU Score    {}\n\n"
        "Upload succeeded.\n  https://browser.geekbench.com/v7/gpu/1\n  https://browser.geekbench.com/v7/gpu/1/claim?key=SECRET\n")


class Asked:
    def __init__(self, machine, said: str) -> None:
        self.machine, self.at, self.text = machine, machine.clock + LONG, said

    @property
    def said(self) -> str | None:
        return self.text if self.machine.clock >= self.at else None


class FakeScores(FakeMachine):
    """3DMark shows its button after a while, takes a press only from the second one on, and saves a file as a run ends."""

    def __init__(self, root: Path) -> None:
        super().__init__(root)
        self.files: set[str] = {"3DMark-SteelNomad-900-old.3dmark-result"}
        self.until: float | None = None         # when the run that goes on ends
        self.deaf = 1                           # presses 3DMark does not hear
        self.shown = True                       # the button can be found
        self.result = "3DMark-SteelNomad-{}-20261231.3dmark-result"
        self.clicks, self.closed, self.versions = 0, 0, ["7.1.0"]
        self.said = SAID
        self.frozen = False                     # the test stands still
        self.lost = False                       # it ends without a result
        self.hand_at: float | None = None

    def _test(self) -> bool:
        """Whether the test itself runs now."""
        if self.hand_at is not None and self.clock >= self.hand_at:
            self.hand_at = None
            self.begin()
        if self.until is not None and self.clock >= self.until and not self.frozen:
            self.until = None
            if not self.lost:
                self.files.add(self.result.format(1100 + self.runs))
        return self.until is not None

    def begin(self) -> None:
        self.runs += 1
        self.until = self.clock + LONG

    def running(self, program: str) -> bool:
        return self._test() if program == scores.WORKER else self.on

    def cpu_time(self, program: str):
        if not self._test():
            return None
        self.cpu += not self.frozen
        return self.cpu

    def launch(self, profile) -> str:
        self.on = True
        return self.problem

    def version(self, test) -> str:
        return self.versions.pop(0) if len(self.versions) > 1 else self.versions[0]

    def saved(self) -> set[str]:
        self._test()
        return set(self.files)

    def reason(self) -> str:
        return scores.why("Message: Workload ended\nMessage: Failed to switch to full screen\n")

    def button(self, again: bool):
        return (0.25, 0.6) if self.shown else None

    def click_at(self, x: float, y: float) -> bool:
        self.clicks += 1
        if self.clicks > self.deaf:
            self.begin()
        return True

    def front(self, title: str) -> bool:
        return True

    def close_window(self, title: str) -> None:
        self.closed += 1
        self.on = False

    def ask(self, test):
        self.on = False
        self.runs += 1
        return Asked(self, self.said.format(5000 + self.runs))


@pytest.fixture
def machine(tmp_path):
    return FakeScores(tmp_path / "handheld")


def ran(machine, folder: Path, title: str = STEEL, saved=None, **signals):
    made = scores.series(scores.for_title(title), machine, folder, saved)
    made.told, made.asked = [], []
    made.done.connect(lambda whole, text: made.told.append((whole, text)))
    made.hand.connect(made.asked.append)
    for name, slot in signals.items():
        getattr(made, name).connect(slot)
    made.start(threaded=False)
    return made


def test_steel_nomad_runs_six_times_and_five_count(machine, tmp_path, qapp):
    made = ran(machine, tmp_path)
    assert made.told == [(True, "5 runs count.")] and made.asked == [] and machine.closed == 1
    assert machine.clicks == 7                                          # the first press was not heard
    assert [run.stats["score"] for run in made.saved.runs] == [1101, 1102, 1103, 1104, 1105, 1106]
    assert made.saved.average("score") == 1104 and made.saved.headline == "1104 points" and made.saved.average("avg") is None
    assert made.saved.average("score_per_watt") == pytest.approx(1104 / 25)
    assert made.saved.handheld[handheld.VERSION] == "7.1.0" and "1104 points" in (tmp_path / "steps.log").read_text(encoding="utf-8")
    assert len(list(tmp_path.glob("*-readings.csv"))) == 5 and history.load(tmp_path)[0].average("score") == 1104


def test_geekbench_gives_its_score_and_keeps_its_key_secret(machine, tmp_path, qapp):
    made = ran(machine, tmp_path, GEEKBENCH)
    assert made.told == [(True, "5 runs count.")] and made.saved.average("score") == 5004
    assert not any(b"SECRET" in file.read_bytes() for file in tmp_path.rglob("*") if file.is_file())


def test_geekbench_without_the_internet(machine, tmp_path, qapp):
    machine.said = "Could not connect. claim?key=SECRET"
    made = ran(machine, tmp_path, GEEKBENCH)
    assert made.told == [(False, "Geekbench gave no score. The free version needs the internet.")]
    assert made.saved.runs[0].state == history.REFUSED and made.saved.left == 5


def test_without_its_button_the_series_waits_for_a_hand(machine, tmp_path, qapp):
    """3DMark shows Steel Nomad Light first, or speaks a language of its own."""
    machine.shown = False

    def by_hand(_text: str) -> None:
        machine.hand_at = machine.clock + 30
        machine.shown = True                                            # its result has Run again
    machine.deaf = 0
    made = ran(machine, tmp_path, hand=by_hand)
    assert made.told == [(True, "5 runs count.")] and len(made.asked) == 1
    assert made.asked[0].startswith("The warm-up did not start by itself. In 3DMark:\n1. ") and "not Steel Nomad Light" in made.asked[0]


def test_steel_nomad_light_does_not_count(machine, tmp_path, qapp):
    machine.result = "3DMark-SteelNomadLight-{}-20261231.3dmark-result"
    made = ran(machine, tmp_path)
    assert "which is another test" in made.told[0][1] and not made.saved.counted and not machine.on


def test_a_test_that_fails_says_why(machine, tmp_path, qapp):
    machine.result = "3DMark-SteelNomad-failed-{}.3dmark-result"
    assert ran(machine, tmp_path).told == [(False, "Steel Nomad failed. 3DMark could not switch to full screen: another window came in "
                                                   "front of it.")]


def test_a_test_that_leaves_no_result(machine, tmp_path, qapp):
    machine.lost = True
    assert ran(machine, tmp_path).told[0][1].startswith("Steel Nomad gave no result. 3DMark could not")


def test_a_test_that_stands_still_is_ended(machine, tmp_path, qapp):
    machine.frozen = True
    made = ran(machine, tmp_path)
    assert made.told == [(False, "The warm-up hung: the test stood still for 60 s. 3DMark Steel Nomad was ended.")] and machine.killed


def test_a_new_version_does_not_go_on_with_an_old_series(machine, tmp_path, qapp):
    first = ran(machine, tmp_path, GEEKBENCH, ran=lambda: None)
    first.saved.runs = first.saved.runs[:3]
    machine.versions = ["7.2.0"]
    told = ran(machine, tmp_path, GEEKBENCH, first.saved).told[0][1]
    assert "Version was 7.1.0 and is 7.2.0" in told


def test_the_window_shows_the_scores(qapp, machine, monkeypatch):
    window = make(qapp, machine, there=(STEEL, GEEKBENCH))
    assert len(window.games_pane.list.pills) == 5 and window.games_pane.list.pills[STEEL].text() == f"{STEEL}   GOG"
    window.open_game(GEEKBENCH)
    assert "geekbench.com" in window.popup.text.toPlainText() and "Everyone can see it there" in window.popup.text.toPlainText()
    window.popup.content.chosen.emit("new")
    assert not window.isMinimized() and "5004 points   Turbo" in next(iter(window.results_pane.list.pills.values())).text()
    assert [head.text() for head in window.run_pane.heads] == ["Score", "", "W", "°C"]
    assert window.run_pane.rows[0][1][1].text() == "5002" and window.minimumSizeHint().height() <= 720
    machine.clock, machine.versions = machine.clock + 100, ["7.2.0"]
    window.open_game(GEEKBENCH)
    window.popup.content.chosen.emit("new")
    assert window.compare_pane.bars.names == ["score", "score_per_watt"]
    assert "7.1.0 and 7.2.0" in window.compare_pane.status.text()
    window.panes.setCurrentWidget(window.compare_pane)
    window.panes.grab()                                                 # the bars are painted
    page = report.page(*window.pair())
    assert "Score per watt" in page and "FPS" not in page and "1920 x 1080" not in page and "5004 (5002 to 5006)" in page
    window.open_game("3DMark Steel Nomad")
    window.popup.dismiss()
    window.close()


def test_a_test_that_is_not_there_says_where_to_get_it(qapp):
    window = make(qapp, there=())
    window.open_game(STEEL)
    assert "Install it from Steam or benchmarks.ul.com" in window.games_pane.status.text()
    window.close()


def test_the_button_of_steel_nomad_and_not_of_light():
    steel, light = [Word(100, 300, 90, 30, "STEEL"), Word(200, 300, 100, 30, "NOMAD")], Word(310, 300, 80, 30, "LIGHT")
    run, far = Word(210, 420, 50, 20, "RUN"), Word(900, 420, 50, 20, "RUN")
    assert button([*steel, far, run], False, 1920) == (235, 430)
    assert button([*steel, light, run], False, 1920) is None
    assert button([*steel, Word(120, 340, 80, 30, "Light"), run], False, 1920) is None      # on the next line
    assert button([*steel, far], False, 1920) is None and button([*steel, run], True, 1920) is None
    assert button([*steel, run, Word(270, 420, 60, 20, "Again")], True, 1920) == (300, 430)
    assert words("1|2|3|4|a|b\nnonsense\n") == [Word(1, 2, 3, 4, "a|b")]


def test_where_the_tests_come_from(tmp_path, monkeypatch):
    steel, geekbench = scores.SCORED
    apps = tmp_path / "steamapps"
    apps.mkdir()
    monkeypatch.setenv("ProgramFiles", str(tmp_path / "Programs"))
    monkeypatch.delenv("ProgramFiles(x86)", raising=False)
    monkeypatch.setattr(scores.games, "libraries", lambda: [apps])
    assert scores.source(steel) == scores.source(geekbench) == "Not installed"
    (apps / "appmanifest_231350.acf").write_text("")
    opened = []
    monkeypatch.setattr(scores, "open_path", lambda address: opened.append(address) or True)
    assert scores.source(steel) == "Steam" and scores.Machine(tmp_path).launch(steel) == "" and opened == ["steam://rungameid/231350"]
    for inside in (r"UL\3DMark\3DMark.exe", r"Geekbench 7\geekbench7.exe"):
        path = tmp_path / "Programs" / inside
        path.parent.mkdir(parents=True)
        path.write_text("")
    assert (scores.source(steel), scores.source(geekbench)) == ("UL", "Primate Labs")
    assert scores.Machine(tmp_path).version(geekbench) == "—"           # a file without a version


def test_the_readings_are_those_of_the_gpu_at_work():
    samples = [(float(n), load, 60.0, 40.0, 60.0, 20.0, 11.0, 90.0) for n, load in enumerate([2, 3, 97, 0, 98, 5])]
    assert [sample[0] for sample in measures.busy(samples)] == [2, 3, 4]
    blind = [(0.0, None, None, 1.0, None, None, 1.0, 1.0)] * 3
    assert measures.busy(blind) == blind


def test_windows_gives_a_version_and_a_family():
    system = Path(os.environ["SystemRoot"], "System32", "kernel32.dll")
    assert scores.file_version(system).startswith("10.0.")
    child = subprocess.Popen([sys.executable, "-c", "input()"], stdin=subprocess.PIPE)
    try:
        assert child.pid in processes.family([os.getpid()])
    finally:
        child.communicate(b"\n")
    assert keys.front("^no window has this title$") is False and keys.window("^no window has this title$") is None


def test_windows_reads_the_button(qapp, tmp_path):
    """The real text recognition, on a picture of our own that looks like 3DMark's first page."""
    image = QImage(1920, 1080, QImage.Format.Format_RGB32)
    image.fill(QColor("#1b1b22"))
    painter = QPainter(image)
    painter.setPen(QColor("white"))
    for x, y, size, text in ((160, 420, 60, "STEEL NOMAD"), (1100, 420, 60, "STEEL NOMAD LIGHT")):
        painter.setFont(QFont("Arial", size // 2, QFont.Weight.Bold))
        painter.drawText(x, y, text)
        painter.fillRect(x + 200, y + 100, 200, 70, QColor("#e8590c"))
        painter.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        painter.drawText(QRect(x + 200, y + 100, 200, 70), Qt.AlignmentFlag.AlignCenter, "RUN")
    painter.end()
    image.save(str(tmp_path / "page.png"))
    found = scores.read_picture(tmp_path / "page.png")
    if not found:
        pytest.skip("Windows has no text recognition here")
    place = button(found, False, 1920)
    assert place is not None and 360 <= place[0] <= 560 and 520 <= place[1] <= 590


def test_logwatch_and_the_disk_see_a_series_as_a_games(machine, tmp_path, qapp):
    made = ran(machine, places.runs(), GEEKBENCH)
    assert machine.awake_now == [True, False] and [series.id for series in history.load(places.runs())] == [made.saved.id]
    assert set(HANDHELD) < set(made.saved.handheld)
