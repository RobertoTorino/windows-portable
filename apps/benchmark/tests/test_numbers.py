# SPDX-License-Identifier: GPL-3.0-or-later
"""The numbers: a game's frame times, what the handheld does meanwhile, the series on the disk, and two of them compared."""

from __future__ import annotations

import pytest
from fake_game import HANDHELD

from game_benchmark import frames, handheld, history, measures, report

TIMES = [10.0] * 990 + [50.0] * 10


def test_frame_times_and_their_lows(tmp_path):
    path = tmp_path / "SOTTR_ALLY_frametimes_1.txt"
    path.write_text("Frame, Time (ms), Delta (ms) , Memory (mb)\n0, 0, 0, 1\n" + "".join(f"1, 1, {t}, 1\n" for t in TIMES))
    assert frames.read(path) == TIMES                                   # without the first, which has no time
    found = frames.stats(TIMES)
    assert (round(found.low1), round(found.low01), found.stutter) == (20, 20, 1.0) and found.avg == pytest.approx(1000 * 1000 / 10400)
    path.write_text("something else")
    assert frames.read(path) == [] and frames.read(tmp_path / "gone.csv") == [] and frames.stats([10.0] * 50) is None


def test_a_difference_is_clear_only_when_the_runs_do_not_overlap():
    assert frames.difference([60, 61, 62], [61, 62, 63]) == (pytest.approx(100 / 61), False)
    assert frames.difference([60, 61, 62], [70, 71, 72])[1] is True and frames.difference([], [70]) is None


class Chip:
    closed = False

    def read(self):
        return 67.0, 63.0

    def gpu_load(self):
        return 97.0

    def watts(self):
        return None

    def close(self):
        self.closed = True


def test_the_readings_of_a_run(tmp_path):
    chip = Chip()
    reader = measures.Reader(lambda: chip, lambda: type("Load", (), {"read": lambda self: 40.0})(), lambda: 11.5, lambda: (80, False))
    sample = reader.read(5.0)
    reader.close()
    assert sample == (5.0, 97.0, 63.0, 40.0, 67.0, None, 11.5, 80) and chip.closed
    samples = [(float(n), n * 10.0, 63.0, 40.0, 67.0, None, 11.5, 80 - n) for n in range(10)]
    assert [row[0] for row in measures.during(samples, 8.0, 3.0)] == [5, 6, 7, 8] and measures.during(samples, 99, 1) == samples
    found = measures.means(samples)
    assert found["GPU load"] == 45 and found["Battery"] == 71 and "Chip power" not in found
    assert measures.text(found, "RAM") == "11.5 GB" and measures.text(found, "Chip power") == "—"
    measures.write(tmp_path / "x.csv", samples[:1])
    assert (tmp_path / "x.csv").read_text(encoding="utf-8").splitlines()[1] == "0.0,0.0,63.0,40.0,67.0,,11.5,80"


def made(name: str, mode: str, averages: list[float], watts: float = 25.0) -> history.Series:
    series = history.Series(name, "Shadow of the Tomb Raider", 1_790_000_000.0, handheld={**HANDHELD, "Mode": mode})
    series.runs = [history.Run(history.DONE, n > 0, "", {"avg": average, "low1": average - 15}, {"Chip power": watts, "GPU temp": 70.0}, n == 0)
                   for n, average in enumerate([averages[0], *averages])]
    return series


def test_two_series_beside_each_other():
    silent, turbo = made("1", "Silent", [50, 51, 52, 53], 13), made("2", "Turbo", [70, 71, 72, 73])
    apart = history.differences(silent, turbo)
    assert apart["avg"][1] and round(apart["avg"][0], 1) == 38.8 and apart["per_watt"][0] < 0 and "low01" not in apart
    page = report.page(silent, turbo)
    assert "background:#121214;color:#f5f4f0" in page and "{{" not in page     # the window's own colors
    assert "+38.8 %" in page and "Silent, charger" in page and "51.5 (50.0 to 53.0)" in page
    assert report.verdict((1.0, False)) == "≈" and report.verdict(None) == ""
    silent.game = "<b>"
    assert "<h1>&lt;b&gt;</h1>" in report.page(silent, turbo)


def test_series_on_the_disk(tmp_path):
    first, second = made("2026-12-28_10.00.00", "Silent", [50] * 4), made("2026-12-28_11.00.00", "Turbo", [70] * 2)
    assert history.load(tmp_path / "none") == [] and all(history.save(tmp_path, series) for series in (first, second))
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    (tmp_path / "other.json").write_text('{"runs": []}', encoding="utf-8")
    (tmp_path / f"{first.id}-2-frames.csv").write_text("x")
    assert history.load(tmp_path) == [second, first]
    assert history.to_go_on([second, first], first.game) is second and second.left == 3
    second.open = False
    assert history.to_go_on([second, first], first.game) is None
    history.delete(tmp_path, first)
    assert history.load(tmp_path) and not list(tmp_path.glob(f"{first.id}*"))


def test_a_series_of_version_0_1_0_stays_whole(tmp_path):
    """It has four runs that count, and says only in a note that the first one warmed up."""
    series = made("1", "Silent", [50, 51, 52, 55])
    series.outcome = history.ALL_DONE
    for run in series.runs:
        run.warm = False
    assert history.save(tmp_path, series)
    [found] = history.load(tmp_path)
    assert (found.whole, found.left, found.average("avg")) == (4, 0, 52) and history.to_go_on([found], found.game) is None
    assert found.places() == [None, 1, 2, 3, 4]
    found.outcome = "Stopped after a run"
    assert (found.whole, found.left) == (5, 1)


def test_the_handhelds_mode_and_what_is_not_right():
    turbo = "6fecc5ae-f350-48a5-b669-b472cb895ccf"
    assert handheld.mode(turbo, "") == "Turbo"
    assert handheld.mode("381b4222-f694-41f0-9685-ff5bb260df2e", "ded574b5-45a0-4f42-8737-46345c09c238") == "Best performance"
    assert handheld.mode("", "") == "—"
    assert handheld.advice(HANDHELD, (90, True), False, False) == []
    wrong = handheld.advice({**HANDHELD, "Screen": "1280 x 720, 120 Hz"}, (30, False), True, True)
    assert len(wrong) == 4 and "1280 x 720." in wrong[0] and "30 %" in wrong[1]
    assert handheld.advice(HANDHELD, (30, True), False, False) == []    # the charger is on
    assert handheld.changed(HANDHELD, {**HANDHELD, "Mode": "Silent", "Screen": "1280 x 720, 60 Hz"}) == ["Mode"]


def test_windows_answers_without_an_administrator():
    found = handheld.read()
    assert set(found) == set(HANDHELD) and found["Windows"] != "—" and found["Power"] in ("Charger", "Battery")
    assert isinstance(handheld.check(), list) and measures.used_memory() > 0.5
