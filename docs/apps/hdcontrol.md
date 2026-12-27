<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![HD Controller](../images/apps/hdcontrol.webp){ .app-logo }

# HD Controller

HD Controller looks after your **DualSense** and **DualSense Edge** controllers. You see their battery, update their
firmware and change the Edge's profiles. You can also test their buttons, sticks, motors and light bar.

The firmware is the software inside the controller. Officially you update it on a PS5, or in Sony's app for Windows.
This app sends the same firmware, from the official update server, over a USB cable.

Games and Steam see the controller as usual, because Windows' own driver keeps working. The app needs no driver of
its own and no administrator.

HD Controller is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens
it. It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back,
and **⧉** (View) exits it.

## What you need

- **A DualSense or DualSense Edge**, on a USB-C cable or over Bluetooth. To pair it, hold **Create** and the **PS**
  button until the light bar flashes. Then pair it in Windows' Bluetooth settings.
- **A USB cable**, to update the firmware and to change the Edge's profiles. Neither works over Bluetooth.

## The screen

Five cards are on the left: **Controller**, **Test**, **Firmware**, **Profiles** and **Settings**. The right side,
the pane, shows what the focused card does. The d-pad or the left stick moves the amber focus.

The row at the bottom lists every action with its button. Press the button, or tap the entry.

- **B** goes back, from a list to its card or from a page to where you came from.
- **⧉** (View) exits the app.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

No button is grayed out. When a button cannot do its job now, press it and a box says why. Some
actions ask for a second press within five seconds. The row at the bottom says **Press again** meanwhile.

## Controller

Without a controller, the pane shows a drawing of one with a USB-C cable. The app finds the controller by itself
when you plug it in or pair it.

The app reads nothing from the controller until you press **A** (**Read**) on the Controller card. It then reads the
firmware and the profiles. The card shows the model, the connection and the battery, for example **Edge · USB · 85
%**. From then on, the app reads each controller as it connects, until you close the app. **A** (**Read again**)
reads it anew, for example after you changed its profiles on a PS5.

The pane lists what the controller reports:

- Its model and connection
- The firmware it runs, with its build date. The number is that of the update server, for example `0x0217`.
- The firmware's target, the kind of controller it is for
- The hardware version
- The battery
- The light bar's color
- **Reports**, how many times a second it sends its state now

A steady, high number of reports is a good connection. Over Bluetooth, a low or jumpy number points to interference
or distance.

The battery at the right fills from the bottom up in five parts, with the percentage inside it. It is amber at 20 %
or less and red at 10 % or less. While the controller charges, the parts above its level fill one after another. The
controller reports its level in steps of ten percent.

With two or more controllers, **LB** and **RB** choose the one the app shows. The card says which one, for example
**1 of 2**.

**☰** (Menu) shows the controller's spec sheet:

- What the controller reports now
- The specifications of the DualSense Edge, each with its official source, which is its instruction manual or the
  PlayStation Blog
- The parts that the controller does not report, so the drawing leaves them out

The DualSense Edge is model CFI-ZCP1, released on 26 January 2023 at $199.99. It has a 1,050 mAh battery and weighs
about 325 g. The parts left out are:

- The L2 and R2 stop sliders
- The RELEASE latch
- The reset button
- The headset jack
- The charging contacts
- The microphone and the speaker

The app has no specifications of the plain DualSense yet, because it only takes facts from an official source.

## Test

The drawing follows your controller live. A button lights while you press it, also the Edge's Fn and back buttons.
The sticks move, and the triggers fill as far as you pull them. Tap a part to see its name, such as Cross, L2
trigger or Light bar. The face buttons have the colors of the first PlayStation controllers.

- **A** (**Start the test**) starts the test. Every button then only lights the drawing. **Hold B for two seconds**
  to end the test, or tap **B** in the row at the bottom.
- **X** (**Test vibration**) runs the left motor, then the right one, almost a second each. The drawing shakes on
  the same side. When you feel nothing on that side, the motor may be broken.
