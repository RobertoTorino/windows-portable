# SPDX-License-Identifier: GPL-3.0-or-later
"""An app's log file (applog.py): where it is, what a line looks like, an uncaught error in it, the tail, and a
folder that cannot be made."""

from __future__ import annotations

import logging
import sys

from bc250_core import applog


def test_the_file_and_its_lines(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    assert applog.log_file("bc250-x") == tmp_path / "data" / "bc250-x" / "bc250-x.log"
    path = applog.setup("bc250-test-app", tmp_path / "logs" / "app.log")
    assert path == tmp_path / "logs" / "app.log"
    assert applog.setup("bc250-test-app", tmp_path / "other.log") == tmp_path / "other.log"     # second: no change
    log = applog.logger("bc250-test-app")
    log.info("PCSX2 2.8.2 is installed.")
    log.error("Steam was not changed: no Steam")
    lines = path.read_text().splitlines()
    assert len(lines) == 2 and len(log.handlers) == 1
    assert lines[0].endswith(" Logwatch | INFO | Bc250 Test App | RESULT | PCSX2 2.8.2 is installed.")
    assert lines[1].split(" | ")[1] == "ERROR"
    assert lines[0][2] == "-" and lines[0][10] == " " and lines[0][19] == "."    # DD-MM-YYYY HH:MM:SS.mmm
    assert applog.tail(path) == "\n".join(lines) and applog.tail(path, 1) == lines[1]
    assert applog.tail(tmp_path / "none.log") == ""
    for handler in list(log.handlers):
        handler.close()
        log.removeHandler(handler)


def test_a_suites_app_logs_in_the_suites_folder(tmp_path, monkeypatch):
    """The Windows Portable Suite's apps name their suite: %LOCALAPPDATA%\\windows-portable-suite\\<app id>; an app
    that names none (the BC250 suite's) keeps ~/.local/share/<app id>, on Windows too."""
    from bc250_core import platform
    monkeypatch.setattr(platform, "WINDOWS", True)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    assert applog.log_file("windows-portable-test", "windows-portable-suite") == \
        tmp_path / "Local" / "windows-portable-suite" / "windows-portable-test" / "windows-portable-test.log"
    assert applog.log_file("bc250-sftp-tools") == tmp_path / "data" / "bc250-sftp-tools" / "bc250-sftp-tools.log"
    path = applog.setup("windows-portable-test-log", suite="windows-portable-suite")
    assert path.parent == tmp_path / "Local" / "windows-portable-suite" / "windows-portable-test-log"
    log = applog.logger("windows-portable-test-log")
    log.info("Started.")
    assert path.read_text().endswith(" Logwatch | INFO | Test Log | RESULT | Started.\n")
    for handler in list(log.handlers):
        handler.close()
        log.removeHandler(handler)


def test_an_uncaught_error_is_logged(tmp_path, monkeypatch):
    reported = []
    monkeypatch.setattr(sys, "excepthook", lambda *args: reported.append(args[1]))
    path = applog.setup("bc250-test-crash", tmp_path / "crash.log")
    try:
        raise ValueError("boom")
    except ValueError as error:
        sys.excepthook(type(error), error, error.__traceback__)
    text = path.read_text()
    assert "| ERROR | " in text and "Uncaught error" in text and "ValueError: boom" in text
    assert [str(e) for e in reported] == ["boom"]                                 # Python's own report still comes
    log = applog.logger("bc250-test-crash")
    for handler in list(log.handlers):
        handler.close()
        log.removeHandler(handler)


def test_without_a_folder_the_log_goes_to_stderr(tmp_path, capsys):
    blocker = tmp_path / "file"
    blocker.write_text("")
    path = applog.setup("bc250-test-noroom", blocker / "app.log")              # a file where the folder would be
    log = applog.logger("bc250-test-noroom")
    assert isinstance(log.handlers[0], logging.StreamHandler) and not isinstance(log.handlers[0],
                                                                                 logging.FileHandler)
    log.info("still said")
    assert "still said" in capsys.readouterr().err and path == blocker / "app.log"
    log.handlers.clear()


def test_a_private_log_masks_the_users_folders(tmp_path, monkeypatch):
    """private=True (the Windows Portable Suite's apps, owner 29-10-2026): no user name in a line."""
    from pathlib import Path
    from bc250_core import platform
    home = Path(r"C:\Users\Someone") if platform.WINDOWS else Path("/home/someone")
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setenv("USERPROFILE", str(home))
    path = applog.setup("bc250-private-app", tmp_path / "app.log", private=True)
    log = applog.logger("bc250-private-app")
    log.info(f"Game folder added: {home / 'Games'} (2 game(s)).")
    line = path.read_text(encoding="utf-8").splitlines()[0]
    assert str(home) not in line and ("%USERPROFILE%" if platform.WINDOWS else "~") in line
    for handler in list(log.handlers):
        handler.close()
        log.removeHandler(handler)


def _closed(app_id):
    log = applog.logger(app_id)
    for handler in list(log.handlers):
        handler.close()
        log.removeHandler(handler)


def test_the_kinds_and_what_is_said_once(tmp_path, monkeypatch):
    monkeypatch.setattr(applog, "_app", "")
    monkeypatch.setattr(applog, "_told", set())
    applog.action("nobody's log yet")                                           # no app: nothing is written
    path = applog.setup("windows-portable-kinds", tmp_path / "kinds.log")
    applog.action("Play: Ico")
    applog.change("Wallpaper: off")
    applog.result("It did not start.", logging.ERROR)
    applog.once("A sensor does not answer.")
    applog.once("A sensor does not answer.")
    applog.unreadable(tmp_path / "gone.json", FileNotFoundError(2, "gone"))     # not there: no news
    applog.unreadable("games.json", ValueError("damaged"))
    assert [line.split(" | ", 1)[1] for line in path.read_text().splitlines()] == [
        "INFO | Kinds | ACTION | Play: Ico", "INFO | Kinds | CHANGE | Wallpaper: off",
        "ERROR | Kinds | RESULT | It did not start.", "WARNING | Kinds | RESULT | A sensor does not answer.",
        "WARNING | Kinds | RESULT | games.json could not be read: damaged."]
    _closed("windows-portable-kinds")


def test_the_first_line_of_an_app_is_its_start(monkeypatch):
    from bc250_core import appinfo
    monkeypatch.setattr(appinfo, "current", lambda: appinfo.AppInfo("windows-portable-x", "X Tools", "1.2.0"))
    line = applog._Line(False).format(logging.makeLogRecord({"name": "windows-portable-x", "msg": "X Tools 1.2.0 started."}))
    assert line.endswith(" | X Tools | START | X Tools 1.2.0 started.")
    line = applog._Line(False).format(logging.makeLogRecord({"name": "windows-portable-x", "msg": "PCSX2 2.8.2 started."}))
    assert " | RESULT | " in line


def test_an_error_that_repeats_is_counted(tmp_path):
    path = applog.setup("windows-portable-again", tmp_path / "again.log")
    log = applog.logger("windows-portable-again")
    for _ in range(50):
        log.error("The screen does not answer.")
    log.info("It answers.")
    lines = path.read_text().splitlines()
    assert len(lines) == 3 and "came 49 more times" in lines[1] and lines[2].endswith("It answers.")
    _closed("windows-portable-again")


def test_a_full_file_turns_over_and_one_that_is_open_elsewhere_grows_on(tmp_path):
    path = tmp_path / "full.log"
    handler = applog.LogFile(path, max_bytes=200)
    log = logging.getLogger("windows-portable-full")
    log.setLevel(logging.INFO)
    log.addHandler(handler)
    for number in range(12):
        log.info("line %d of a file that fills up", number)
    assert path.with_name("full.log.1").is_file() and "line 11" in path.read_text()
    if sys.platform == "win32":
        kept = path.with_name("full.log.1").read_text()
        with path.open("rb"):                                                   # as Game Loader's helper has it open
            for number in range(12, 24):
                log.info("line %d of a file that fills up", number)
        assert "line 23" in path.read_text() and path.with_name("full.log.1").read_text() == kept
    _closed("windows-portable-full")


def test_an_error_in_a_thread_is_logged(tmp_path, monkeypatch):
    import threading
    monkeypatch.setattr(threading, "excepthook", lambda args: None)
    monkeypatch.setattr(sys, "excepthook", sys.excepthook)
    monkeypatch.setattr(sys, "unraisablehook", sys.unraisablehook)
    path = applog.setup("windows-portable-thread", tmp_path / "thread.log")
    thread = threading.Thread(target=lambda: 1 / 0, name="reader")
    thread.start()
    thread.join()
    text = path.read_text()
    assert "Uncaught error in reader" in text and "ZeroDivisionError" in text
    _closed("windows-portable-thread")


def test_a_crash_of_the_run_before_is_in_the_log(tmp_path, monkeypatch):
    """What faulthandler left in a crash file, and the file taken away; END is the last line of a normal run."""
    from bc250_core import appinfo
    monkeypatch.setattr(applog, "_app", "")
    monkeypatch.setattr(applog, "_watched", "")
    monkeypatch.setattr(applog, "_qt", lambda _log: None)
    monkeypatch.setattr(appinfo, "_current", appinfo.AppInfo("windows-portable-crash", "Crash Test", "1.0.0"))
    path = applog.setup("windows-portable-crash", tmp_path / "windows-portable-crash.log")
    (tmp_path / "crash-1.log").write_text("Windows fatal exception: access violation", encoding="utf-8")
    applog.begin()
    applog.end()
    text = path.read_text()
    assert "CRITICAL | Crash Test | RESULT | The app stopped by itself on" in text and "access violation" in text
    assert text.splitlines()[-1].endswith("END | Closed.") and not (tmp_path / "crash-1.log").exists()
    _closed("windows-portable-crash")
