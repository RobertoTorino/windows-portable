<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Game Loader

Plays your PS2, PSP, PS3, PS Vita and XBOX 360 games from one place. More systems follow.

Made for the handheld in your hands: full screen, the controller moves the amber focus, B goes back, View (⧉) exits
the app, and everything also works by touch. How to install and use it: [Game Loader in the wiki](https://robertotorino.github.io/windows-portable/apps/loader/).

## Start it from the checkout

From the repository's root, with the Windows venv (`.venv-windows`, see the root CLAUDE.md):

```powershell
apps\loader\run.ps1             # full screen
apps\loader\run.ps1 --windowed  # in a window
```

The log and the list of games are in `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
