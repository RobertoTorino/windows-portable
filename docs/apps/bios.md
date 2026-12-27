<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![BIOS Reader](../images/apps/bios.webp){ .app-logo }

# BIOS Reader

BIOS Reader shows the setup screens of your device's BIOS, the software that starts the device. You see every menu
and every setting, also the hidden ones, with the default of each. When you allow it, you also see the value your
device has. The app says whether your BIOS is the newest.

It only reads. Nothing in the file, the BIOS or Windows changes.

BIOS Reader is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens it.
It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## What you need

- **Nothing, on most devices.** Some makers, such as ASUS, deliver the BIOS through Windows Update. Windows then
  keeps a copy of the BIOS it installed, and the app reads that copy.
- **On other devices, the BIOS file**, as the maker publishes it. For the ROG XBOX Ally X, that is the zip on
  ASUS's support page of the device. The zip has a file named like `RC73XAAS.319` in it. The app takes the zip
  itself, that file, or a `.cap`, `.bin` or `.rom`. Take the version your device runs. The This device card says
  which one that is.
- **An administrator's permission**, only to read your own settings. See [This device](#this-device). Without it the
  app shows the file's defaults.

The app reads the setup screens and the defaults of an AMI BIOS, which ASUS, MSI and many others use. The BIOS of
another maker may show its setup screens without their defaults.

## The screen

Three cards are on the left: **BIOS file**, **Setup screens** and **This device**. The right side, the pane, shows
what the focused card does. The d-pad or the left stick moves the amber focus.

The row at the bottom lists every action with its button. Press the button, or tap the entry.

- **B** goes back.
- **⧉** (View) exits the app.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

Nothing is read before you press **A**.

## BIOS file

**A This device's BIOS** reads the BIOS your device runs. It takes the copy that Windows keeps in its driver store,
so it needs no download and no administrator. The app picks the copy of the version that runs. The card then
shows a check with its version.

Sometimes Windows keeps no copy, and a box says so. The maker then does not deliver its BIOS through Windows
Update, or the BIOS was installed another way.

**X Pick a file** opens the file browser, with your usual folders and every drive. **A** opens a folder or takes the
file, and **B** goes a level up. The browser opens where you left it. Once your device's own BIOS is read, **A Pick
another file** opens the browser.

The app reads the file in a few seconds. It then shows:

- The file's name and version
- How many setup screens and settings it has
- How many menus the BIOS hides
- Its SHA-256, the file's checksum

A file for another chip, such as a controller or a drive, has no setup screens. A box then says so.

## Setup screens

The first pages are those of the BIOS's own setup screen, such as Main, Advanced, Boot, Security and Save & Exit.
After them come the pages that other parts of the BIOS add, such as AMD Overclocking, network and storage.

- **A** opens a page. On a line marked **›** it opens the menu behind it. **B** goes back a menu, then to the pages,
  then to the card.
- **LB Page before** and **RB Next page** go to the page before or the next one.
- **☰** shows everything about the focused line. That is its help, why it is hidden, its value, its default, its
  options and where the BIOS stores it, such as `AmdSetup + 0x25F, 4 bytes`.
- **Y Show hidden** also lists what the BIOS does not show, dimmed and in italics. **Y Hide hidden** hides it again.

Each line shows the value of its setting. **☰ Info** says where the value of the line with the focus comes from, and what
the default is. The value comes from this device, from the file or from the default.

A setting or menu is hidden for one of three reasons:

- The BIOS always hides it
- The value of another setting hides it
- No menu leads to it. These menus are on the extra page **Not linked**.

The amber lines are the BIOS's own text between the settings. The d-pad does not stop on them. The first setting
shows the text above it, and the last setting the text after it. You can also drag the list with a finger.

The BIOS names some lines only while it runs, such as a boot device in **Boot Override**. These have no name in the
file. A link then shows the name of the menu it opens. Any other line without a name is left out.

**!!!! PCI Resource ERROR !!!!** is AMI's page for a start that runs out of PCI resources. Every BIOS file holds it,
and the BIOS shows it only in that case. It is not an error on your device. **☰ Info** says so.

You cannot change anything.

## This device

**A Read** reads which BIOS your device runs, as Windows reports it. The pane shows the device, the BIOS version,
its date and its maker. It also says whether the BIOS file is that version. This needs no administrator.

On an ASUS device, the app also asks ASUS's support site for the newest BIOS. The pane shows the newest version with
its date. The card shows one of these:

- A check with your version, when it is up to date
- Two amber arrows with the newer version, when one is out

Only the model at the start of the BIOS version, such as `RC73XA`, goes to the site. Without internet, or on another
maker's device, the pane says that the newest version is not known.

Once a BIOS file is read, **A Read the settings** reads your device's own settings. Windows keeps them for an
administrator, so it asks for permission. Its question may open behind the app. This is the app's only step as
administrator, and it only reads. **A Read again** reads the settings anew, and Windows asks again.

The setup screens then show your device's values. A BIOS keeps many of its settings to itself once Windows runs,
such as those in AMI's main Setup variable. Those show the file's default. The pane says how many settings were
read, and how many the BIOS kept.

The app never reads a variable that may hold personal data, such as Wi-Fi networks, boot entries, keys and
passwords. The log only counts the values and never holds them.

When the file is another version than your device's BIOS, the card has an amber exclamation mark. Another version may keep a setting in
another place, so a value may be wrong. Take the file of the version your device runs.

## Install it on its own

The portal installs it. To install it on its own, download `wp-bios-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-bios-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-bios-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-bios-v<x.y.z>\install.ps1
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
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-bios\app\` | The program, `BIOS-Reader.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-bios\windows-portable-bios.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-bios.ini` | The settings |
