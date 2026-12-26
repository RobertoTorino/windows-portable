<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)


# Nexus Text Check

Nexus Text Check shows what the suite's text check finds. It runs `tools/text_check.py` on the whole suite, or on a file
or folder you choose. It lists the files worst first, with their problems per check. Select a file to see each problem
with its line and a suggestion. It is a development app. It runs from the checkout it lives in and has no releases of
its own. Start it from [Nexus Dashboard](../dash), or with these commands:

| | PowerShell |
|---|---|
| Open it | `dev\textcheck\run.ps1` |
| Start-menu entry and Desktop shortcut | `powershell -ExecutionPolicy Bypass -File dev\textcheck\install.ps1` |

The installer takes `--no-desktop-shortcut`, `--uninstall` and `--uninstall --purge` (the settings too). It copies
nothing. The entry starts the app of the checkout you installed it from.

## What it needs

The check uses podman and Vale, on Windows itself or in WSL. The first check downloads LanguageTool, about 250 MB. After
that, nothing leaves your PC.

How to write the text is in [writing.md](../../tools/text_check/writing.md). A word that is right but unknown to
LanguageTool goes in `tools/text_check/words.txt`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
