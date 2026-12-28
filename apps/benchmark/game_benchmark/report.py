# SPDX-License-Identifier: GPL-3.0-or-later
"""A comparison as one web page, which needs no other file. It has no name of you or of the handheld's user."""

from __future__ import annotations

from datetime import datetime
from html import escape

from bc250_core.portable import BACKGROUND, EDGE, TEXT

from . import APP_NAME
from .handheld import NONE, SCREEN, UPDATE
from .history import NUMBERS, Series, differences

# The colors and the font of the window (DESIGN.md)
STYLE = (f"body{{font-family:Inter,sans-serif;background:{BACKGROUND};color:{TEXT};max-width:900px;margin:2em auto;padding:0 1em}}"
         "table{border-collapse:collapse;margin:1em 0}"
         f"td,th{{border-bottom:1px solid {EDGE};padding:.4em 1em;text-align:left}}")
VALUES = ("Chip power", "GPU load", "GPU temp", "CPU load", "CPU temp", "RAM")


def when(series: Series) -> str:
    return datetime.fromtimestamp(series.started).strftime("%d-%m-%Y %H:%M")


def spread(values: list[float]) -> str:
    if not values:
        return NONE
    middle = sorted(values)
    median = (middle[(len(middle) - 1) // 2] + middle[len(middle) // 2]) / 2
    digits = 2 if median < 10 else 1
    return f"{median:.{digits}f} ({middle[0]:.{digits}f} to {middle[-1]:.{digits}f})"


def verdict(found: tuple[float, bool] | None) -> str:
    """The difference, only when the runs of the two do not overlap."""
    if found is None:
        return ""
    return f"{found[0]:+.1f} %" if found[1] else "≈"


def page(first: Series, second: Series) -> str:
    from . import measures
    apart = differences(first, second)
    pair = (first, second)

    def line(name: str, cells: list[str], more: str = "") -> str:
        return f"<tr><th>{escape(name)}</th>" + "".join(f"<td>{escape(cell)}</td>" for cell in cells) + f"<td>{escape(more)}</td></tr>"
    numbers = "".join(line(word, [spread(series.numbers(name)) for series in pair], verdict(apart.get(name)))
                      for name, word in NUMBERS.items())
    values = "".join(line(name, [measures.text({name: value} if (value := series.value(name)) is not None else {}, name)
                                 for series in pair]) for name in VALUES)
    names = [name for name in first.handheld if name not in (SCREEN, UPDATE)]
    ran_on = "".join(line(name, [series.handheld.get(name, NONE) for series in pair]) for name in names)
    heads = "".join(f"<th>{when(series)}<br>{escape(series.label)}</th>" for series in pair)
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>{escape(first.game)}</title>'
            f"<style>{STYLE}</style></head><body><h1>{escape(first.game)}</h1><p>1920 x 1080, High. Each number is the "
            f"median of the runs, with the worst and the best run after it. ≈ means that the runs overlap, so the difference "
            f"can be chance.</p><table><tr><th></th>{heads}<th>Difference</th></tr>{numbers}{values}{ran_on}</table>"
            f"<p>Made with {escape(APP_NAME)} of the Windows Portable Suite.</p></body></html>\n")
