<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Windows Portable Test](../images/apps/test.webp){ .app-logo }

# Windows Portable Test

Windows Portable Test gets to know your **Windows portable device**. It shows three things:

- What Windows reports about the device
- How its network does
- Every button, stick and trigger of its controller, as you press them

It only reads. It changes nothing on the device.

Windows Portable Test is always installed with the [portal](../portal.md) and is its first tile. Open it there with
**A**. It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen.

## The screen

Five cards are on the left: Device, Hardware, Connected, Network and Controller. The right side, the pane, shows
what the focused card does.

| Button | What it does |
|---|---|
| D-pad, left stick | Move the amber focus between the cards |
| A | Run the focused card |
| B | Back from a pane to its card. On a card it does nothing. |
| ☰ (Menu) | The information of the pane that shows |
| ⧉ (View) | Exit the app |

The row at the bottom lists every action with its button, such as **A Read**, **X Save report**, **☰ Info** and **⧉
Exit**. Press the button, or tap the entry. Every card also works by touch.

The amber edge shows where you are. A card with the focus also has a glow under it. When the focus moves into the
pane, the pane gets the glow and the card keeps only the edge.

The top right shows the date and the time, such as `Wednesday 28/10/2026 | 17:04`. Under them is a line that follows
the device every five seconds, such as `CPU 47° GPU 45° | 18 W | 120 Hz | 82%`. It shows:

- The temperature of the CPU and the GPU
- The power the chip draws
- The refresh rate of the screen
- The battery

On a device with AMD graphics, the temperatures and the power come from AMD's driver. On another device, the GPU's
temperature comes from Windows, as Task Manager shows it. The CPU's temperature and the power are then left out. The
refresh rate is that of the screen the window is on. Docked to a TV, it is the TV's.

The portal's wallpaper is behind these cards too. To turn it off, use the portal's Settings page.

The information icon, a ring with an i, is at the top right of a pane. It opens more about the pane, and so does
**☰**. **A**, **B** or **☰** closes it. With the focus on the icon, its ring is amber.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

## Device

The Device card shows what Windows reports about the device:

- Its name
- The processor, with its cores and threads
- The graphics and its driver
- The memory, installed and usable
- The storage
- The screen the window is on, with its pixels, Windows' scaling and the refresh rate
- Windows' version
- The firmware, the device's own software
- The battery

It shows no serial numbers.

Nothing is read until you ask. Press **A** on the Device, Hardware or Connected card, or tap **A Read** in the row
at the bottom. One read fills all three cards. Windows takes about five seconds to answer. **A Read again** reads
once more.

