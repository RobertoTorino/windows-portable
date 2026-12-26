# SPDX-License-Identifier: GPL-3.0-or-later
"""The dashboard's view: everything in it follows the window's height."""

from __future__ import annotations

from nexus_dashboard import bigview


def test_the_scale_follows_the_height_as_the_portals():
    assert bigview.scale_for(1080) == 1.0
    assert bigview.scale_for(800) == 0.8
    assert bigview.scale_for(500) == bigview.SMALLEST
