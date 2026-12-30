# SPDX-License-Identifier: GPL-3.0-or-later
"""The workflows of the suite: a checkout that stands still does not hold a run (a release of bc250-windows waited 58 minutes
for one, 28-12-2026)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

WORKFLOWS = sorted((Path(__file__).resolve().parents[2] / ".github" / "workflows").glob("*.yml"))


@pytest.mark.parametrize("path", [path for path in WORKFLOWS if "actions/checkout" in path.read_text(encoding="utf-8")],
                         ids=lambda path: path.name)
def test_a_workflow_tries_a_stalled_checkout_again(path):
    """git gives up on a connection that stands still, so actions/checkout can try again: three times, up to 20 seconds
    apart. All three fit in 3 minutes."""
    text = path.read_text(encoding="utf-8")
    top = re.search(r"^env:\n((?:  .*\n)+)", text, re.M)
    assert top, "no env: of the whole workflow"
    values = dict(re.findall(r'^  (\w+): "(\d+)"', top[1], re.M))
    assert int(values["GIT_HTTP_LOW_SPEED_LIMIT"]) > 0
    assert 0 < 3 * int(values["GIT_HTTP_LOW_SPEED_TIME"]) + 2 * 20 < 3 * 60


def test_there_are_workflows():
    assert {"ci.yml", "release.yml"} <= {path.name for path in WORKFLOWS}
