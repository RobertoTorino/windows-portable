# SPDX-License-Identifier: GPL-3.0-or-later
"""What the Nexus apps in dev/ share beside core (Nexus Release Tool and Nexus Dashboard). Core is bundled in every
app of the suite, so a change to it asks for a release of each. What only the development apps need is here instead,
and never part of a release. Their run scripts put dev/shared on the path after core."""

__version__ = "0.1.0"

SUITE = "windows-portable-suite"        # the suite's folders: %LOCALAPPDATA%\<SUITE> and %APPDATA%\<SUITE>

__all__ = ["SUITE", "__version__"]
