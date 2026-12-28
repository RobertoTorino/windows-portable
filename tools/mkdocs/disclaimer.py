# SPDX-License-Identifier: GPL-3.0-or-later
"""MkDocs hook: the disclaimer of the wiki, the README and the website, one text for all three.

It sets config.extra.disclaimer, which a template shows with {{ config.extra.disclaimer }} (the footer of each
home page), and puts the text in place of a line that is only MARKER in a page's Markdown (the Nexus home page's
Disclaimer section)."""

from __future__ import annotations

DISCLAIMER = (
    "The Windows Portable Suite is an independent community project, not affiliated with or endorsed by ASUS, "
    "AMD, Sony, Microsoft, NVIDIA, Valve, or the makers of the emulators and the other programs the apps work "
    "with. ROG, ROG Ally and Armoury Crate are ASUS's; PlayStation, PS4, PS5, PS3, PS2, PSP, PS Vita, PSN, "
    "DualSense and Remote Play are Sony's; XBOX, XBOX 360, XBOX Cloud Gaming, Game Pass and Windows are "
    "Microsoft's; NVIDIA and DLSS are NVIDIA's; Steam, Steam Deck and Big Picture are Valve's; the names of the "
    "emulators (shadPS4, RPCS3, PPSSPP, PCSX2, Vita3K, Xenia), of the games (Shadow of the Tomb Raider, "
    "Cyberpunk 2077, Far Cry 6) and of HelixSR, GOG and Ubisoft Connect belong to their owners. The suite "
    "uses them only to say what its apps work with. All other product and company names belong to their owners."
)
MARKER = "<!-- disclaimer -->"


def on_config(config):
    config.extra["disclaimer"] = DISCLAIMER
    return config


def on_page_markdown(markdown, page, config, files):
    return "\n".join(DISCLAIMER if line.strip() == MARKER else line for line in markdown.split("\n"))
