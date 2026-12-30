# SPDX-License-Identifier: GPL-3.0-or-later
"""What the recorder does with its sources, with a clock and sources of the test."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from types import SimpleNamespace

import pytest

from logwatch_manager import ROOT, ignored, options, store
from logwatch_manager.records import CRITICAL, ERROR, INFO, Record, from_json
from logwatch_manager.recorder import EVERY, Recorder

NOW = datetime(2026, 12, 27, 12).timestamp()


class Fake:
    def __init__(self, key, place):
        self.key, self.place = key, place
        place.opened.append(key)

    def poll(self, now):
        self.place.polled.append(self.key)
        found = self.place.lines.pop(self.key, [])
        if isinstance(found, Exception):
            raise found
        return found

    def close(self):
        self.place.closed.append(self.key)

    def told(self, lines, _now):
        self.place.failed += [r.finding for r in lines if r.finding]
        return [Record(NOW, INFO, "games", "RPCS3", "The last lines")] if self.place.failed else []


@pytest.fixture
def place(tmp_path):
    made = SimpleNamespace(home=tmp_path / "home", ini=tmp_path / "app.ini", days=tmp_path / "days", state=tmp_path / "state.json",
                           lines={}, opened=[], polled=[], closed=[], told=[], failed=[], versions={"Windows": "26300.1", "BIOS": "P5.00"})
    made.home.mkdir()

    def recorder():
        makers = {key: (lambda _m, _o, key=key: Fake(key, made)) for key in ("system", "apps", "games", "reports", "network", "windows", "logs")}
        return Recorder(made.days, made.state, made.home, made.ini, makers, lambda _home: dict(made.versions),
                        lambda: made.told.append(1))
    made.recorder = recorder
    made.texts = lambda: [r.text for r in reversed(store.last(made.days, 100))]
    return made


def line(level=INFO, source="games", time=NOW, finding=""):
    return Record(time, level, source, "RPCS3", "a line", finding)


def test_each_source_has_its_turn(place):
    recorder = place.recorder()
    recorder.start(NOW)
    assert 0 < recorder.step(NOW) <= EVERY["system"]
    assert sorted(place.polled) == ["apps", "games", "logs", "network", "reports", "system", "windows"]
    place.polled.clear()
    recorder.step(NOW + 5)
    assert sorted(place.polled) == ["apps", "system", "windows"]
    recorder.step(NOW + 15)
    assert "reports" not in place.polled and {"games", "network"} <= set(place.polled)


def test_the_first_lines_say_what_changed_and_what_was_cut_off(place):
    first = place.recorder()
    first.start(NOW)
    first.step(NOW + 60)
    place.versions["BIOS"] = "P5.01"
    second = place.recorder()                                           # no stop(): the place froze
    second.start(NOW + 600)
    texts = " ".join(place.texts())
    assert "Its last sign was at 27-12-2026 12:01:00" in texts and "BIOS P5.00 became P5.01" in texts
    second.stop(NOW + 700, "it was turned off")
    place.recorder().start(NOW + 800)
    assert sum("cut off" in text for text in place.texts()) == 1
    assert [r.finding for r in store.findings(place.days)] == ["The recording was cut off"]


def test_without_full_only_what_went_wrong_is_kept(place):
    place.ini.write_text("[General]\nfull=false\nnetwork=false\nweeks=2\n")
    recorder = place.recorder()
    place.lines["games"] = [line(), line(ERROR)]
    recorder.step(NOW)
    assert store.totals(place.days).levels == [0, 0, 1, 0] and "network" not in place.opened


def test_a_changed_setting_works_at_once(place):
    recorder = place.recorder()
    recorder.step(NOW)
    place.ini.write_text("[General]\ngames=false\n")
    recorder.changed(NOW + 1)
    place.polled.clear()
    place.lines["system"] = [line(source="games"), line(source="system")]
    recorder.step(NOW + 2)
    assert "games" not in place.polled and "games" in place.closed
    assert any("4 of 5 logs" in text for text in place.texts())
    assert store.search(place.days, store.Search(sources=frozenset({"games"}))).total == 0


def test_a_source_that_fails_says_so_once_and_the_others_go_on(place):
    recorder = place.recorder()
    for turn in range(3):
        place.lines.update(games=OSError("gone"), apps=[line(source="apps")])
        recorder.step(NOW + 61 * turn)
    assert sum("could not be read" in text for text in place.texts()) == 1 and place.texts().count("a line") == 3


def test_a_benchmark_series_gets_the_lightest_state(place):
    recorder = place.recorder()
    recorder.step(NOW)
    mark = place.home / "windows-portable-suite" / "windows-portable-benchmark" / "running"
    mark.parent.mkdir(parents=True)
    mark.write_text("{}")
    import os
    os.utime(mark, (NOW, NOW))
    recorder.step(NOW + 10)
    place.polled.clear()
    for second in range(15, 60, 5):
        recorder.step(NOW + second)
    assert set(place.polled) == {"system", "windows", "logs"} and {"apps", "network"} <= set(place.closed)
    mark.unlink()
    recorder.step(NOW + 80)
    assert "network" in place.polled
    assert sum("series" in text for text in place.texts()) == 2


def test_a_message_only_for_news(place):
    recorder = place.recorder()
    place.lines["reports"] = [line(CRITICAL, "system", NOW - 6 * 86400, "Blue screen")]
    recorder.step(NOW)
    assert place.told == []
    place.lines["system"] = [line(CRITICAL, "system", NOW - 30, "The handheld stopped")]
    recorder.step(NOW + 5)
    assert place.told == [1]


def test_an_ignored_line_is_not_recorded_and_counted(place):
    listed, counted = ignored.beside(place.ini), place.state.with_name("skipped.json")
    entry = ignored.entry(line(ERROR), ignored.KNOWN, NOW)
    recorder = place.recorder()
    ignored.write(listed, [entry])
    recorder.changed(NOW)
    other = Record(NOW, ERROR, "games", "RPCS3", "a line with another code")
    place.lines["games"] = [line(ERROR, time=NOW + 1), line(CRITICAL, time=NOW + 2), other]
    recorder.step(NOW + 3)
    assert "a line" not in place.texts() and other.text in place.texts() and place.told == []
    assert any("1 line ignored" in text for text in place.texts())
    recorder.stop(NOW + 4, "it was turned off")
    assert ignored.read_skipped(counted) == {entry.key: 2}
    again = place.recorder()                                            # the count goes on after a start
    again.start(NOW + 5)
    place.lines["games"] = [line(ERROR)]
    again.step(NOW + 20)
    assert ignored.read_skipped(counted) == {entry.key: 3}
    ignored.write(listed, [])
    again.changed(NOW + 30)
    place.lines["games"] = [line(ERROR)]
    again.step(NOW + 31)
    assert "a line" in place.texts() and ignored.read_skipped(counted) == {}


def test_what_the_disk_does_not_take_waits(place, monkeypatch):
    recorder = place.recorder()
    recorder.step(NOW)
    place.lines["system"] = [line(CRITICAL, "system", NOW + 1, "The handheld stopped")]
    real = recorder.store.write

    def full(_day, _records):
        raise OSError("the disk is full")
    monkeypatch.setattr(recorder.store, "write", full)
    saved = json.loads(place.state.read_text())["alive"]
    for later in (5, 35, 65):                                           # also a look without a new line is no good one
        with pytest.raises(OSError, match="full"):
            recorder.step(NOW + later)
    assert json.loads(place.state.read_text())["alive"] == saved and place.told == []
    monkeypatch.setattr(recorder.store, "write", real)
    recorder.step(NOW + 92)
    assert place.texts().count("a line") == 1 and place.told == [1] and recorder.waiting == {}


def test_an_index_that_fails_is_made_later(place, monkeypatch):
    recorder = place.recorder()
    recorder.step(NOW)
    place.lines["system"] = [line(source="system")]
    real = recorder.store.index
    monkeypatch.setattr(recorder.store, "index", lambda _day: (_ for _ in ()).throw(OSError("busy")))
    for later in (5, 35):
        with pytest.raises(OSError, match="busy"):
            recorder.step(NOW + later)
    monkeypatch.setattr(recorder.store, "index", real)
    recorder.step(NOW + 62)
    assert place.texts().count("a line") == 1


def test_a_list_that_is_not_ours_ignores_nothing(tmp_path):
    path = tmp_path / "x-ignored.json"
    good = ignored.entry(line(), ignored.FALSE, NOW)
    for text in ("{", "{}", "[1, {}]", '[{"since": 1, "why": "x", "level": 0, "source": "games", "name": "a", "text": "b"}]'):
        path.write_text(text)
        assert ignored.read(path) == []
    ignored.write(path, [good])
    assert ignored.read(path) == [good] and ignored.read(tmp_path / "none") == []


def test_purge_and_what_is_too_old(place):
    recorder = place.recorder()
    place.lines["reports"] = [line(time=NOW - 40 * 86400), line(source="system")]
    recorder.step(NOW)
    assert store.totals(place.days).lines == 1
    recorder.purge(NOW + 1)
    assert place.texts() == ["Logwatch | INFO | Logwatch Recorder | All logs were purged."]


def test_a_broken_state_is_no_reason_to_stop(place):
    place.state.write_text("{")
    recorder = place.recorder()
    recorder.start(NOW)
    assert json.loads(place.state.read_text())["alive"] == NOW


def test_the_options_take_only_what_they_know(tmp_path):
    ini = tmp_path / "x.ini"
    assert options.read(ini) == options.Options()
    ini.write_text("[General]\nweeks=900\nfull=perhaps\nhome=C:\\\\Windows\nnetwork=false\nnotify=false\n")
    read = options.read(ini)
    assert read.weeks == 4 and read.full and not read.notify and "network" not in read.sources and len(read.sources) == 4


def test_the_recorder_needs_no_qt():
    """The recorder runs all the time: Qt would cost memory for nothing."""
    code = ("import sys; sys.modules['PyQt6'] = None; import logwatch_manager.background, logwatch_manager.recorder, "
            "logwatch_manager.sources, logwatch_manager.events; print('fine')")
    paths = [str(ROOT), str(ROOT.parents[1] / "core")]
    done = subprocess.run([sys.executable, "-c", f"import sys; sys.path[:0] = {paths!r}; {code}"], capture_output=True, text=True)
    assert done.stdout.strip() == "fine", done.stderr


def test_what_fails_is_told_to_the_programs_logs(place):
    recorder = place.recorder()
    recorder.start(NOW)
    recorder.step(NOW)
    assert place.failed == []
    place.lines["windows"] = [line(ERROR, "system", NOW + 5, "Ended with error 0xC0000005")]
    recorder.step(NOW + 5)
    assert place.failed == ["Ended with error 0xC0000005"]
    assert {(r.finding, r.text) for r in store.last(place.days, 2)} == {("Ended with error 0xC0000005", "a line"), ("", "The last lines")}


def test_a_line_from_before_version_0_3_0_is_still_read():
    assert from_json('{"time": "2026-12-27T12:00:00.000+01:00", "level": "INFO", "source": "Emulators", "name": "RPCS3", '
                     '"text": "a"}').source == "games"
