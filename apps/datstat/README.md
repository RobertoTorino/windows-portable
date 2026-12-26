<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# DatStation

DatStation brings PlayStation knowledge to your handheld. It has:

- A quiz against the clock, with your scores and trophies
- The history of every PlayStation console
- Every system software release
- The region codes, explained
- Sony's user guides
- The latest PlayStation news

It is the PlayStation knowledge part of the [DatStation](https://github.com/RobertoTorino/DatStation) app for
Android. The BC250 Bazzite Suite has the same app as Bazzite DatStation.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[DatStation in the wiki](https://robertotorino.github.io/windows-portable/apps/datstat/) says how to install and use it.

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout):

```powershell
apps\datstat\run.ps1             # full screen
apps\datstat\run.ps1 --windowed  # in a window
```

The settings are in `%APPDATA%\windows-portable-suite\windows-portable-datstat.ini`. The quiz scores and the log are in
`%LOCALAPPDATA%\windows-portable-suite\windows-portable-datstat\`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
