<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Install

Install the **portal** once. It brings Windows Portable Test along, and you install every other app of the suite from
its tiles. It needs Windows 10 or 11 (x64). Python and Qt come with each program, so there is nothing else to install.

## Download and install

1. Open the [portal's releases](https://github.com/RobertoTorino/windows-portable/releases?q=wp-portal) on GitHub. The
   newest `wp-portal-v<x.y.z>` is first.
2. Download `wp-portal-v<x.y.z>.zip` and `SHA256SUMS` from that release.
3. Open PowerShell in the folder you downloaded them to, and run:

```powershell
(Get-FileHash wp-portal-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-portal-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-portal-v<x.y.z>\install.ps1
```

The first line prints `True` when the download is intact. When it prints `False`, download both files again.

Run it as your own user, not as administrator. Everything goes in your own folders, so the installer refuses an
administrator's window. The programs are not signed, so Windows may ask once whether to run them.

The installer puts these on your device:

- The portal, in `%LOCALAPPDATA%\windows-portable-suite\portal\app`
- A Start-menu entry in a **Windows Portable Suite** folder, and a Desktop shortcut to the portal
- Windows Portable Test, from the release inside the portal's zip, with its Start-menu entry

Windows Portable Test gets no Desktop shortcut, because you start it from the portal.

## The XBOX menu

The XBOX menu is the XBOX app's library. With the suite in it, XBOX mode can start the portal from its home. On a first
install, with the XBOX app on the device, the installer asks whether to add the suite. Answer **Y** (or press Enter) to
add it. The XBOX app closes for a moment while its library changes, and starts again.

An update does not ask again. To add the suite later, run the installer again with `--xbox-menu`. To take it out,
remove it in the XBOX app's library.

## Remove the download

Once the portal is installed, the installer asks whether to remove the download. That is the zip, its `SHA256SUMS` and
the unpacked folder. Answer **Y** (or press Enter) unless you want to keep them. Your browser saves a second download of
`SHA256SUMS` as `SHA256SUMS (1)`. With an old one left beside it, the check above would read the wrong file.

## Options

Add them to the last line, after `install.ps1`:

| Option | |
|---|---|
| `--no-desktop-shortcut` | Only the portal's Start-menu entry, no Desktop shortcut |
| `--xbox-menu` | Also into the XBOX menu, without the question |
| `--no-xbox-menu` | Not into the XBOX menu, without the question |
| `--uninstall` | Remove the portal and Windows Portable Test. The other apps stay, and it names them. The settings, the log and the records stay too. |
| `--uninstall --all` | Remove the whole suite, with every app the portal installed |
| `--uninstall --purge` | Also remove the settings, the log, the records and the downloaded releases |

To uninstall, run the installer of the portal you have with `--uninstall`. Use a download of the same release. When the
portal updated itself, the installer is in
`%LOCALAPPDATA%\windows-portable-suite\portal\portal-update\wp-portal-v<x.y.z>\`.

## Updates

The portal updates itself and its apps. A newer portal shows as **Suite x.y.z available** at the top, and as a banner
on the line of the tabs, **UPDATE: PRESS Y**. Press **Y** on the tiles or on the Settings page, or tap the banner. The
portal downloads the release, closes, installs it and starts again.

The portal also offers a release that was built again under the same version. For that, the installer keeps the
checksum of the zip it installed from. The zip has to be beside the unpacked folder, as the commands above leave it.
See [Portal](portal.md#the-settings-page).

## Each app on its own

Every app also has a release of its own, `wp-<app>-v<x.y.z>.zip` with a `SHA256SUMS`. You install it the same way, with
its own `install.ps1`. An app you install on its own gets a Desktop shortcut too. The portal is the easier way, because
it checks every download against the checksum it carries.
