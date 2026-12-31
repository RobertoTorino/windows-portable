# SPDX-License-Identifier: GPL-3.0-or-later
"""A series with nobody at the buttons: the agreed settings written, the handheld read before every run, the warm-up left out, a
run with other settings refused, a run started by hand when the keys do not start it, and a series that goes on."""

from __future__ import annotations

import pytest
from fake_game import HANDHELD, FakeCyberpunk, FakeFarCry6, FakeMachine, FakeRegistry

from game_benchmark import games, hand, history, runner
from game_benchmark.profiles import CYBERPUNK, FARCRY6, SOTTR


@pytest.fixture
def machine(tmp_path):
    return FakeMachine(tmp_path / "handheld")


def series(machine, tmp_path, profile=SOTTR, saved=None):
    made = runner.Series(profile, machine, tmp_path / "runs", saved)
    made.told, made.states = [], []
    made.done.connect(lambda *args: made.told.append(args))
    made.ran.connect(lambda: made.states.append([run.state for run in made.saved.runs]))
    return made


def ran(machine, tmp_path, profile=SOTTR, saved=None):
    made = series(machine, tmp_path, profile, saved)
    made.start(threaded=False)
    return made


def steps(tmp_path):
    return (tmp_path / "runs" / runner.STEPS).read_text(encoding="utf-8")


def test_a_series_runs_six_times_and_five_count(machine, tmp_path, qapp):
    made = ran(machine, tmp_path)
    assert made.told == [(True, "5 runs count.")]
    assert [run.stats["avg"] for run in made.saved.runs] == [71.5, 72.5, 73.5, 74.5, 75.5, 76.5]
    assert [run.counts for run in made.saved.runs] == [False, True, True, True, True, True]
    assert made.saved.places() == [None, 1, 2, 3, 4, 5]
    assert made.saved.runs[1].stats["low1"] > 0 and made.saved.runs[1].values["Chip power"] == 25
    # The launcher, up until Options is the chosen row, and three down in its list to Display and Graphics
    assert machine.pressed[:10] == ["enter", "up", "up", "up", "enter", "down", "down", "down", "enter", "r"]
    assert machine.pressed.count("r") == 6 and not machine.on and machine.awake_now == [True, False]
    assert len(list((tmp_path / "runs").glob("*-frames.csv"))) == len(list((tmp_path / "runs").glob("*-readings.csv"))) == 5
    [kept] = history.load(tmp_path / "runs")
    assert kept == made.saved and kept.average("avg") == 74.5 and round(kept.average("per_watt"), 2) == 2.98
    assert history.to_go_on([kept], SOTTR.title) is None


def test_the_agreed_settings_are_written_first(machine, tmp_path, qapp):
    ran(machine, tmp_path)
    written = machine.registry.keys[SOTTR.registry]
    assert written["VSync"] == (0, 4) and written["FullscreenWidth"] == (1920, 4) and "RefreshRate" not in written
    assert len(written) == len(SOTTR.values) and machine.registry.keys[r"Software\Other"] == {"X": (1, 4)}


def test_a_run_with_other_settings_stops_the_series(machine, tmp_path, qapp):
    machine.wrong = {"VSync": "true"}
    made = ran(machine, tmp_path)
    assert made.told == [(False, "The run had other settings: VSync.")]
    assert made.saved.runs[0].state == history.REFUSED and not machine.on


def test_a_handheld_that_changes_stops_the_series(machine, tmp_path, qapp):
    machine.handhelds = [dict(HANDHELD), dict(HANDHELD), {**HANDHELD, "Power": "Battery", "Screen": "1920 x 1080, 60 Hz"}]
    made = ran(machine, tmp_path)
    assert made.told == [(False, "The handheld changed: Power was Charger and is Battery.")]
    assert len(made.saved.counted) == 1 and not machine.on             # the game does not stay open and use the battery
    wrong = ran(machine, tmp_path, saved=made.saved)
    assert "differs from the start of the series: Power was Charger" in wrong.told[0][1]


@pytest.mark.parametrize(("state", "stops"), [((19, False), True), ((19, True), False), ((21, False), False), (None, False)])
def test_a_battery_that_is_almost_empty_stops_it(machine, tmp_path, qapp, state, stops):
    machine.power = state
    assert (ran(machine, tmp_path).told[0][0] is False) is stops


def test_a_run_the_keys_do_not_start_is_started_by_hand(machine, tmp_path, qapp):
    made, asked = series(machine, tmp_path), []
    machine.by_hand_after = 10**9
    made.hand.connect(lambda text: (asked.append(text), setattr(machine, "by_hand_after", machine.waits + 3000)))
    made.start(threaded=False)
    assert asked == [hand.todo(runner.WARMING, SOTTR.by_hand)] and made.told[0][0] is True        # it waits as long as it takes
    assert any(history.WAITING in states for states in made.states)


