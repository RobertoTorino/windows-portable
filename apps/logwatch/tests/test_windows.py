# SPDX-License-Identifier: GPL-3.0-or-later
"""The windows, the screen and the devices: what is told of them, and the real Windows once."""

from __future__ import annotations

import sys
import time

import pytest

from logwatch_manager import windows
from logwatch_manager.records import ERROR, INFO, WARNING
from logwatch_manager.windows import Story, Window

GAME, STORE = Window(1, "game.exe"), Window(2, "store.exe")


def texts(story, now=100.0):
    return [record.text for record in story.take(now)]


def test_which_window_is_in_front_is_told_once():
    story = Story()
    story.front(1, GAME)
    story.front(2, GAME)
    story.front(3, STORE)
    story.minimized(4, GAME, False)
    story.minimized(5, GAME, True)
    assert texts(story) == ["game.exe came to the front.", "store.exe came to the front.", "game.exe was minimized.",
                            "game.exe was opened again from the taskbar."]


def test_only_a_message_has_its_words():
    story = Story()
    story.front(1, Window(3, "game.exe", "Error | No disc"))
    story.front(2, Window(4, "game.exe", ""))
    assert texts(story) == ["game.exe opened a message: Error | No disc", "game.exe opened a message"]


def test_a_program_that_hangs():
    story = Story()
    story.front(0, GAME)
    story.look(5, True)                                         # loading takes a moment too
    story.look(10, False)
    assert len(texts(story)) == 1
    for time_ in (15, 20, 25):
        story.look(time_, True)
    story.look(30, False)
    hung, back = story.take(30)
    assert (hung.level, hung.finding) == (WARNING, "Stopped responding")
    assert back.text == "game.exe did not answer for about 15 seconds."


@pytest.mark.parametrize("code, shown, bad", [
    (0, "0", False), (3, "3", False), (0xFFFFFFFF, "0xFFFFFFFF", False), (0xC000013A, "0xC000013A", False),
    (0xC0000005, "0xC0000005", True), (0xE0434352, "0xE0434352", True)])
def test_how_a_program_ended(code, shown, bad):
    story = Story()
    story.ended(1, "game.exe", code)
    line, = story.take(2)
    assert line.text == f"game.exe ended with code {shown}." and line.level == (ERROR if bad else INFO)
    assert line.finding == (f"Ended with error {shown}" if bad else "")


def test_the_devices_of_one_look_are_one_line_and_no_finding():
    story = Story()
    for name in ("Xbox Controller", "HID-compliant mouse", "Xbox Controller", ""):
        story.device(name, False)
    story.device("Xbox Controller", True)
    gone, there = story.take(7)
    assert gone.text == "Gone: Xbox Controller, HID-compliant mouse" and there.text == "There: Xbox Controller"
    assert not gone.finding and gone.level == INFO and story.take(8) == []


def test_the_screen_and_the_sound():
    story = Story()
    story.show_screens(1, ["1920x1080 at 120 Hz, scale 150%"])
    story.show_screens(2, ["1920x1080 at 120 Hz, scale 150%"])
    story.show_screens(3, ["1920x1080 at 60 Hz, scale 150%", "3840x2160 at 60 Hz, scale 300%"])
    story.show_sound(4, {"a": ("Speakers", 1), "b": ("TV", 8)})
    story.show_sound(5, {"a": ("Speakers", 8), "b": ("TV", 1)})
    story.show_sound(6, {"a": ("Speakers", 8), "b": ("TV", 8)})
    found = texts(story)
    assert found[:2] == ["The screen is 1920x1080 at 120 Hz, scale 150%.",
                         "The screen changed from 1920x1080 at 120 Hz, scale 150% to 1920x1080 at 60 Hz, scale 150% and "
                         "3840x2160 at 60 Hz, scale 300%."]
    assert found[2:] == ["Speakers was on and is now unplugged.", "TV was unplugged and is now on.",
                         "TV was on and is now unplugged.", "There is no sound output left."]


def test_two_windows_that_fight_do_not_fill_the_log():
    story = Story()
    for number in range(windows.MOST + 20):
        story.front(1 + number / 100, (GAME, STORE)[number % 2])
    story.ended(2, "game.exe", 0xC0000005)                      # a finding always comes through
    found = story.take(2)
    assert len(found) == windows.MOST + 2 and found[-1].text.startswith("20 changes")


@pytest.mark.skipif(sys.platform != "win32", reason="the windows are Windows'")
def test_the_real_windows_can_be_asked_twice():
    """The source is opened again after each change of the settings."""
    for _ in range(2):
        source = windows.Windows()
        try:
            assert source.window and source.hooks
            found = source.poll(time.time())
            assert any(record.text.startswith("The screen is ") for record in found)
            assert not any(record.text.startswith("The screen is ") for record in source.poll(time.time()))
        finally:
            source.close()
        assert not source.hooks and not source.followed
    assert windows.device_name("SWD#MMDEVAPI#x#y") == "" == windows.device_name("USB#NOT_THERE#1#{x}")
