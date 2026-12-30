# SPDX-License-Identifier: GPL-3.0-or-later
"""What each source makes of what it reads."""

from __future__ import annotations

import os
import sys
from datetime import datetime
from types import SimpleNamespace

import pytest

from logwatch_manager import events, findings, sources
from logwatch_manager.records import CRITICAL, ERROR, INFO, WARNING, Record

NOW = datetime(2026, 12, 27, 14, 46).timestamp()


# --- Our own apps ---------------------------------------------------------------------------------------------------

@pytest.fixture
def apps(tmp_path):
    folder = tmp_path / "windows-portable-suite" / "windows-portable-loader"
    folder.mkdir(parents=True)
    return SimpleNamespace(home=tmp_path, folder=folder, log=folder / "windows-portable-loader.log", memory={})


def test_an_apps_lines_get_the_tags_and_its_own_name(apps):
    apps.log.write_text("27-12-2026 14:00:00 INFO Game Loader 0.14.0 started. Core 1.16.0.\n"
                        "27-12-2026 14:00:01 ERROR Uncaught error\nTraceback (most recent call last):\n"
                        '  File "x.py", line 3, in go\nAttributeError: no attribute\n'
                        "27-12-2026 14:00:02 ERROR The game was not found.\n27-12-2026 14:00:03 IN", encoding="utf-8")
    reader = sources.AppLogs(apps.home, apps.memory)
    first, error, failed = reader.poll(NOW)
    assert first.text == "Logwatch | INFO | Game Loader | Game Loader 0.14.0 started. Core 1.16.0."
    assert (error.level, error.finding) == (ERROR, "Error in the code: AttributeError: no attribute")
    assert error.text.endswith("AttributeError: no attribute") and failed.finding == "The game was not found."
    assert reader.poll(NOW) == []
    with apps.log.open("a", encoding="utf-8") as out:                   # the line that was in the making
        out.write("FO Closed.\n")
    again = sources.AppLogs(apps.home, apps.memory).poll(NOW)           # after a restart of the recorder
    assert [r.text for r in again] == ["Logwatch | INFO | Game Loader | Closed."]


def test_the_form_with_the_tags_and_the_older_one_in_one_file(apps):
    apps.log.write_text(
        "27-12-2026 14:00:00 INFO Game Loader 0.14.0 started. Core 1.16.0.\n"
        "27-12-2026 14:00:01.250 Logwatch | INFO | Game Loader | START | Game Loader 0.15.0 started.\n"
        "27-12-2026 14:00:01.345 Logwatch | INFO | Game Loader | ACTION | Play: a game | with a line in its name\n"
        "27-12-2026 14:00:01.900 Logwatch | ERROR | Game Loader | RESULT | The game was not found.\n"
        "27-12-2026 14:00:02.001 Logwatch | ERROR | Rescue | Uncaught error\nTraceback:\nTypeError: no\n", encoding="utf-8")
    old, start, action, failed, error = sources.AppLogs(apps.home, apps.memory).poll(NOW)
    assert old.text.startswith("Logwatch | INFO | Game Loader | Game Loader 0.14.0")
    assert start.text == "Logwatch | INFO | Game Loader | START | Game Loader 0.15.0 started."      # the tags once
    assert action.text.endswith("| ACTION | Play: a game | with a line in its name")
    assert round(action.time - start.time, 3) == 0.095
    assert (failed.level, failed.finding) == (ERROR, "The game was not found.")
    assert (error.name, error.finding) == ("Rescue", "Error in the code: TypeError: no")
    assert apps.memory["names"] == {"windows-portable-loader": "Game Loader"}


def test_a_log_that_turned_over_loses_nothing(apps):
    apps.log.write_text("27-12-2026 14:00:00 INFO one\n")
    reader = sources.AppLogs(apps.home, apps.memory)
    reader.poll(NOW)
    with apps.log.open("a") as out:
        out.write("27-12-2026 14:00:01 INFO two\n")
    os.replace(apps.log, apps.folder / "windows-portable-loader.log.1")
    apps.log.write_text("27-12-2026 14:00:02 INFO 3\n")
    assert [r.text[-3:] for r in reader.poll(NOW)] == ["two", "| 3"]


