# SPDX-License-Identifier: GPL-3.0-or-later
"""A comparison as one web page, which needs no other file. It has no name of you or of the handheld's user."""

from __future__ import annotations

import statistics
from datetime import datetime
from html import escape

from bc250_core.portable import BACKGROUND, EDGE, TEXT

from . import APP_NAME
from .handheld import NONE, SCREEN, UPDATE
from .history import Series, differences, number

# The colors and the font of the window (DESIGN.md)
STYLE = (f"body{{font-family:Inter,sans-serif;background:{BACKGROUND};color:{TEXT};max-width:900px;margin:2em auto;padding:0 1em}}"
         "table{border-collapse:collapse;margin:1em 0}"
         f"td,th{{border-bottom:1px solid {EDGE};padding:.4em 1em;text-align:left}}")
VALUES = ("Chip power", "GPU load", "GPU temp", "CPU load", "CPU temp", "RAM")


def when(series: Series) -> str:
    return datetime.fromtimestamp(series.started).strftime("%d-%m-%Y %H:%M")


def spread(values: list[float], name: str = "avg") -> str:
    if not values:
        return NONE
    return f"{number(statistics.fmean(values), name)} ({number(min(values), name)} to {number(max(values), name)})"


def verdict(found: tuple[float, bool] | None) -> str:
    """The difference, only when the runs of the two do not overlap."""
    if found is None:
        return ""
    return f"{found[0]:+.1f} %" if found[1] else "≈"


def ran_on(first: Series, second: Series) -> list[tuple[str, str, str]]:
    """What the two ran with: the name, and the value of each."""
    return [(name, first.handheld.get(name, NONE), second.handheld.get(name, NONE)) for name in first.handheld
            if name not in (SCREEN, UPDATE)]


def drawn(series: Series) -> str:
    """What a game was drawn in. A test with a score has settings of its own."""
    return "" if series.scored else "1920 x 1080, High. "


def page(first: Series, second: Series) -> str:
    from . import measures
    apart = differences(first, second)
    pair = (first, second)

    def line(name: str, cells: list[str], more: str = "") -> str:
        return f"<tr><th>{escape(name)}</th>" + "".join(f"<td>{escape(cell)}</td>" for cell in cells) + f"<td>{escape(more)}</td></tr>"
    numbers = "".join(line(word, [spread(series.numbers(name), name) for series in pair], verdict(apart.get(name)))
                      for name, word in first.names.items())
    values = "".join(line(name, [measures.text({name: value} if (value := series.value(name)) is not None else {}, name)
                                 for series in pair]) for name in VALUES)
    handhelds = "".join(line(name, list(both)) for name, *both in ran_on(first, second))
    heads = "".join(f"<th>{when(series)}<br>{escape(series.label)}</th>" for series in pair)
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>{escape(first.game)}</title>'
            f"<style>{STYLE}</style></head><body><h1>{escape(first.game)}</h1><p>{drawn(first)}Each number is the "
            f"average of the runs that count, with the worst and the best run after it. ≈ means that the runs overlap, so the difference "
            f"can be chance.</p><table><tr><th></th>{heads}<th>Difference</th></tr>{numbers}{values}{handhelds}</table>"
            f"<p>Made with {escape(APP_NAME)} of the Windows Portable Suite.</p></body></html>\n")
