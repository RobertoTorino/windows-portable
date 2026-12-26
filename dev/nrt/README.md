<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Nexus Release Tool

The release front end of the suite. It writes the versions, the CHANGELOG entries, the pins and the portal's bump of a
release, and takes you through its steps: commit, push, CI, the release on GitHub, the device test and Publish. It commits
and pushes when you press the step. The release starts by itself when CI passes while the window is open. It edits the checkout it lives in and has no releases of its
own.

## Start it

On Windows, from the repository's root, with the checkout's venv (`.venv-windows`):

| | PowerShell |
|---|---|
| Open it | `dev\nrt\run.ps1` |
| The overview in the terminal | `dev\nrt\run.ps1 --list` |
| Start-menu entry and Desktop shortcut | `powershell -ExecutionPolicy Bypass -File dev\nrt\install.ps1` |

The installer takes `--no-desktop-shortcut`, `--uninstall` and `--uninstall --purge` (the settings too). Nothing is
copied: the entry starts the app of the checkout you installed it from.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