def test_the_log_of_the_portal_counts_and_a_crash_file_does_not(apps):
    portal = apps.home / "windows-portable-suite" / "portal"
    portal.mkdir()
    (portal / "windows-portable-suite.log").write_text("27-12-2026 14:00:00 INFO Windows Portable Suite 11.9.0 started.\n")
    (portal / "crash-12.log").write_text("27-12-2026 14:00:00 INFO not ours to read\n")
    assert [r.name for r in sources.AppLogs(apps.home, apps.memory).poll(NOW)] == ["Windows Portable Suite"]


# --- The emulators --------------------------------------------------------------------------------------------------

def emulator_log(home, folder, log, text):
    path = home / "windows-portable-suite" / f"windows-portable-{folder}" / "emulator" / log
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize(("folder", "log", "text", "name", "fatal"), [
    ("rpcs3", "log/RPCS3.log", "RPCS3 v0.0.41\n·W 0:00:01 warm\n·E 0:00:02 {PPU} no shader 12\n·F 0:00:03 Verification failed\n",
     "RPCS3", True),
    ("vita3k", "portable/vita3k.log", "Vita3K v0.2.1\n[14:00:01.123] |W| [a]: b\n[14:00:02.123] |E| [load]: no file\n", "Vita3K", False),
    ("shadps4", "user/log/shad_log.txt", "start\n[Kernel] <Info> a\n[Kernel] <Error> module.cpp: no\n[Debug] <Critical> x.cpp: gone\n",
     "shadPS4", True),
    ("xenia", "xenia.log", "i> F8000 a\nw> F8000 b\n!> F8000 no such title\n", "Xenia", False),
    ("pcsx2", "logs/emulog.txt", "PCSX2 v2.8.2\n[ 1.2] Opening\n[ 1.3] Failed to open the disc\n", "PCSX2", False)])
def test_what_an_emulator_says_went_wrong(tmp_path, folder, log, text, name, fatal):
    emulator_log(tmp_path, folder, log, text)
    memory = {}
    first, *found = sources.EmulatorLogs(tmp_path, memory).poll(NOW)
    assert first.level == INFO and "runs" in first.text and {r.name for r in [first, *found]} == {name}
    assert [r.level for r in found] == [WARNING, ERROR][:1 + fatal]
    assert (found[-1].finding == "The emulator stopped by itself") is fatal
    assert sources.EmulatorLogs(tmp_path, memory).poll(NOW + 10) == []


def test_an_emulator_that_repeats_itself_does_not_flood(tmp_path):
    path = emulator_log(tmp_path, "xenia", "xenia.log", "i> start\n" + "".join(f"!> draw {n} failed\n" for n in range(5000)))
    reader = sources.EmulatorLogs(tmp_path, {})
    assert len(reader.poll(NOW)) == 2                                   # the start, and one line for all of them
    with path.open("a") as out:
        out.write("!> draw 9 failed\n!> another thing\n!> half a li")
    assert [r.text for r in reader.poll(NOW)] == ["!> another thing"]
    path.write_text("i> second run\n!> draw 1 failed\n")
    assert [r.text for r in reader.poll(NOW)] == ["Xenia runs and writes a new log.", "!> draw 1 failed"]


# --- Windows --------------------------------------------------------------------------------------------------------

