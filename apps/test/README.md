<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Windows Portable Test

Windows Portable Test gets to know a **Windows handheld**, first the ASUS ROG XBOX Ally X. It shows:

- What Windows reports about the device
- How its network does, with a timed download over Wi-Fi and over a cable
- Every button, stick and trigger of its controller, as you press them

It only reads, and changes nothing on the device.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[Windows Portable Test in the wiki](https://robertotorino.github.io/windows-portable/apps/test/) says how to install and use it.

## Install it

Download `wp-test-v<x.y.z>.zip` and `SHA256SUMS` from the app's release. Then, in PowerShell, in that folder:

```powershell
(Get-FileHash wp-test-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-test-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-test-v<x.y.z>\install.ps1
```

Afterward the installer asks whether to remove the download. That is the zip, its `SHA256SUMS` and the unpacked
folder. Say yes, or the next download gets the name `SHA256SUMS (1)`.

It installs for your own user, not as administrator. The program goes in
`%LOCALAPPDATA%\windows-portable-suite\windows-portable-test\app`. You get a Start-menu entry in the Windows
Portable Suite folder and a Desktop shortcut. Python and Qt come with the program, so there is nothing else to
install. The program is not signed, so Windows may ask once whether to run it.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the log and the reports stay. |
| `--uninstall --purge` | Also remove the settings, the log and the reports |

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout):

```powershell
apps\test\run.ps1             # full screen
apps\test\run.ps1 --windowed  # in a window
```

The settings are in `%APPDATA%\windows-portable-suite\windows-portable-test.ini`. The log and the saved reports are
in `%LOCALAPPDATA%\windows-portable-suite\windows-portable-test\`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
