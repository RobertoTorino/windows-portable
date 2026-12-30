<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![USB HD Cam](../images/apps/hdcam.webp){ .app-logo }

# USB HD Cam

USB HD Cam makes the **PS5 HD Camera** (CFI-ZEY1) a webcam on Windows. You can then use it in OBS, a browser,
Discord or any other app. The app itself shows the picture full screen, with screenshots, recordings, zoom, black and
white and the camera's own picture settings. The camera has no microphone.

The camera has no memory of its own. Each time you plug it in, it needs its firmware, the software that runs in the
camera. A PlayStation sends it that firmware, and on Windows this app does. Windows then sees an ordinary webcam,
**USB Camera-OV580**.

Keep the app open while you use the camera in another app. It [keeps the picture
bright](#keeping-the-picture-bright).

USB HD Cam is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens it.
It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## What you need

- **A PS5 HD Camera.** It has a USB-A plug for USB 3. A handheld with only USB-C ports needs an adapter, or a hub or
  dock with a USB-A port.
- **A USB 3 port** (5 Gbit/s). On a slower port the app can load the firmware, but there is no picture.
- **An administrator's permission**, once for each USB port. See **A Allow access** under [Camera](#camera).

## The screen

Four cards are on the left: **Camera**, **Picture**, **Firmware** and **Bandwidth**. The right side, the pane, shows
what the focused card does. The d-pad or the left stick moves the amber focus.

The row at the bottom lists every action with its button. Press the button, or tap the entry.

- **B** goes back from a list to its card.
- **⧉** (View) exits the app.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

No button is grayed out. When a button cannot do its job now, press it and a box says why.

## Camera

Plug the camera in, then press **A** on the Camera card. The app does not look for a camera before that. **A**
always does the next step, and the row at the bottom names it:

1. **A Look for it** finds the camera and shows its USB speed and its driver. Once it is a webcam, it also shows the
   name that apps list it by.
2. **A Allow access** comes the first time on a USB port. Windows asks for an administrator's permission, because
   the camera needs a driver.
3. **A Load the firmware** sends the firmware to the camera. Within a second it comes back as a webcam, and it stays
   one until you unplug it.
4. **A Look again** checks the camera once more and sets its picture again. Use it after you plugged the camera in
   again.

The driver is **WinUSB**, Microsoft's own, which comes with Windows. It is the same as when you pick **WinUsb
Device** in Device Manager. This is the app's only step as administrator, and it installs nothing else. Windows'
question may open behind the app. Windows asks once more on another USB port.

After the handheld slept or restarted, apps may no longer see the camera. Then unplug it, plug it in and load the
firmware again.

The app finds and names a **PS4 Camera** on Sony's adapter, but it does not load its firmware.

## Picture

The **Picture** card shows the camera's picture full screen, once the camera is a webcam. **A Start** starts it.
**LB Mode before** and **RB Next mode** choose the mode, which shows under the title. The app remembers it.

The first modes are the picture of one camera, from 1920 x 1080 down to 320 x 184. After them come both cameras side
by side, which the camera sends to measure depth. Of those, 5148 x 1088 is both pictures with smaller copies of
them.

Each size runs at the fastest rate that gives a picture. The list leaves out the modes in which the camera sends
nothing.

### Full screen

The picture fills the screen. The row at the bottom has the buttons. The line above it shows the mode and the zoom,
and the time of a recording in amber.

| Button | What it does |
|---|---|
| **A Screenshot** | Saves what the screen shows as a PNG in your **Pictures** folder |
| **X Record**, **X Stop** | Starts and stops a recording of what the screen shows. It goes to your **Videos** folder. |
| **Y Gray**, **Y Color** | Black and white, or color again. The app remembers it. |
| **LB Mode −**, **RB Mode +** | The mode before or the next one. The picture starts again in it. |
| **LT Zoom −**, **RT Zoom +** | Zooms out or in, with the steps 1x, 1.5x, 2x, 3x and 4x |
| **d-pad**, left stick | Moves the zoomed picture |
| **B Back** | Ends the full screen. A recording stops and is kept. |

By touch, tap an entry in the row, or drag the picture to move it. With a mouse, turn the wheel to zoom. **☰**
(Menu) or the information icon shows these buttons.

Screenshots and recordings show what you see, also zoomed in and in black and white. Each goes in a folder **USB HD
Cam**, with the date and the time in its name, such as `USB HD Cam 2026-11-01 21-04-09.png`. After a screenshot,
Explorer opens there with the new file selected.

A recording is an MP4 (H.264) at the size of the mode, with at most 30 frames a second. Windows' own video encoder
writes it. You cannot change the mode while it records, so stop it first. **⧉** (View) asks for a second press
during a recording. It then stops the recording and keeps the file.

When the camera sends nothing for 4 seconds, the screen shows an exclamation mark and stays open. A picture that stood still
is gone then too. **LB** or **RB** starts the picture again in another mode.

Other apps can show the camera while the picture runs. They get the camera's own picture, in color and not zoomed.

### Picture settings

**X Settings** on the Picture card shows the live picture with the camera's own settings under it. You see each change at
once. **Left** and **right** on the d-pad choose a setting, and **up** and **down** change it. By touch, tap the **−** or
the **+**.

| Symbol | Setting | What it does |
|---|---|---|
| Sun | Brightness | Makes the whole picture lighter or darker |
| Half disc | Contrast | The difference between light and dark |
| Bars | Gain | Strengthens a dark picture. More gain gives more noise. |
| Thermometer | White balance | A lower number makes the picture bluer, and a higher number warmer |
| Wave | Against flicker | The frequency of the mains: 50 Hz in Europe, 60 Hz in North America |

- **A Default** goes back to the camera's own value for this setting.
- **Y All default** does that for every setting.
- **LB**, **RB**, **LT** and **RT** work as in the full screen.
- **B Back** closes the settings and the picture.

The camera says itself which settings it has, and how far they go. One that it does not have is dim. The settings count for
every app that shows the camera. The camera forgets them when you unplug it, so the app keeps yours and sets them again.

## Keeping the picture bright

By itself, the camera uses a very short exposure. Its picture is then close to black, even in a lit room. So the app
switches the exposure to automatic as soon as the camera is a webcam. The Camera card's **Picture** row then says
**Auto exposure, while the app is open**.

Windows switches a camera off when no app uses it, and this camera then forgets the setting. So the app keeps the
camera on while it runs, without taking its picture. OBS, a browser, Discord or Windows' Camera app can show the
camera meanwhile, with the bright picture.

**Leave USB HD Cam open in the background** while you use the camera. When it closes, the picture is dark again.
That is why **⧉** (View) asks for a second press.

## Firmware

The firmware is Sony's, so the suite does not bring it.

- **A Download** gets firmware 21.01-03.20.00.04 from
  [github.com/prosperodev/hdcamera](https://github.com/prosperodev/hdcamera). The app keeps it only when its size
  and its SHA-256, the checksum, are the ones the app knows.
- **X Pick a file** takes a firmware file of your own, a `.bin`. **A** opens a folder or takes the file, and **B**
  goes a level up. The pane says whether the app knows the file. It refuses the firmware of a PS4 Camera.

The app keeps the file in the suite's folder and uses it for every load. See [Files](#files).

## Bandwidth

The firmware asks the USB controller for the most video bandwidth that USB 3 has. Some controllers refuse that, and
then the largest modes give no picture. **A** on a row picks the bandwidth:

- **Full** is the default. On the ROG XBOX Ally X, every mode runs at its full rate. Side by side goes up to 5148 x
  1088 at 30 fps.
- **Reduced** asks for two thirds of it. Every mode with one camera still runs at its full rate. Side by side goes
  up to 2560 x 800 at 30 fps, and the three largest of those modes give no picture.

The app changes only the copy it sends to the camera, not the firmware file. The choice counts from the next load.
Unplug the camera, plug it in again and load the firmware.

## How it works

The camera starts as a bootloader, a small program that only waits for the firmware. The app sends the file in USB
control transfers of 512 bytes through WinUSB. One more byte starts it. The PS4EYECam driver found this way, and PS
Move API uses it too.

The app reads the camera's USB speed from its hub, as Windows' USBView does. The ready camera is a standard USB
video camera, and Windows' own webcam driver (usbvideo) takes it.

To take the WinUSB driver off again:

1. Unplug the camera and plug it in.
2. Open Device Manager, then **Universal Serial Bus devices**.
3. Choose **WinUsb Device**, then **Uninstall device**.

## Install it on its own

The portal installs it. To install it on its own, download `wp-hdcam-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-hdcam-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-hdcam-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-hdcam-v<x.y.z>\install.ps1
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
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcam\app\` | The program, `USB-HD-Cam.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcam\windows-portable-hdcam.log` | The log |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-hdcam\firmware\cfi-zey1.bin` | The camera's firmware. `--uninstall` keeps it, and `--purge` removes it. |
| `%APPDATA%\windows-portable-suite\windows-portable-hdcam.ini` | The settings |
| `Pictures\USB HD Cam\` | The screenshots, in your own Pictures folder. The uninstaller never removes them. |
| `Videos\USB HD Cam\` | The recordings, in your own Videos folder. The uninstaller never removes them. |