def event(provider, number, level, data, channel="System", row=7):
    values = "".join(f"<Data Name='{k}'>{v}</Data>" if not k.isdigit() else f"<Data>{v}</Data>" for k, v in data)
    return (f"<Event xmlns='http://schemas.microsoft.com/win/2004/08/events/event'><System><Provider Name='{provider}' "
            f"Guid='{{a0}}'/><EventID>{number}</EventID><Version>0</Version><Level>{level}</Level>"
            f"<TimeCreated SystemTime='2026-12-26T19:06:48.8919515Z'/><EventRecordID>{row}</EventRecordID>"
            f"<Channel>{channel}</Channel><Computer>ALLY</Computer></System><EventData>{values}</EventData></Event>")


def test_a_crash_of_a_program_names_the_file(tmp_path):
    record, place = events.parse(event("Application Error", 1000, 2, [("AppName", "python.exe"), ("AppVersion", "3.15"),
                                 ("AppTimeStamp", "6b"), ("ModuleName", "QtCore.pyd")], "Application", 2270), "Faulting\r\n name")
    assert (record.name, record.finding, record.level) == ("python.exe", "Crashed in QtCore.pyd", ERROR)
    assert record.text == "Application Error 1000: Faulting name" and place == ("Application", 2270)
    assert datetime.fromtimestamp(record.time).minute == 6 and record.source == "system"


@pytest.mark.parametrize(("provider", "number", "data", "name", "finding", "level"), [
    ("Microsoft-Windows-Kernel-Power", 41, [("BugcheckCode", "0")], "Windows", "Stopped without a normal shutdown", CRITICAL),
    ("Microsoft-Windows-Kernel-Power", 41, [("BugcheckCode", "278"), ("PowerButtonTimestamp", "0")], "Windows",
     "Stopped without a normal shutdown after a blue screen", CRITICAL),
    ("Microsoft-Windows-Kernel-Power", 41, [("BugcheckCode", "0"), ("PowerButtonTimestamp", "134113")], "Windows",
     "Stopped without a normal shutdown: the power button was held", CRITICAL),
    ("Microsoft-Windows-WER-SystemErrorReporting", 1001, [("param1", "0x00000116 (0xffff, 0x0)")], "GPU driver",
     "Blue screen 0x116: the GPU did not recover from a timeout", CRITICAL),
    ("Microsoft-Windows-WindowsUpdateClient", 20, [("errorCode", "0x80073d02")], "Windows Update",
     "An update was not installed", WARNING),
    ("Application Hang", 1002, [("0", "SOTTR.exe"), ("1", "1.0")], "SOTTR.exe", "Stopped responding and was closed", ERROR),
    ("Display", 4101, [("0", "amduw23g")], "GPU driver", "GPU timeout, the driver recovered", ERROR),
    ("Application Popup", 26, [("Caption", "game.exe - System Error"), ("Message", "because D3DCOMPILER_43.dll was not found")],
     "game.exe", "Missing DLL: D3DCOMPILER_43.dll", ERROR),
    ("Application Popup", 26, [("Caption", "Windows - Virtual Memory Minimum Too Low"), ("Message", "Your system is low")],
     "Application Popup", "", INFO),
    ("Microsoft-Windows-StorPort", 549, [("SerialNumber", "S1"), ("SenseKey", "3")], "Drive", "The drive reported an error", ERROR),
    ("Microsoft-Windows-StorPort", 549, [("SerialNumber", "S1"), ("SenseKey", "5")], "Drive", "", INFO),
    ("Service Control Manager", 7031, [("param1", "Windows-Audio"), ("0", "Audiosrv\0".encode("utf-16-le").hex())], "Windows-Audio",
     "The service stopped by itself", ERROR),
    ("Service Control Manager", 7023, [("param1", "Maps"), ("0", "MapsBroker\0".encode("utf-16-le").hex())],
     "Service Control Manager", "", INFO),
    ("HidBth", 2, [("0", "x")], "Devices", "A Bluetooth device dropped out", WARNING),
    ("Microsoft-Windows-Resource-Exhaustion-Detector", 2004, [("SystemCommitLimit", "9")], "Windows", "The memory is almost full", WARNING),
    ("Microsoft-Windows-NetworkProfile", 10001, [("Name", "Home"), ("Description", "Network")], "Network", "", INFO),
    ("Microsoft-Windows-NetworkProfile", 10000, [("Name", "Busy..."), ("Description", "Busy...")], "NetworkProfile", "", INFO),
    ("User32", 1074, [("param1", "shutdown.exe")], "User32", "", INFO)])