**X** saves what the three cards show as one text report, with a section for each card. When you measured the
network, that is the last section. **☰ Info** says where the report is. Its name is `device-<date>-<time>.txt`, in
`%LOCALAPPDATA%\windows-portable-suite\windows-portable-test\reports\`.

## Hardware

The Hardware card shows what is built in:

- The panel's size. Windows gives it in whole centimeters, so the inches are rounded.
- The touch screen, and how many fingers it follows
- The built-in controller
- The Wi-Fi adapter with its driver
- The Bluetooth adapter
- Audio
- The fingerprint reader
- A camera
- The sensors, such as the accelerometer
- The USB controllers. USB4 shows here.

Of Bluetooth, only the adapter is listed, never a paired device. No MAC address, the adapter's own number, is read.

**Problems** lists the built-in devices that Device Manager marks with a yellow sign. It says what is wrong, such as
no driver, disabled or cannot start. Without such a device the row is left out.

## Connected

The Connected card shows what is plugged in. Windows keeps that apart from what is built in. With nothing plugged
in, the pane is a single large symbol.

| Row | What it shows |
|---|---|
| Dock or hub | The dock's or hub's chip and its speeds, such as **Realtek hub chip (USB 3, USB 2)** |
| Devices | Every other USB device, such as a camera, a USB screen, a controller or a keyboard. **via the hub** means that it is plugged into the dock or hub, not into the device itself. A problem that Device Manager reports shows beside it, such as **no driver**. |
| Screens | The screens beside the built-in one, with how they are connected, such as DisplayPort or HDMI |
| Network | Network adapters on USB, with their state, such as **connected, 1 Gbps** or **no cable**. The row says whether they are on the dock. |
| Drives | Drives on USB |

A dock tells Windows only who made the chip inside it, never its own brand. A JSAUX dock, for example, shows as a
Realtek hub chip. Network adapters show by their chip too. A Ugreen adapter is an **ASIX AX88179**, and many docks
have a **Realtek USB GbE** chip.

Such a chip shows even when the dock has no Ethernet port. Without a cable it says **no cable**. Adapters that were
plugged in before, but are not now, are never listed. Device Manager shows those only under View, Show hidden
devices.

Two devices of the suite's own apps have a name here:

- The PS5 HD Camera shows as **PlayStation camera without its firmware** until USB HD Cam loads its firmware. Until
  then Windows has no driver for it.
- The Turzx USB screen is the one that Smart Screen drives.

A screen on the HDMI port of a dock or a stand shows as **DisplayPort**. The device sends the picture as DisplayPort
over USB-C, and the dock turns it into HDMI.

## Network

The Network card measures how the network does at this moment. Use it to compare a slow moment with a fast one,
mains with battery, or Wi-Fi with a cable.

Press **A** on the card, or tap **A Test** in the row at the bottom. The test takes about fifteen seconds, and ten
more for each further connected adapter. **A Test again** measures once more.

| Row | What it shows |
|---|---|
| Wi-Fi | The band, such as 5 or 6 GHz, and the channel |
| Standard | Wi-Fi 6 (802.11ax), Wi-Fi 5 (802.11ac) and so on |
| Signal | The signal in percent and in dBm |
| Rate | The link's rate down and up, in Mbps. The adapter and the access point agreed on it. It is not the download speed. |
| Wired | The connected Ethernet adapter, on USB or a dock, and its link speed, such as 1 Gbps |
| Power | Mains or battery, and the power plan |
| Wi-Fi on mains, Wi-Fi on battery | The power plan's Wi-Fi setting, from Maximum Performance to Maximum Power Saving |
| Other traffic | What the device received in the two seconds before the download |
| Also running | What downloads by itself. That is Windows' Delivery Optimization, for Windows Update, the Microsoft Store and the XBOX app's games. The row also names programs such as Steam, the XBOX app and the Epic Games Launcher. |
| Download, wired and Download, Wi-Fi | The speed of a timed download over each connected adapter in turn, for ten seconds at most each. It downloads Windows Portable Test's newest release from GitHub, as the portal does. Nothing is kept. |

A slow download with a high rate and a good signal points past the device. The cause is then the access point, the
internet connection or GitHub at that moment.

When a cable and Wi-Fi are both connected, each gets a download of its own, so you can compare the two. Without
Wi-Fi the card times the wired download only. The network's name, the access point's address and the device's
IP addresses are never shown.

**X** saves the measurement in the same report as the device, in its Network section.

## Controller

**A** on the Controller card starts the test. Every button lights amber while you hold it, and keeps an amber label
once it answered. A button that never answers stands out that way. The count under them, such as **3 / 18**, is how many answered. A
stick shows as a dot in a circle, with its position. A trigger shows as a bar from 0 to 100 %.

During the test every button is part of the test, B too. To end it, **hold B** for a second and a half, or tap **B
Hold to finish** in the row at the bottom. On a keyboard, Escape ends it.

The card shows the buttons Windows reports for an XBOX controller:

- LB, RB, View, XBOX and ☰ (Menu)
- The d-pad
- A, B, X and Y
- The press of each stick

An ASUS device such as the ROG XBOX Ally X also has the **back buttons M1 and M2**. They share one chip, **M1/M2**.
Armoury Crate uses them as modifiers. Held with A they take a screenshot, and held with Y they make a recording.
Armoury Crate reports both the same way, so Windows cannot tell M1 from M2, and the chip lights for either.

To use them as two buttons, map them in Armoury Crate:

1. Open Settings, Configure, and choose M1 or M2.
2. Uncheck Secondary Function.
3. Choose a button. The back button then lights that button in the test.

The **Command Center** button is reported only when you let it go:

- A short press opens Command Center and lights **Command**.
- A long press opens Armoury Crate and lights **Armoury**.

Each chip lights for a moment and then keeps its amber label.

These three chips show only on a device with ASUS's software. On another device, the count leaves them out. The
information icon of the Controller card says so too. It is there before and after the test, not during it.

The **XBOX** button lights **XBOX**. While Steam runs, it also opens Steam over the test. The cause is Steam's
setting **Guide Button Focuses Steam**, under Settings, Controller. Turn it off to keep the test in front.

## Stick lights

The controller test also tests the lights around the sticks:

- **A**, **B**, **X** and **Y** light both sticks in their own color, which is green, red, blue or yellow
- A stick you move or press lights its own ring white, and the other goes dark

**☰ Info** before or after the test says what Windows reports, which is the controller and its lamps. The
ROG XBOX Ally X has four lamps, two around each stick.

The app sets the lights through Windows' Dynamic Lighting. Windows allows that only while the app's window is in
front. When the test ends, the lights go back to the app that sets them otherwise, such as Armoury Crate.

When it says that there are no lights:

1. Open Settings > Personalization > Dynamic Lighting in Windows.
2. Turn Dynamic Lighting on, and check that the controller is listed and on.
3. Start the test again.

When it says that another window is in front, close that window first. It can be the overlay of Armoury Crate
or Steam.

## Install it on its own

The portal installs it. To install it on its own, download `wp-test-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-test-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-test-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-test-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the log and the reports stay. |
| `--uninstall --purge` | Also remove the settings, the log and the reports |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-test\app\` | The program, `Windows-Portable-Test.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-test\reports\` | The saved reports |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-test\windows-portable-test.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-test.ini` | The settings |
