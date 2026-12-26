<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# HD Controller

HD Controller looks after your **DualSense** and **DualSense Edge** controllers on a Windows handheld:

- It shows the connection, the battery and the firmware
- It updates the firmware from the official update server, over a USB cable
- It tests the buttons, the sticks, the motors and the light bar
- It creates, edits and backs up the four profiles of the DualSense Edge

Windows' own driver keeps working. The app talks to the controller through hidapi and needs no administrator.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[HD Controller in the wiki](https://robertotorino.github.io/windows-portable/apps/hdcontrol/) says how to install and use it.

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout). The first line
adds the app's requirements to it, such as `hidapi`:

```powershell
.venv-windows\Scripts\python.exe -m pip install -r apps\hdcontrol\requirements.txt
apps\hdcontrol\run.ps1             # full screen
apps\hdcontrol\run.ps1 --windowed  # in a window
apps\hdcontrol\run.ps1 --info      # each controller's battery, firmware and profiles, as text
```

The settings are in `%APPDATA%\windows-portable-suite\windows-portable-hdcontrol.ini`. The log, the firmware files and
the profiles' backups are in `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcontrol\`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). Two files are ported from other projects:

- `updater.py`, the update protocol, from [dualsense-updater-rs](https://github.com/nchie/dualsense-updater-rs).
  MIT, Copyright 2026 nchie
- `profiles.py`, the layout and the writing of the Edge's profiles, from
  [dualsense-edge-profile-web-application](https://github.com/steffalon/dualsense-edge-profile-web-application).
  MIT, Copyright (c) 2023 steffalon

Both files say so in their header and keep the MIT notice below. The controllers' firmware is Sony's and is not part
of this app.

```
MIT License

Copyright 2026 nchie (dualsense-updater-rs)
Copyright (c) 2023 steffalon (dualsense-edge-profile-web-application)

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```
