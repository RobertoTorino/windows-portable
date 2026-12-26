<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-f5a524)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

# Windows Portable Suite

Tools for Windows 10/11 on portable gaming devices, first the ASUS ROG XBOX Ally X. The apps are made for the device in
your hands: full screen, a small screen, a controller and touch. The **[portal](portal)** installs, opens, updates and
removes them: Windows Portable Test is always installed, every other app is optional.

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

By category, as the portal's tabs list them.

**Sustainable**: the handheld itself.

- <img src="portal/images/apps/test.webp" width="20" height="20" alt=""/> **[Windows Portable Test](apps/test)**: What Windows reports about the handheld, its network, and a test of every button, stick and trigger of its controller. Always installed.

**Gaming**: games and their emulators on the handheld.

- <img src="portal/images/apps/rplay.webp" width="20" height="20" alt=""/> **[Remote Play](apps/rplay)**: Plays your PS4 and PS5 on the handheld: finds them on the network, registers, wakes and streams them.
- <img src="portal/images/apps/datstat.webp" width="20" height="20" alt=""/> **[DatStation](apps/datstat)**: PlayStation knowledge on your handheld: a quiz against the clock, the consoles' history, system software versions, region codes, user guides and PS news.
- <img src="portal/images/apps/upscale.webp" width="20" height="20" alt=""/> **[Upscale Boost](apps/upscale)**: HelixSR, the DLSS-like upscaler for AMD graphics, in your games: its build, deployed per game and set.
- <img src="portal/images/apps/loader.webp" width="20" height="20" alt=""/> **[Game Loader](apps/loader)**: Plays your PS2, PSP, PS3, PS4, PS Vita and XBOX 360 games from one place.

## Run it from the checkout

Any Windows 10 or 11 PC will do, not only a handheld. With Python 3.12 (the version CI uses), in PowerShell at the root of
the repository:

```powershell
py -3.12 -m venv .venv-windows
.venv-windows\Scripts\python.exe -m pip install -r requirements-dev.txt
portal\run.ps1 --windowed        # the portal in a window; without --windowed: full screen
apps\test\run.ps1 --windowed     # an app, each the same way
```

`./test.sh` in Git Bash runs every test.

## The wiki

How to install and use them: **[the wiki](https://robertotorino.github.io/windows-portable/)**.

## License

GPL-3.0-or-later ([LICENSE](LICENSE)). Each app keeps its own `LICENSE`. The icons and pictures were made with
generative AI tools and edited by hand, and the music of the video tours with generative AI tools. The sounds were made
without AI: the portal's intro sound by code, from arithmetic alone, and the portal's sound on a controller action and
DatStation's quiz music by hand in Audacity. All are under the license of the folder they are in, like the code beside
them.

## Disclaimer

The Windows Portable Suite is an independent community project, not affiliated with or endorsed by ASUS, AMD, Sony,
Microsoft, NVIDIA, Valve, or the makers of the emulators and the other programs the apps work with. ROG, ROG Ally
and Armoury Crate are ASUS's; PlayStation, PS4, PS5, PS3, PS2, PSP, PS Vita, PSN, DualSense and Remote Play are
Sony's; XBOX, XBOX 360, XBOX Cloud Gaming, Game Pass and Windows are Microsoft's; NVIDIA and DLSS are NVIDIA's;
Steam, Steam Deck and Big Picture are Valve's; the names of the emulators (shadPS4, RPCS3, PPSSPP, PCSX2, Vita3K,
Xenia) and of HelixSR belong to their owners. The suite uses them only to say what its apps work with. All other
product and company names belong to their owners.
