<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Windows Portable Suite

Apps for portable gaming devices with Windows 10 or 11, first the ASUS ROG XBOX Ally X. They are made for the device
in your hands, with a small screen, a controller and touch. The **[portal](portal)** installs, opens, updates and
removes them. Windows Portable Test is always installed, and every other app is optional.

## Install

**Install the portal, not the apps one by one.** It installs, updates and removes every app below for you, and
checks each download against its checksum.

1. Open **[the suite's releases](https://github.com/RobertoTorino/windows-portable/releases?q=wp-portal)** and from the newest
   portal download `wp-portal-v<version>.zip` and `SHA256SUMS`.
2. In PowerShell, in the folder you downloaded them to:

   ```powershell
   (Get-FileHash wp-portal-v<version>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
   Expand-Archive wp-portal-v<version>.zip . -Force
   powershell -ExecutionPolicy Bypass -File wp-portal-v<version>\install.ps1
   ```

3. Start **Windows Portable Suite** from the Start menu or the Desktop, and install the apps you want from there.

Everything installs for your own user, not as administrator. The programs are not signed, so Windows may ask once
whether to run them. The other releases with `wp-` tags (`wp-test-v…` and so on) are the app downloads the portal
uses. You do not need them.

## The apps

The apps are listed by category, as in the portal's tabs.

**Sustainable**, for the handheld itself:

- <img src="portal/images/apps/test.webp" width="20" height="20" alt=""/> **[Windows Portable Test](apps/test)**: Shows what Windows reports about the handheld, and tests its network and every button. Always installed.

**Gaming**, for your games:

- <img src="portal/images/apps/rplay.webp" width="20" height="20" alt=""/> **[Remote Play](apps/rplay)**: Plays your PS4 and PS5 on the handheld, over your home network.
- <img src="portal/images/apps/datstat.webp" width="20" height="20" alt=""/> **[DatStation](apps/datstat)**: A PlayStation quiz, the history of the consoles, region codes and PS news.
- <img src="portal/images/apps/upscale.webp" width="20" height="20" alt=""/> **[Upscale Boost](apps/upscale)**: Puts HelixSR, the DLSS-like upscaler for AMD graphics, in your games.
- <img src="portal/images/apps/loader.webp" width="20" height="20" alt=""/> **[Game Loader](apps/loader)**: Plays your PS2, PSP, PS3, PS4, PS Vita and XBOX 360 games from one place.
- <img src="portal/images/apps/benchmark.webp" width="20" height="20" alt=""/> **[Benchmark](apps/benchmark)**: Runs a game's own benchmark six times and compares power modes, drivers and settings.

**Utilities**, for the handheld and what you plug into it:

- <img src="portal/images/apps/hdcam.webp" width="20" height="20" alt=""/> **[USB HD Cam](apps/hdcam)**: Makes the PS5 HD Camera a webcam.
- <img src="portal/images/apps/bios.webp" width="20" height="20" alt=""/> **[BIOS Reader](apps/bios)**: Shows the setup screens in a BIOS file, with the hidden menus. It only reads.
- <img src="portal/images/apps/sftp.webp" width="20" height="20" alt=""/> **[sFTP Tools](apps/sftp)**: Moves files between the handheld and another computer, over SFTP.
- <img src="portal/images/apps/smart.webp" width="20" height="20" alt=""/> **[Smart Screen](apps/smart)**: Shows the handheld's live values on a small Turzx USB screen.
- <img src="portal/images/apps/support.webp" width="20" height="20" alt=""/> **[Support Checker](apps/support)**: Shows what the suite's apps need on your handheld.
- <img src="portal/images/apps/hdcontrol.webp" width="20" height="20" alt=""/> **[HD Controller](apps/hdcontrol)**: Shows your DualSense's battery, updates its firmware and tests its buttons.
- <img src="portal/images/apps/ssd.webp" width="20" height="20" alt=""/> **[SSD Check](apps/ssd)**: Shows the health, the hours and the speed of your SSD.
- <img src="portal/images/apps/logwatch.webp" width="20" height="20" alt=""/> **[Logwatch](apps/logwatch)**: Keeps the logs of Windows, the apps and the games, and finds what went wrong.

## Run it from the checkout

Any PC with Windows 10 or 11 works, not only a handheld. You need Python 3.12, the version CI uses. Run this in
PowerShell, at the root of the repository:

```powershell
py -3.12 -m venv .venv-windows
.venv-windows\Scripts\python.exe -m pip install -r requirements-dev.txt
portal\run.ps1 --windowed        # the portal in a window, or full screen without --windowed
apps\test\run.ps1 --windowed     # an app, each the same way
```

`./test.sh` in Git Bash runs every test.

## The wiki

**[The wiki](https://robertotorino.github.io/windows-portable/)** says how to install and use the apps. Its
[Development](https://robertotorino.github.io/windows-portable/development/) section says how to work on the suite.

## License

The suite is licensed under GPL-3.0-or-later ([LICENSE](LICENSE)). Each application retains its own individual
license. Remote Play is licensed under AGPL-3.0, as its protocol code comes from chiaki-ng.

The icons and pictures were generated using AI tools and subsequently refined by hand in Photoshop. The music used in
the video tours was also generated using AI tools.

All sounds were created without AI assistance. The portal's intro sound is generated entirely through arithmetic
operations in its own code. The portal's controller-action sound and the quiz music of DatStation were manually
created in Audacity.

All assets are distributed under the license applicable to their respective folders, in the same manner as the
accompanying code.

## Disclaimer

The Windows Portable Suite is an independent community project and is not affiliated with, endorsed by, or sponsored
by ASUS, AMD, Sony, Microsoft, NVIDIA, Valve, or the developers of the emulators and other software supported by its
applications.

ROG, ROG Ally and Armoury Crate are trademarks or product names of ASUS. PlayStation, PS4, PS5, PS3, PS2, PSP, PS
Vita, PSN, DualSense and Remote Play are trademarks or product names of Sony. XBOX, XBOX 360, XBOX Cloud Gaming, Game
Pass and Windows are trademarks or product names of Microsoft. NVIDIA and DLSS are trademarks or product names of
NVIDIA. Steam, Steam Deck and Big Picture are trademarks or product names of Valve.

The names of the emulators (shadPS4, RPCS3, PPSSPP, PCSX2, Vita3K and Xenia) and of the games (Shadow of the Tomb
Raider, Rise of the Tomb Raider, Cyberpunk 2077 and Far Cry 6), as well as HelixSR, 3DMark, Geekbench, GOG, Ubisoft
Connect and the Epic Games Launcher, belong to their respective owners.

These names are used solely to identify the products, platforms and software with which the suite's applications are
compatible. All other product names, trademarks and company names remain the property of their respective owners.