- **Y** (**Light bar**) gives the light bar the next color. The choices are Blue, Red, Green, Purple, White, Off and
  **as the system sets it**.

The test exists because the app also answers to the controller you test. Its Cross is A, and its Circle is B. During
the test it does not move the app.

The app sets the light bar's color at once, and again each time the controller connects while the app is open. With
**as the system sets it**, the app leaves the color alone. The controller forgets the color when it disconnects, and
Steam or a game may set another. **Off** saves some battery.

The five small lights under the touchpad show the player number. Steam or a game sets them. Windows does not say
which ones are on, so the drawing shows them dark.

## Firmware

**Y** (**Check for an update**) asks the official update server (`fwupdater.dl.playstation.net`) for the latest
version of each controller. The app also asks by itself when it opens, at most once a day. You can turn that off on
the Settings card.

The pane shows the installed firmware, the latest official one and when the app last asked. The Firmware card turns
amber when a newer version is out.

Before you update:

- **Connect the controller with a USB cable.** The update does not go over Bluetooth.
- **Quit Steam** (Steam, Exit), and other programs that talk to the controller, such as DS4Windows or DSX. The app
  names the program and does not start while it runs.
- **Leave the cable in** until the pane says that the update is done. You cannot stop the update halfway, and the
  app does not close while it runs.

**A** (**Update**) asks first. A box names the version, what the controller runs, the check of the file and the
battery's level. Close it with **B** and press **A** again within five seconds. The app then does this:

1. It downloads the firmware, about 1 MB, and keeps it. A second try then needs no internet.
2. It checks that the firmware is for this controller, and newer than the one it runs.
3. It saves a backup of the Edge's profiles, see [Profiles](#profiles).
4. It sends the firmware to the controller. The pane shows the step and the kilobytes sent.

This takes about half a minute. The controller checks the firmware's signature, switches to it and restarts. It
disconnects for a moment and comes back. The pane then shows the new version.

The profiles stay as they were, but the Bluetooth pairing is gone. To use the controller without the cable again,
first remove it from Windows' Bluetooth settings. Then pair it again.

When the controller refuses the firmware or stops answering, a box says what it reported. Unplug the controller
and plug it in again. The pane then shows which firmware it runs, and you can try the update again.

**X** (**Use a file**) sends a firmware file you already have. **A** opens a folder or picks a file, and **B** goes
a level up. The app checks the file the same way. It refuses a file for another controller, or one that is not
newer. It then asks for the second press.

### The firmware files

The update server has one file for each *target*, and only its latest version. The target of a DualSense depends on
its revision. The target of the DualSense Edge is `0044`. The app knows the files that were on the update server on
23-10-2026 by their SHA-256, the checksum:

| Target | Controller | Version | SHA-256 |
|---|---|---|---|
| `0044` | DualSense Edge | `0x0217` | `c157eec635f809232e06c255a0847e6b915b0032ca661b12ae35fb2e4eac49df` |
| `0004` | DualSense | `0x0630` | `861ad95a99b16805ff20f5690372988662c4f69c6ad0b266e793d7fc2292315a` |
| `000B` | DualSense | `0x0630` | `b66528795683d214ca06fe4672d298de75bf019bd5046442cbec63fc02974f86` |
| `000E` | DualSense | `0x0641` | `b9c217d8ded5f09f03034e7e5037af0c174c3c77a3cbd201ee5fd219ee448fc8` |

A newer file from the update server works too. The question then says that the app does not know it yet. The
controller checks its signature either way.

