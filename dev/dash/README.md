<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Nexus Dashboard

One door to the tools for working on the suite. The Development tab starts [Nexus Release Tool](../nrt),
[Nexus Dependencies](../deps), [Nexus Improvements](../improvements), [Nexus Installer Tests](../itests),
[Nexus Sound Lab](../sounds), [Nexus Text Check](../textcheck) and [Nexus Website](../website). It also opens the portal's and the apps' video tours and
the category icons. The Test local apps tab starts the portal, the apps and the wiki as they are in this checkout. A Nexus
app: it runs from the checkout it lives in and has no releases of its own.

## Start it

On Windows, from the repository's root, with the checkout's venv (`.venv-windows`):

| | PowerShell |
|---|---|
| Open it | `dev\dash\run.ps1` |
| Start-menu entry and Desktop shortcut | `powershell -ExecutionPolicy Bypass -File dev\dash\install.ps1` |

The installer takes `--no-desktop-shortcut`, `--uninstall` and `--uninstall --purge` (the settings too). Nothing is
copied: the entry starts the app of the checkout you installed it from.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
