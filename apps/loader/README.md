<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Game Loader

Plays your PS2, PSP, PS3, PS4, PS Vita and XBOX 360 games from one place.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[Game Loader in the wiki](https://robertotorino.github.io/windows-portable/apps/loader/) says how to install and use it.

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout):

```powershell
apps\loader\run.ps1             # full screen
apps\loader\run.ps1 --windowed  # in a window
```

The log and the list of games are in `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
