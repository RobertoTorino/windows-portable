<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![SSD Check](../images/apps/ssd.webp){ .app-logo }

# SSD Check

SSD Check shows how the handheld's SSD is doing. You see its **health**, its **power cycles** and its **power-on
hours**. You also see its specs, and how fast it runs in this handheld. It lists a memory card and a drive on USB
too, with their specs.

It only reads the drives. The speed test is the exception. It writes a test file and deletes it again. The app needs
no administrator, and it never reads a drive's serial number.

| Value | What it shows |
|---|---|
| Health | How much of its rated life the drive has left, in percent. That is 100 minus the drive's own "percentage used". |
| Power cycles | How often the drive was switched on |
| Power-on hours | How long it has run in all |
| Power-on days | The power-on hours in full days. 4,025 hours are 167 days, because a day that is not complete does not count. |

SSD Check is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens it. It
is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## The screen

The left has a card for each drive, **Drive 1**, **Drive 2** and so on, in the order of Windows' Disk Management. A
card shows the drive's health, or what kind of drive it is. The card with the focus shows its drive on the right,
with its model, kind, size, drive letters, state and values. **☰** (Menu) explains the values.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

| Button | What it does |
|---|---|
| **X Test speed** | Measures how fast the drive reads and writes in this handheld, see [below](#speed-the-drive-the-port-and-the-measurement) |
| **Y Read again** | Reads the drives again |
| **RB Screenshot** | Saves the window as a PNG in the folder SSD Check in your Pictures folder. Its name has the date and the time, such as `SSD Check 2026-11-06 18-04-09.png`. Explorer then opens there with the new file selected. |

Besides the health, the power cycles and the hours, these values show:

| Value | What it shows |
|---|---|
| Host reads | How much data the handheld has read from the drive in all |
| Host writes | How much data the handheld has written to the drive in all |
| Firmware | The version of the drive's firmware, its own software |
| Interface | NVMe with its version, SATA, USB or SD card |
| Speed | The PCIe link the drive runs at now. **☰ Info** says whether that is all the drive can do. |
| Board link | The most that the port of the drive offers, when Windows says so. It is amber when that is less than the drive can do. |
| Rated R / W MB/s | The maker's rated read and write speed, from SSD Check's list of drives |
| Measured R / W MB/s | What **X** measured in this handheld |

The state is under the drive's model:

| State | Meaning |
|---|---|
| No problems reported | The drive reports no problem. |
| The drive reports a problem | The state names the problem, and the card has an exclamation mark. It can be little spare space, too hot or too cold, less reliable, read-only or a failed backup power. Back up what you want to keep. |
| Its rated endurance is used up | The health is 0 %. Many drives keep working long after that, but keep your backup current. |
| Health needs an administrator | This is a SATA drive, see [below](#where-the-values-come-from). |
| No SMART over USB | Windows passes no SMART values, the drive's own health report, through a USB adapter. |
| No SMART on a memory card | An SD card reports none. |

### Where the values come from

- **The health of an NVMe drive** is in its health log, the SMART values. Windows' storage driver gives it to any
  user.
- **The list of drives**, their firmware and their drive letters come from Windows' storage inventory.
- **The link** comes from the drive's controller in Device Manager.

Windows lets only an administrator read the SMART values of a **SATA drive**. SSD Check shows its specs, and leaves
its health, power cycles and hours empty. A **drive on USB** and a **memory card** do not pass on SMART values, so
only their specs show. A memory card's **Speed** is the link of the card reader, not of the card.

Windows does not report the link of every port. On the ROG XBOX Ally X, the drive reports its link (PCIe 4.0 x4) and
its port reports none. **Board link** then says **Not reported**.

### Speed: the drive, the port and the measurement

**Rated R / W** is what the maker says the drive reads and writes, in MB/s. No drive reports it, so SSD Check keeps
a list from the makers' data sheets. It has NVMe drives of PCIe 3.0 and later, and a few SATA SSDs. A capacity has
speeds of its own when the maker rates it that way:

| Maker | Drive | Capacities |
| --- | --- | --- |
| Samsung | 970 EVO Plus | 250GB, 500GB, 1TB, 2TB |
|  | 980 | 250GB, 500GB, 1TB |
|  | 980 PRO | 250GB, 500GB, 1TB, 2TB, and 1TB, 2TB with heatsink |
|  | 990 EVO | 1TB, 2TB |
|  | 990 EVO Plus | 1TB, 2TB, 4TB |
|  | 990 PRO | 1TB, 2TB, 4TB, also with heatsink |
|  | 9100 PRO | 1TB, 2TB, 4TB, 8TB, also with heatsink |
|  | 860 EVO, 870 EVO (SATA) | every capacity |
| WD_BLACK | SN750 | 250GB, 500GB, 1TB, 2TB, 4TB |
|  | SN750 SE | 250GB, 500GB, 1TB |
|  | SN770 | 250GB, 500GB, 1TB, 2TB |
|  | SN770M | 500GB, 1TB, 2TB |
|  | SN850 | 500GB, 1TB, 2TB |
|  | SN850X, SN850P | 1TB, 2TB, 4TB, 8TB |
|  | SN7100 | 500GB, 1TB, 2TB, 4TB |
|  | SN8100 | 1TB, 2TB, 4TB, 8TB |
| Crucial | P3, P3 Plus | 500GB, 1TB, 2TB, 4TB |
|  | P5 Plus | 500GB, 1TB, 2TB |
|  | T500 | 500GB, 1TB, 2TB, 4TB |
|  | P310 | 500GB, 1TB, 2TB |
|  | T700, T705, T710 | 1TB, 2TB, 4TB |
|  | P510 | 1TB |
|  | MX500 (SATA) | every capacity |
| SK hynix | Gold P31, Platinum P41 | 500GB, 1TB, 2TB |

A drive that is not in the list shows **Unknown**. **☰ Info** then says what its fastest link can
carry. These drives always show **Unknown**:

- The SSD a handheld comes with is often made for the handheld's maker, without a public data sheet. The Ally X's
  `SAMSUNG MZVMA1T0HCLD-00BTW` is one.
- Netac's NVMe drives never report which model they are.
- CUSU publishes no specifications.

**Measured R / W** is what the drive does in this handheld. **X** writes a test file of 1 GB to the drive, reads it
back and deletes it. That takes a few seconds. On a slow drive it writes for ten seconds at most.

The hidden test file goes in the app's own folder when that is on the drive. On another drive, such as an SD card or
a USB stick, it goes at the top of its first drive letter. The app cannot measure a drive without a drive letter.

The test needs 2 GB of free space. It writes random data and bypasses Windows' cache, so the numbers are those of
the drive itself.

## Install it on its own

The portal installs it. To install it on its own, download `wp-ssd-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-ssd-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-ssd-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-ssd-v<x.y.z>\install.ps1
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
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-ssd\app\` | The program, `SSD-Check.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-ssd\windows-portable-ssd.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-ssd.ini` | The settings |
