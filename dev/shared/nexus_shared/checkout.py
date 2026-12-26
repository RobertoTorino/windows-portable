# SPDX-License-Identifier: GPL-3.0-or-later
"""The checkout a Nexus app runs from: its last commit and that commit's time, which the app's header shows beside its
version, so it says which code runs."""

from __future__ import annotations

import datetime
import os
import subprocess
from pathlib import Path

from bc250_core.theme import muted

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)     # a background command shows no console window


def amsterdam_now(now: datetime.datetime | None = None) -> datetime.datetime:
    """Europe/Amsterdam time without a tz database: CET, CEST from the last Sunday of March to the last Sunday of
    October, switching at 01:00 UTC."""
    utc = (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(datetime.timezone.utc)

    def last_sunday(month: int) -> datetime.datetime:
        day = datetime.datetime(utc.year, month, 31, 1, tzinfo=datetime.timezone.utc)
        return day - datetime.timedelta(days=(day.weekday() + 1) % 7)

    summer = last_sunday(3) <= utc < last_sunday(10)
    return (utc + datetime.timedelta(hours=2 if summer else 1)).replace(tzinfo=None)


def checkout_commit(root: Path) -> tuple[str, str]:
    """The checkout's last commit, short, and its time in Amsterdam ("c109b51", "15-10-2026 03:46"); ("", "")
    outside a git checkout."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%h %ct"], cwd=root, capture_output=True, text=True,
                             env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}, creationflags=NO_WINDOW).stdout.split()
    except OSError:
        return "", ""
    if len(out) != 2 or not out[1].isdigit():
        return "", ""
    when = amsterdam_now(datetime.datetime.fromtimestamp(int(out[1]), datetime.timezone.utc))
    return out[0], f"{when:%d-%m-%Y %H:%M}"


def checkout_stamp(root: Path) -> str:
    """The checkout's last commit and its time in Amsterdam ("c109b51 · 15-10-2026 03:46"), what a development app's
    header shows in place of a version; "" outside a git checkout."""
    commit, when = checkout_commit(root)
    return f"{commit} · {when}" if commit else ""


def header(logo: Path, name: str, version: str, root: Path):
    """A Nexus app's AppHeader (core's widgets): its name and version, and the checkout's stamp behind them."""
    from bc250_core.widgets import AppHeader, current_theme
    found = AppHeader(logo, name, version)
    stamp = checkout_stamp(root)
    if stamp:
        found.title.setText(f"{found.title.text()}<span style='color:{muted(current_theme())}; font-size:14px;'>"
                            f" · {stamp}</span>")
    return found


__all__ = ["amsterdam_now", "checkout_commit", "checkout_stamp", "header"]