def test_the_events_with_a_finding(provider, number, data, name, finding, level):
    record, _place = events.parse(event(provider, number, 4, data))
    assert (record.name, record.finding, record.level) == (name, finding, level)


def test_a_network_that_was_gone_counts_only_while_awake(monkeypatch):
    monkeypatch.setattr(events.Events, "_open", lambda _self: None)

    def told(*lines):
        """What each (second, provider and number) gives as a finding, in a recorder of its own."""
        found = [Record(1000.0 + at, WARNING if what.startswith("HidBth") else INFO, "system",
                        "Network" if "Profile" in what else "x", f"{what}: text", "dropped" if what.startswith("HidBth") else "")
                 for at, what in lines]
        return [r.text for r in events.Events({}, True, 4)._pauses(found) if r.finding]
    gone, back, asleep, awake = "NetworkProfile 10001", "NetworkProfile 10000", "Kernel-Power 42", "Kernel-Power 107"
    assert told((0, gone), (12, back)) == ["The network is back after 12 seconds."]
    assert told((0, asleep), (0.1, gone), (900, awake), (905, back)) == []
    assert told((0, gone), (0.5, asleep), (900, awake), (905, back)) == []          # the network can be first
    assert told((0, gone), (9000, back)) == [] and told((0, back)) == []
    assert told((0, asleep), (300, awake), (500, gone), (503, back)) == ["The network is back after 3 seconds."]
    assert told((500, "HidBth 2")) == ["HidBth 2: text"] and told((500, asleep), (501, "HidBth 2")) == []


def test_what_is_no_event_is_left_out():
    assert events.parse("") is None and events.parse("<Event/>") is None


def test_the_question_for_windows_is_whole():
    import xml.etree.ElementTree as ElementTree
    asked = events.query(["System", 'A "log" & more'], NOW, full=False)
    selects = ElementTree.fromstring(asked).findall(".//Select")
    assert [s.get("Path") for s in selects] == ["System", 'A "log" & more'] and "Level=3" in selects[0].text
    assert "Level" not in events.query(["System"], NOW, full=True) and events.LEFT_OUT.search("Windows PowerShell")


def test_the_same_event_does_not_come_twice_after_a_restart(monkeypatch):
    monkeypatch.setattr(events, "FIRST", 1e10)
    monkeypatch.setattr(events.Events, "_open", lambda _self: None)
    memory = {}
    first = events.Events(memory, True, 4)
    first.since = first.newest = 100.0
    one = events.parse(event("User32", 1074, 4, []))
    assert first._new(*one)
    second = events.Events(memory, True, 400)                   # stopped in the middle: "events" does not know it yet
    assert memory["events"] == 0 and not second._new(*one) and second._new(one[0], ("System", 8))
    cleared = events.parse(event("User32", 1074, 4, [], row=1).replace("2026-12-26", "2026-12-27"))
    assert events.Events(memory, True, 400)._new(*cleared)      # a cleared log counts from 1 again


def test_a_crash_report_counts_once_and_has_its_own_time(tmp_path):
    memory, time = {}, datetime(2026, 12, 21, 16, 42, 10).timestamp()
    for part, name in (("ReportQueue", "Kernel_1a8_e6_0"), ("ReportArchive", "Kernel_141_65_0_cab_1"),
                       ("ReportArchive", "AppCrash_x.exe_1")):
        place = tmp_path / part / name
        place.mkdir(parents=True)
        os.utime(place, (time, time))
    found = sources.CrashReports(tmp_path, memory).poll(NOW)
    assert {r.finding for r in found} == {"Black screen, Windows report 0x1A8", "GPU timeout, Windows report 0x141"}
    assert all(abs(r.time - time) < 1 and r.name == "GPU driver" and r.level == ERROR for r in found)
    assert sources.CrashReports(tmp_path, memory).poll(NOW) == []
    assert findings.of_code(0xEF, False).text == "Windows report 0xEF"


