# SPDX-License-Identifier: GPL-3.0-or-later
"""The list in a pane (lists.py): rows with a symbol, the focus kept on its row, what an empty list shows."""

from __future__ import annotations

from bc250_core import glyphs
from bc250_core.lists import ListPane


def test_rows_marks_and_signals(qapp):
    pane = ListPane("Findings", "What went wrong.")
    pane.list.set_blank(glyphs.check)
    assert not pane.list.blank.isHidden()
    chosen = []
    pane.list.chosen.connect(chosen.append)
    pane.list.set_items([("a", "First"), ("b", "Second " * 60)], {"b": (glyphs.warn, "#e5484d")})
    pane.resize(500, 400)
    pane.show()
    qapp.processEvents()
    first, second = pane.list.pills.values()
    assert first.mark is None and second.mark is not None and second.text().startswith("Second")
    assert second.label.text().endswith("…") and second.width() <= 500
    second.activated.emit()
    assert chosen == ["b"] and pane.list.blank.isHidden()
    pane.list.set_items([])
    assert not pane.list.pills and not pane.list.blank.isHidden()
    pane.close()
