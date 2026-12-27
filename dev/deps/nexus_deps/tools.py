# SPDX-License-Identifier: GPL-3.0-or-later
"""The checkout's own tools as modules: what they know of the pins and the requirements is not written here again."""

from __future__ import annotations

import importlib.util
import sys
from functools import cache
from types import ModuleType

from . import CHECKOUT


@cache
def tool(name: str) -> ModuleType:
    """tools/<name>.py of the checkout."""
    spec = importlib.util.spec_from_file_location(f"nexus_deps_{name}", CHECKOUT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module                         # its dataclasses look themselves up there
    spec.loader.exec_module(module)
    return module