# --- The rest -------------------------------------------------------------------------------------------------------

def test_a_connection_is_a_line_when_it_opens_and_when_it_is_gone():
    now = {(7, "1.2.3.4", 443)}
    source = sources.Network(lambda: set(now), lambda: {7: "chrome.exe"})
    assert [r.text for r in source.poll(NOW)] == ["chrome.exe connected to 1.2.3.4 port 443"]
    assert source.poll(NOW) == []
    now.clear()
    assert [r.text for r in source.poll(NOW)] == ["chrome.exe closed the connection to 1.2.3.4 port 443"]


def test_a_line_of_the_counters_has_every_column():
    chip = SimpleNamespace(read=lambda: (61, 58), gpu_load=lambda: 97, watts=lambda: 17, close=lambda: None)
    source = sources.Counters(lambda: chip, lambda: SimpleNamespace(read=lambda: 12), lambda: (82, False), lambda: 9000)
    line = source.line(NOW)
    assert line == "2026-12-27 14:46:00,12,61,97,58,17,9000,82,0"
    assert len(line.split(",")) == len(source.HEADER.split(","))
    bare = SimpleNamespace(read=lambda: (None, None), gpu_load=lambda: None, watts=lambda: None, close=lambda: None)
    none = sources.Counters(lambda: bare, lambda: SimpleNamespace(read=lambda: None), lambda: None, lambda: None)
    assert none.line(NOW) == "2026-12-27 14:46:00,,,,,,,,"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own answers")
def test_windows_answers():
    assert os.getpid() in sources.programs() and sources.used_memory() > 100
    assert all(len(row) == 3 for row in sources.tcp())
    found = sources.versions(sources.Path("none"))
    assert found["Windows"].count(".") == 1


# --- PowerShell -----------------------------------------------------------------------------------------------------

SHELL = ("<Event xmlns='http://schemas.microsoft.com/win/2004/08/events/event'><System><Provider Name='Microsoft-Windows-PowerShell'/>"
         "<EventID>{number}</EventID><Level>3</Level><TimeCreated SystemTime='2026-12-30T19:38:45.7757573Z'/><EventRecordID>7"
         "</EventRecordID><Channel>Microsoft-Windows-PowerShell/Operational</Channel></System><EventData><Data Name='ContextInfo'>"
         "        Hosttoepassing = powershell -Command $key = 'secret'\n        Scriptnaam = C:\\x\\do it.ps1\n        Opdrachtpad = \n"
         "</Data><Data Name='UserData'></Data><Data Name='Payload'>{payload}</Data></EventData></Event>")


def test_an_error_of_powershell_without_its_command():
    """The labels are in Windows' language, so none of them is read."""
    whole = SHELL.format(number=4100, payload="Foutbericht = Pad niet gevonden.\nVolledige id = PathNotFound,X\n")
    record, _place = events.parse(whole, "Hosttoepassing = powershell -Command $key = 'secret'")
    assert record.text == "PowerShell 4100: Pad niet gevonden. PathNotFound,X In C:\\x\\do it.ps1"
    assert record.level == WARNING and "secret" not in record.text
    harmless, _place = events.parse(SHELL.format(number=4100, payload="Foutbericht = Systeemfout.\n"))
    assert harmless.level == INFO
    assert events.parse(SHELL.format(number=4104, payload="a whole script")) is None


def test_of_powershell_only_the_errors_are_asked():
    asked = events.query(["System", events.SHELL], NOW, True)
    assert asked.count("EventID=4100") == 1 and asked.index("EventID=4100") > asked.index("PowerShell")
