<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Support Checker](../images/apps/support.webp){ .app-logo }

# Support Checker

Support Checker shows what the suite's apps need on this handheld besides themselves. It answers three questions:

- Is Windows up to date?
- Are the tools and runtimes that the apps use there?
- Is each app the version the portal brings?

It only looks. It installs and changes nothing.

Support Checker is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens
it. It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back,
and **⧉** (View) exits it.

## The screen

Three cards are on the left: **Windows**, **Tools** and **Apps**. The card with the focus shows its pane on the
right.

- **A** on Tools or Apps goes into its list. **☰ Info** says more about the row with the focus.
- **Y Check again** runs every check again. That takes a few seconds, because Windows lists its updates slowly.
- **☰** (Menu) opens the information of the pane that shows.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

## Windows

The Windows card shows Windows' name, version and build, and the newest update Windows installed. It also shows
whether an update waits for a restart. A check on the card means that all is well, and two red arrows that something waits. The pane says which:

| Status | Meaning |
|---|---|
| **Up to date** | No update waits, and Windows installed one within the last 40 days. |
| **Restart to update** | An update is installed. Restart the handheld to use it. |
| **Update late** | The newest update is more than 40 days old, and Windows brings one every month. Open Settings, Windows Update. |
| **Unknown** | Windows did not say which updates it installed. |

The app reads this from the registry and from Windows' list of installed updates. Windows itself installs the
updates.

## Tools

The Tools card shows what the installed apps need besides themselves, and which app uses it:

| Tool | Used by |
|---|---|
| **Windows PowerShell** | The portal. It runs every app's installer. |
| **Microsoft Visual C++ runtime** | Game Loader, for PS3, PS4, PS Vita and XBOX 360 games. Their emulators do not start without it. |
| **Windows' tar (with 7z)** | Game Loader. It unpacks an emulator's archive. A `.7z` needs Windows 11's. |
| **Steam** | Remote Play, and the portal's Steam button. |
| **XBOX app** | The XBOX menu, which the portal's installer adds the suite to. |

| Status | Meaning |
|---|---|
| **Available** | It is there. **☰ Info** says where. |
| **Missing** | An installed app needs it, and it is not there. **☰ Info** says how to get it. |
| **Not installed** | It is not there, but the installed apps that use it work without it. |
| **Unsupported build** | It is there, in a form the apps cannot use. Windows 10's tar, for example, cannot unpack a `.7z`. |
| **Not needed** | No installed app uses it. |

## Apps

The Apps card lists every app of the portal, with the installed version beside the one the portal brings:

| Status | Meaning |
|---|---|
| **Up to date** | The app is the version the portal brings. |
| **Update in the portal** | The app is older. **Y** in the portal updates it. |
| **Version unknown** | The app is there, but the portal did not install it. |
| **Not installed** | The app is not there. |

Each app is a program with everything it needs inside, tested together. So the portal always updates an app as a
whole.

## Install it on its own

The portal installs it. To install it on its own, download `wp-support-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-support-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-support-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-support-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings and the log stay. |
| `--uninstall --purge` | Also remove the settings and the log |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-support\app\` | The program, `Support-Checker.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-support\windows-portable-support.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-support.ini` | The settings |
