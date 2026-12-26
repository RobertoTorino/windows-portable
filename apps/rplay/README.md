<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: AGPL-3.0-or-later](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue)](LICENSE)

# Remote Play

Remote Play plays your PS4 and PS5 on the handheld, over your home network. It finds them, wakes them and streams
them full screen. The handheld's controls are the console's controller. It is the BC250 Bazzite Suite's Console
Link, made for the handheld.

It is made for a handheld. It runs full screen, and everything also works by touch. The controller moves the amber
focus, **B** goes back and **⧉** (View) exits the app.

[Remote Play in the wiki](https://robertotorino.github.io/windows-portable/apps/rplay/) says how to install and use it.

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../../README.md#run-it-from-the-checkout):

```powershell
apps\rplay\run.ps1             # full screen
apps\rplay\run.ps1 --windowed  # in a window
```

The settings are in `%APPDATA%\windows-portable-suite\windows-portable-rplay.ini`. The log, the registered
consoles (`consoles.json`), the history and the streams' statistics are in
`%LOCALAPPDATA%\windows-portable-suite\windows-portable-rplay\`.

## The native core and SDL3, for the stream

The stream needs two parts. The app's native core (`native/`) is Console Link's in Rust, with FFmpeg linked in for
the video. SDL3 reads the controllers. Searching, registering and the test session work without them.

A release brings both. For the checkout, run this once, in Git Bash at the repository's root:

```bash
winget install MSYS2.MSYS2 Rustlang.Rustup                          # MSYS2 in C:\msys64, and rustup
.venv-windows/Scripts/python.exe -m pip install "maturin>=1.5,<2"
PATH="$PWD/.venv-windows/Scripts:$PATH" bash tools/build_native.sh rplay --setup
.venv-windows/Scripts/python.exe tools/build_release.py --binaries rplay   # SDL3.dll
```

The script does this:

1. `--setup` installs MSYS2's MINGW64 compiler, make, pkg-config and nasm. It also installs Rust's
   `stable-x86_64-pc-windows-gnu` toolchain, which uses the C runtime of MINGW64.
2. It builds FFmpeg once from its pinned sources with `native/ffmpeg/build.sh`, into
   `%LOCALAPPDATA%\windows-portable-suite\build\`.
3. It builds the module with maturin and installs its wheel in the venv.

Run it again after a change to `native/`, without `--setup`.

## License

AGPL-3.0, see [LICENSE](LICENSE). The app's own files are AGPL-3.0-or-later.

The protocol code is ported from [chiaki-ng](https://github.com/streetpea/chiaki-ng), through the BC250 Bazzite
Suite's Console Link. chiaki-ng is AGPL-3.0-only with an OpenSSL exception, and the ported files keep that license.
They are marked `SPDX-License-Identifier: AGPL-3.0-only`. They were modified from chiaki-ng's code, and ported to
Python and Rust from 12-10-2026 on. The code and the tests call chiaki-ng "the reference".

The native core links [FFmpeg](https://ffmpeg.org) statically. It is LGPL-2.1-or-later, see
[native/ffmpeg/COPYING.LGPLv2.1](native/ffmpeg/COPYING.LGPLv2.1), and `native/ffmpeg/build.sh` builds it from its
own sources. The release brings [SDL](https://libsdl.org) 3 (Zlib), pinned in `binaries.toml`.
