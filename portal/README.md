<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Windows Portable Suite

This is the portal of the **Windows Portable Suite**. It installs, updates, opens and removes the suite's apps on a
Windows handheld, first the ASUS ROG XBOX Ally X. Each app comes from its own GitHub release, checked against the
checksum the portal has. Windows Portable Test is always installed with the portal and listed first.

The portal opens with an intro of about three seconds, with the suite's name and its sound. Any button, key or tap
skips it. After it, music plays quietly while the portal is in front. That is the portal's own track, one of yours
or none. Choose it with Music on the Settings page.

The portal is made for a handheld. It runs full screen, with the apps as tiles under tabs. Every tile and every
entry in the row at the bottom also works by touch.

| Button | What it does |
|---|---|
| D-pad | Move the amber focus |
| LB, RB | Change the tab |
| A | Install or open the app |
| Y | Update the app |
| X | The app's details, with Remove |
| RT | Open Game Loader with your games |
| ☰ (Menu) | The Settings page, with the portal's own update |
| B | Go back |
| ⧉ (View) | Exit |

## Install it

Download `wp-portal-v<x.y.z>.zip` and `SHA256SUMS` from the newest
[portal release](https://github.com/RobertoTorino/windows-portable/releases?q=wp-portal). Then, in PowerShell, in that
folder:

```powershell
(Get-FileHash wp-portal-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-portal-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-portal-v<x.y.z>\install.ps1
```

Afterward the installer asks whether to remove the download. That is the zip, its `SHA256SUMS` and the unpacked
folder. Say yes, or the next download gets the name `SHA256SUMS (1)`.

It installs for your own user, not as administrator:

- The program, in `%LOCALAPPDATA%\windows-portable-suite\portal\app`
- A Start-menu entry in the Windows Portable Suite folder, and a Desktop shortcut
- Windows Portable Test, from the release that comes with the portal, through its own installer

The apps that the portal installs get a Start-menu entry and no Desktop shortcut, because you start them from the
portal. Python and Qt come with the program, so there is nothing else to install. The program is not signed, so
Windows may ask once whether to run it.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The portal's Start-menu entry only, no Desktop shortcut |
| `--uninstall` | Remove the portal and Windows Portable Test. The other apps stay, and the installer names them. The settings, the log and the records stay too. |
| `--uninstall --all` | Remove the whole suite, with every app the portal installed |
| `--uninstall --purge` | Also remove the settings, the log, the records and the extracted releases |

Each app goes through its own installer, from the release that `apps.toml` pins. The portal's files are:

- `%LOCALAPPDATA%\windows-portable-suite\portal\releases\<tag>\`, the releases, kept for the uninstaller
- `installed.json` beside them, the record of the installed apps
- `portal.log` there too, the log
- `%APPDATA%\windows-portable-suite\portal.ini`, the settings

## Start it from the checkout

From the repository's root, with the venv from the [suite's README](../README.md#run-it-from-the-checkout):

```powershell
portal\run.ps1             # full screen
portal\run.ps1 --windowed  # in a window
```

From the checkout, the portal installs the apps that its `apps.toml` pins from their GitHub releases, as the
installed portal does. It cannot update itself, because there is no installed program to replace.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE).