def test_a_later_run_has_steps_of_its_own(machine, tmp_path, qapp):
    made, asked = series(machine, tmp_path), []
    made.ran.connect(lambda: setattr(machine, "by_hand_after", 10**9) if len(made.saved.counted) == 1 and not asked else None)
    made.hand.connect(lambda text: (asked.append(text), setattr(machine, "by_hand_after", machine.waits + 5)))
    made.start(threaded=False)
    assert asked == [hand.todo("Run 2 of 5", SOTTR.by_hand_again)] and made.told[0][0] is True


def test_stop_after_the_run_and_go_on(machine, tmp_path, qapp):
    made = series(machine, tmp_path)
    made.ran.connect(lambda: setattr(made, "stopping", len(made.saved.runs) == 2))
    made.start(threaded=False)
    assert made.told == [(True, "1 run counts.")] and not machine.on
    halfway = history.to_go_on(history.load(tmp_path / "runs"), SOTTR.title)
    assert halfway.left == 4 and not halfway.busy
    again = ran(machine, tmp_path, saved=halfway)
    assert again.told == [(True, "4 runs count.")] and [run.counts for run in again.saved.runs] == [False, True, False, True, True, True, True]
    assert again.saved.places() == [None, 1, None, 2, 3, 4, 5]
    assert len(history.load(tmp_path / "runs")) == 1


def test_stop_now_ends_the_game(machine, tmp_path, qapp):
    machine.by_hand_after = 10**9
    made = series(machine, tmp_path)
    made.hand.connect(lambda _text: setattr(made, "abandoned", True))
    made.start(threaded=False)
    assert made.told == [(False, "Stopped by hand. Shadow of the Tomb Raider was ended.")] and machine.killed == 1


def test_a_run_that_hangs_ends_the_game_and_the_series_goes_on(machine, tmp_path, qapp):
    machine.frozen_run = 3
    made = ran(machine, tmp_path)
    assert made.told == [(False, "Run 2 hung: the game stood still for 60 s. Shadow of the Tomb Raider was ended.")] and not machine.on
    assert [run.state for run in made.saved.runs] == ["Done", "Done", "Hung"]
    machine.frozen_run = None
    assert ran(machine, tmp_path, saved=history.load(tmp_path / "runs")[0]).told == [(True, "4 runs count.")]


def test_what_stops_a_series_before_the_game_starts(machine, tmp_path, qapp):
    machine.on = True
    assert ran(machine, tmp_path).told == [(False, "Shadow of the Tomb Raider is running. Close it first.")] and machine.on
    machine.on = machine.has_game = False
    assert "is not installed. Install it from GOG or Steam first." in ran(machine, tmp_path).told[0][1]
    machine.has_game, machine.handhelds = True, [{**HANDHELD, "Update waiting": "Yes"}]
    assert "waits for a restart" in ran(machine, tmp_path).told[0][1]
    machine.handhelds, machine.problem = [dict(HANDHELD)], "It cannot start."
    assert ran(machine, tmp_path).told == [(False, "It cannot start.")]
    machine.problem, machine.desktop = "", "Resolution: 1280 x 800"
    assert "did not see a screen of 1920 x 1080" in ran(machine, tmp_path).told[0][1] and not machine.on


def test_an_error_of_our_own_is_told_too(machine, tmp_path, qapp, monkeypatch):
    monkeypatch.setattr(machine, "documents", lambda _profile: 1 / 0)
    made = ran(machine, tmp_path)
    assert made.told == [(False, "The series stopped: ZeroDivisionError: division by zero")] and machine.awake_now[-1] is False


def test_keys_lost_while_the_game_stands_still_do_no_harm(machine, tmp_path, qapp):
    made, launch = series(machine, tmp_path), machine.launch
    made.starting.connect(lambda: setattr(machine, "lost_until", machine.clock + 45))
    machine.launch = lambda profile: (launch(profile), setattr(machine, "page", "menu"))[0]
    made.start(threaded=False)
    assert made.told[0][0] is True and machine.pressed.count("up") > 3 and machine.runs == 6


@pytest.mark.parametrize("row", range(5))
def test_the_menu_is_seen_whichever_row_is_chosen(machine, tmp_path, qapp, row):
    machine.first_row, machine.thanks = row, row == 0                   # and the thanks of a first start are closed
    assert ran(machine, tmp_path).told[0][0] is True and machine.runs == 6


def test_a_handheld_without_amds_driver_has_no_watts(machine, tmp_path, qapp):
    machine.gpu = False
    made = ran(machine, tmp_path)
    assert made.told[0][0] is True and made.saved.average("per_watt") is None and "GPU load" not in made.saved.runs[1].values


