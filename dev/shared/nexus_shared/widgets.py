# SPDX-License-Identifier: GPL-3.0-or-later
"""ActionPill: an action as one of core's pills."""

from __future__ import annotations

from bc250_core.theme import GREY
from bc250_core.widgets import Pill
from PyQt6.QtWidgets import QMenu


class ActionPill(Pill):
    """An action as a pill, not a small button (owner, 16-11-2026): the action in large type, what it works on under
    it. It stands in for a QPushButton: text(), setText(), setMenu() (the menu opens under it on a click) and click(),
    which, as a button's, does nothing while the pill is off."""

    def __init__(self, text: str, caption: str, tooltip: str = "", colour: str = GREY):
        super().__init__(text, caption, tooltip, colour)
        self.menu: QMenu | None = None
        self.clicked.connect(self.open_menu)

    def text(self) -> str:
        return self.value.text()

    def setText(self, text: str) -> None:  # noqa: N802 (as QPushButton's)
        self.set_value(text, self.toolTip())

    def setMenu(self, menu: QMenu | None) -> None:  # noqa: N802 (as QPushButton's)
        self.menu = menu

    def open_menu(self) -> None:
        if self.menu is not None:
            self.menu.popup(self.mapToGlobal(self.rect().bottomLeft()))

    def click(self) -> None:
        if self.isEnabled():
            self.clicked.emit()


__all__ = ["ActionPill"]
