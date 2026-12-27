# SPDX-License-Identifier: GPL-3.0-or-later
"""Entry point: python -m nexus_deps [--fix | --hourly] (run.ps1 starts it with the checkout's Windows venv).

--fix opens the window and offers Fix as soon as the check is done.
--hourly shows no window: the hourly check (hourly.py) that the shortcut in the Startup folder starts at sign-in. When
something needs the user, a notification says so, and a click opens the window, offering Fix when Fix can help."""

from __future__ import annotations

import argparse
import subprocess
import sys

from bc250_core import __version__ as CORE_VERSION, instance
from nexus_shared.checkout import checkout_stamp

from . import APP_NAME, CATALOG, CHECKOUT, INFO, INSTANCE, LOGO_PATH, ROOT, __version__
from .dependencies import DependencyCatalogError, load_apps, load_catalog, load_tools


def check():
    """One hourly check, off the GUI thread: the note to show, "" when all is well."""
    from .dependencies import DependencyCheckError, check_all
    from .fixes import reminder
    from .pins import read as read_pins
    from .system import read_sources
    from .upstreams import named_once, read as read_upstreams
    try:
        result = check_all(load_catalog(CATALOG), load_tools(CATALOG), load_apps(CATALOG), INFO.user_agent)
    except (DependencyCatalogError, DependencyCheckError, OSError):
        result = None
    return reminder(result, read_sources() + named_once(read_upstreams() + read_pins()))


def open_window(fix: bool) -> None:
    """The window, through run.ps1 as the Start-menu entry opens it; with --fix when the note offers a fix."""
    from nexus_shared.folders import powershell_env

    from .hourly import detached
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "run.ps1"),
                      *(["--fix"] if fix else [])], creationflags=detached(), stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=powershell_env())


def main() -> int:
    stamp = f"{__version__} {checkout_stamp(CHECKOUT)}".strip()    # never released: the commit says which code runs
    parser = argparse.ArgumentParser(prog="nexus_deps", description=f"{APP_NAME} {stamp}")
    parser.add_argument("--version", action="version", version=f"%(prog)s {stamp} (core {CORE_VERSION})")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fix", action="store_true", help="offer Fix as soon as the check is done")
    mode.add_argument("--hourly", action="store_true", help="no window: check once an hour and say what needs you "
                                                            "(the Startup folder's shortcut starts this)")
    args, qt_args = parser.parse_known_args()
    if args.hourly:
        from . import hourly
        return hourly.run(INSTANCE, APP_NAME, check, open_window, LOGO_PATH)

    from bc250_core.app import create_app, exec_app
    from bc250_core.nexus import NEXUS
    from PyQt6.QtWidgets import QMessageBox

    app = create_app(INFO, qt_args, theme=NEXUS)           # Nexus's design, not a suite's theme
    try:
        apps, dependencies, tools = load_apps(CATALOG), load_catalog(CATALOG), load_tools(CATALOG)
    except DependencyCatalogError as exc:
        QMessageBox.critical(None, APP_NAME, f"The catalog could not be read:\n\n{exc}")
        return 1
    if instance.already_running(INSTANCE):                 # a second launch brings the running window to the front
        return 0
    from .main_window import MainWindow
    window = MainWindow(dependencies, tools, apps, offer_fix=args.fix)
    window.show()
    server = instance.serve(INSTANCE, window)  # noqa: F841 (kept alive while the app runs)
    return exec_app(app)


if __name__ == "__main__":
    sys.exit(main())
