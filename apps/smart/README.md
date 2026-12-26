<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Smart Screen

Your handheld's live values on a Turzx USB screen, such as the Turing Smart Screen 3.5 inch, in your look.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[Smart Screen in the wiki](https://robertotorino.github.io/windows-portable/apps/smart/) says how to install and use it.

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout):

```powershell
apps\smart\run.ps1             # full screen
apps\smart\run.ps1 --windowed  # in a window
```

The settings are in `%APPDATA%\windows-portable-suite\windows-portable-smart.ini`. The log is in `%LOCALAPPDATA%\windows-portable-suite\windows-portable-smart\`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
