<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Nexus Dependencies

Nexus Dependencies shows what the suite needs on this PC, what is missing and what has a newer version. It is a
development app. It runs from the checkout it lives in and has no releases of its own. Start it from
[Nexus Dashboard](../dash), or with these commands:

| | PowerShell |
|---|---|
| Open it | `dev\deps\run.ps1` |
| Open it and offer Fix | `dev\deps\run.ps1 --fix` |
| Start-menu entry, Desktop shortcut and hourly check | `powershell -ExecutionPolicy Bypass -File dev\deps\install.ps1` |

The installer takes `--no-desktop-shortcut`, `--uninstall` and `--uninstall --purge` (the settings too). It copies
nothing. The hourly check starts when you sign in. It shows a notification when something needs you.

## What it checks

| Group | What | Where the versions come from |
|---|---|---|
| This PC | The programs winget updates for the suite, Rust and the checkout's Python venv | winget, rustup and pip |
| Emulators | The six builds Game Loader installs | GitHub |
| Pins | The HD Camera firmware, HelixSR and Remote Play's FFmpeg | GitHub |
| Python packages | What the portal and the apps require, with known vulnerabilities | PyPI and OSV.dev |
| Programs | What the apps start, such as PowerShell and tar | This PC |

## The symbols

A check is in order. An orange arrow is a newer version. A red warning is missing, broken or vulnerable. A line is not
here, and nothing needs it. The **i** on a row has all the words.

- The **tools** symbol fixes what is missing and updates this PC. It first asks, with every command it runs.
- The **arrow** button on a row updates that row alone.
- The **pin** button puts a newer version into this checkout, with `tools/move_pin.py` or `tools/move_requirement.py`.
  Fix never does this. Try the new version on the device before you release the app.

## The catalog

`nexus_deps/catalogs/windows-portable.toml` describes the packages and the programs. The apps come from
`portal/apps.toml` and the package versions from the `requirements.txt` files, so a new app needs no entry. Add an entry
for a program that an app starts, and a description for a new package.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