# --- Cyberpunk 2077 ---------------------------------------------------------------------------------------------------

def test_cyberpunk_writes_a_folder_per_run(tmp_path, qapp):
    machine = FakeCyberpunk(tmp_path / "handheld")
    made = ran(machine, tmp_path, CYBERPUNK)
    assert made.told == [(True, "5 runs count.")] and made.saved.runs[1].stats["avg"] == 60.5
    first = ["space", "space", "down", "up", "enter", "3", "3", "3", "b", "enter"]
    assert machine.pressed[:len(first)] == first and machine.pressed.count("b") == 6 and not machine.on
    assert "Key space: sent, on cyberpunk-intro, 1.00" in steps(tmp_path) and "Done: 5 runs count" in steps(tmp_path)
    assert "Screen cyberpunk-menu: seen after" in steps(tmp_path)


def test_a_run_with_upscaling_stops_the_series(tmp_path, qapp):
    machine = FakeCyberpunk(tmp_path / "handheld")
    machine.wrong = {"FSR2Enabled": True}
    assert ran(machine, tmp_path, CYBERPUNK).told == [(False, "The run had other settings: FSR2Enabled.")]


@pytest.mark.parametrize("intro, late", [(40.0, 0.0), (0.0, 12.0), (90.0, 3.0)])
def test_each_key_waits_for_its_screen_and_none_is_lost(tmp_path, qapp, intro, late):
    machine = FakeCyberpunk(tmp_path / "handheld")
    machine.intro, machine.late = intro, late
    made = series(machine, tmp_path, CYBERPUNK)
    machine.launch(CYBERPUNK)
    (tmp_path / "runs").mkdir()
    assert made._keys(CYBERPUNK.to_benchmark) and machine.runs == 1
    assert machine.pressed == (["space"] if intro else []) + ["space", "down", "up", "enter", "3", "3", "3", "b", "enter"]


def test_a_screen_that_does_not_come_asks_for_a_hand(tmp_path, qapp):
    machine = FakeCyberpunk(tmp_path / "handheld")
    machine.hidden, machine.by_hand_after = True, 400
    made, asked = series(machine, tmp_path, CYBERPUNK), []
    made.hand.connect(lambda text: (asked.append(text), setattr(machine, "hidden", False)))
    made.start(threaded=False)
    assert asked == [hand.todo(runner.WARMING, CYBERPUNK.by_hand)] and machine.runs == 6
    assert "Screen cyberpunk-title: NOT seen in 180 s, 0.30 at most" in steps(tmp_path)
    assert machine.nudges > 100                                         # each look asks the game for the keyboard's symbols


# --- Far Cry 6 --------------------------------------------------------------------------------------------------------

def test_far_cry_has_its_average_only(tmp_path, qapp):
    machine = FakeFarCry6(tmp_path / "handheld")
    made = ran(machine, tmp_path, FARCRY6)
    assert made.told == [(True, "5 runs count.")] and machine.runs == 6 and not machine.on and not machine.popup
    assert made.saved.runs[1].stats == {"avg": 45.0} and made.saved.average("low1") is None
    assert machine.pointer_in_run == 6                                  # it is away while a run is on screen


def test_a_start_that_ubisoft_connect_loses_is_done_once_more(tmp_path, qapp):
    machine = FakeFarCry6(tmp_path / "handheld")
    machine.refused = 1
    assert ran(machine, tmp_path, FARCRY6).told[0][0] is True and len(machine.launched) == 2
    machine = FakeFarCry6(tmp_path / "other")
    machine.refused = 9
    assert ran(machine, tmp_path, FARCRY6).told == [(False, "The game's launcher did not open.")] and len(machine.launched) == 2


# --- The app or the handheld stopped ----------------------------------------------------------------------------------

@pytest.mark.parametrize(("boot", "why"), [("boot-1", "The handheld restarted"), ("boot-0", "The app closed")])
def test_a_series_that_was_busy_can_go_on(tmp_path, boot, why):
    saved = history.new(SOTTR.title, 1_790_000_000.0)
    saved.busy, saved.boot, saved.handheld = True, "boot-0", dict(HANDHELD)
    saved.runs = [history.Run("Done", True, stats={"avg": 70.0}), history.Run("Running")]
    assert history.save(tmp_path, saved)
    broken = history.stopped(tmp_path, history.load(tmp_path), boot)
    assert broken.outcome == why and [run.state for run in broken.runs] == ["Done", "Hung"]
    assert history.stopped(tmp_path, history.load(tmp_path), boot) is None and history.to_go_on([broken], SOTTR.title).left == 4


def test_a_settings_key_the_game_has_not_written_yet():
    with pytest.raises(games.GameError, match="The game has no settings yet"):
        games.write_values(SOTTR, FakeRegistry({}))
