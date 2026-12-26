<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Upscale Boost

Upscale Boost puts HelixSR, the DLSS-like upscaler for AMD graphics, in your games.

[HelixSR](https://github.com/lonewolf0622/HelixSR) runs NVIDIA's DLSS upscaling network on AMD graphics, and a game
talks to it as AMD FSR 3.1. Upscale Boost does this:

1. It gets the newest HelixSR 2.x release from GitHub and checks it against the SHA-256 that GitHub publishes.
2. It downloads what HelixSR's own setup pins, and checks each file. That is NVIDIA's DLSS DLL, Python with numpy
   and Microsoft's shader compiler.
3. It runs HelixSR's own builder on the handheld and keeps the result.
4. It puts HelixSR into a game in place of the game's FSR 3.1 DLL. It keeps the game's own file for **Go back**.

The app lists your Steam games and any folder you add. It sets HelixSR's `helixsr.ini`. With OptiScaler, HelixSR
also works in a game without FSR 3.1. Everything runs as your own user, without an administrator.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[Upscale Boost in the wiki](https://robertotorino.github.io/windows-portable/apps/upscale/) says how to install and use it.

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout):

```powershell
apps\upscale\run.ps1             # full screen
apps\upscale\run.ps1 --windowed  # in a window
```

The settings are in `%APPDATA%\windows-portable-suite\windows-portable-upscale.ini`. The rest is in
`%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\`:

- The log
- `payload\`, the built HelixSR
- `work\`, the downloaded releases
- `HelixSR\`, the builder's Python and shader compiler
- `deployments.json`, the list of games that HelixSR was put in

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). HelixSR is a separate project under its own license, downloaded from its
own release. What its builder makes from NVIDIA's DLSS DLL is NVIDIA's and stays on your device.
