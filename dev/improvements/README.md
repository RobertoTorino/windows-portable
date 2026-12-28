<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Nexus Improvements

Nexus Improvements keeps the issues of every app of the suite: what is open, what is done, and what another suite
still needs from this one. It is a development app. It runs from the checkout it lives in and has no releases of its
own. Start it from [Nexus Dashboard](../dash), or with these commands:

| | PowerShell |
|---|---|
| Open it | `dev\improvements\run.ps1` |
| Start-menu entry and Desktop shortcut | `powershell -ExecutionPolicy Bypass -File dev\improvements\install.ps1` |

The installer takes `--no-desktop-shortcut`, `--uninstall` and `--uninstall --purge` (the settings too). It copies
nothing. The entry starts the app of the checkout you installed it from.

## The issues

Every change is saved at once, in `issues.json`. The file is in git, so each computer with the checkout has the same
issues. [The wiki](https://robertotorino.github.io/windows-portable/development/dashboard/#improvements) says how the
window works and what the file holds.

## To copy

An improvement that another suite can use goes under **To copy**. The note names the suites that need it and the files
to copy.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
