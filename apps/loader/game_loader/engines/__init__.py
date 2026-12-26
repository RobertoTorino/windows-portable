# SPDX-License-Identifier: GPL-3.0-or-later
"""The emulators' engines, in the order of the window's tabs. A new system is one class here (base.Engine)."""

from __future__ import annotations

from .base import Engine, EngineError, Game
from .pcsx2 import Pcsx2
from .ppsspp import Ppsspp
from .rpcs3 import Rpcs3
from .shadps4 import ShadPs4
from .vita3k import Vita3k
from .xenia import Xenia

ENGINES: tuple[type[Engine], ...] = (Pcsx2, Ppsspp, Rpcs3, ShadPs4, Vita3k, Xenia)


def make_all() -> list[Engine]:
    return [engine() for engine in ENGINES]


__all__ = ["ENGINES", "Engine", "EngineError", "Game", "Pcsx2", "Ppsspp", "Rpcs3", "ShadPs4", "Vita3k", "Xenia", "make_all"]