The app keeps the files in its `firmware` folder, see [Files](#files). A file's name has its target and its version,
such as `FWUPDATE0044-0217.bin`. The pane names the kept file of the latest version, with a ✓ when the app knows it
and a ! when it does not.

## Profiles

The DualSense Edge keeps four profiles. Hold Fn and press Triangle, Square, Cross or Circle to choose one. Triangle
is the default profile. The pane has a row for each. The profile in use says **Active**, also when you switch with
Fn.

Under the rows you see what the profile with the focus sets:

- Each stick's curve, how it reacts to your thumb. It is Default, Quick, Precise, Steady, Digital or Dynamic.
- Each trigger's range
- The buttons that send another button, the back buttons included

The drawing beside it lights the Fn buttons and what the profile changes. The app marks a profile whose checksum
does not match.

With the controller on the USB cable:

- **A** on an empty slot (**Create**) makes a profile there, from the settings of the default profile. On a profile
  (**Edit**), it changes that profile.
- **X** (**Clear**) removes a profile from the controller, on a second press.

The app never changes the default profile (Fn + Triangle). Over Bluetooth you can read and back up the profiles, but
not change them.

**Y** (**Back up**) saves the profiles in a JSON file, exactly as the controller holds them. **LT** (**Read again**)
reads them anew. The app also saves a backup before every firmware update and before every change to a profile. The
backups are in its `profiles` folder, see [Files](#files).

### The editor

The editor is a page with a row for each setting. The d-pad moves between the rows. **A** gives a row its next
value, and **X** the one before.

- **Name**: **A** opens a page to type it, with up to 39 characters. **R3** opens Windows' touch keyboard. **A**
  takes the name, and **B** goes back without it.
- **Sticks**: each stick has a curve and a sensitivity from 0 to 10. A profile made on a PS5 says **as it is**. Its
  curve stays exactly as it was until you change the curve or the sensitivity.
- **Triggers**: where L2 and R2 start and stop counting while you pull them, in steps of 5 %.
- **Buttons**: what each button sends, the back buttons included. It can be itself, another button, Options or the
  touchpad's click.

**Y** (**Save to the controller**) saves a backup of all four profiles and writes the profile. It then reads the
profile back to check that the controller kept it. When it did not, a box says so and names the backup. **B**
goes back and saves nothing. The parts of a profile that the app does not show stay as they are.

The controller applies a profile itself. After Fn + Square, for example, each button sends what that profile says
and the sticks follow its curves. On Digital, a stick jumps to the edge. The profile also keeps the range of the
triggers. Whether a game on Windows uses that range depends on the controller and the game.

The plain DualSense has no profiles.

## Settings

- **Check for an update when the app opens**: **A** turns it on or off. It is on by default.
- **Show the introduction**: shows the three short pages that you saw when the app first read a controller. They
  tell what the app does, how the update works and what the Edge's profiles are. For a plain DualSense, the last
  page is about the battery. **A** goes to the next page, **X** to the one before, and **B** skips the rest.

## A controller on Bluetooth

A controller that stays on over Bluetooth drains its battery in a few hours. To turn it off, hold the PS button for
ten seconds, or disconnect it in Windows' Bluetooth settings. The PS button turns it on again.

Over Bluetooth, a DualSense first sends a short report without its touchpad, motion and battery. The app asks it
once for its calibration, as Steam and Linux's driver do. It then sends its full reports. This changes nothing on
the controller.

## Install it on its own

The portal installs it. To install it on its own, download `wp-hdcontrol-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-hdcontrol-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-hdcontrol-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-hdcontrol-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the log, the firmware files and the profiles' backups stay. |
| `--uninstall --purge` | Also remove the settings, the log, the firmware files and the profiles' backups |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcontrol\app\` | The program, `HD-Controller.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcontrol\windows-portable-hdcontrol.log` | The log |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcontrol\firmware\` | The firmware files from the update server |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcontrol\profiles\` | The backups of the Edge's profiles |
| `%APPDATA%\windows-portable-suite\windows-portable-hdcontrol.ini` | The settings |

## Credits

- The update protocol comes from [dualsense-updater-rs](https://github.com/nchie/dualsense-updater-rs) (nchie).
- The layout and the writing of the Edge's profiles come from
  [dualsense-edge-profile-web-application](https://github.com/steffalon/dualsense-edge-profile-web-application)
  (steffalon).
- The app reads the firmware report and the battery, and writes to the controller, as Linux's `hid-playstation`
  driver does.

The code from the two projects is MIT, and the app's README keeps their notice. The controllers' firmware is Sony's
and is not part of the app.
