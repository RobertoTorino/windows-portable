<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Smart Screen](../images/apps/smart.webp){ .app-logo }

# Smart Screen

Smart Screen shows the handheld's live values on a small **Turzx USB IPS screen**. It works with the Turing Smart
Screen 3.5", and with the UsbMonitor 3.5", 5" and 7" of the same family.

You can show the CPU, the GPU, temperatures, power, memory, battery, network and disk. You can add the time, the
date and the weather. Choose one of six themes, or your own colors.

The app takes the place of UsbMonitor, the screen maker's own app. It is the BC250 Bazzite Suite's [BC-250 Screen
Manager](https://robertotorino.github.io/bc250-bazzite/apps/turing/), made for the handheld.

Smart Screen is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens it.
It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## What you need

- **The screen**, plugged into the handheld or into its dock. It needs no driver and no administrator. Windows has a
  driver for it, and gives it a COM port, such as COM3.
- **The screen maker's app closed.** Only one program at a time can use the screen. While UsbMonitor has it, the
  Screen card has an amber exclamation mark. The app keeps trying by itself.

## The window

Six cards are on the left: **Screen**, **Values**, **Look**, **Clock**, **Weather** and **Start**. The middle shows
the rows of the focused card. The right side shows the picture that is on the screen now. The d-pad or the left
stick moves the amber focus.

The row at the bottom lists every action with its button. Press the button, or tap the entry.

- **A** or **RB** steps a row with choices to the next one, and **LB** steps back. The screen and the picture change
  at once.
- **B** goes back from a row to its card.
- **⧉** (View) exits the app. While the screen is connected, it asks for a second press.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

The app looks for the screen as soon as it opens. The first time it finds it, it restarts the screen once, so the
screen starts clean. A picture that was cut off before would otherwise shift everything after it.

Then it updates the picture every second. It sends only the parts that changed, a few KB, because the whole picture
takes almost two seconds. When you unplug the screen and plug it in again, the app finds it and sends the whole
picture.

## Screen

The pane shows which screen it is, its COM port, its size and how much the last update sent.

| Row | What it does |
|---|---|
| Brightness | **A** and **RB** make it brighter, **LB** darker, in steps of 10 %. |
| Orientation | How the screen stands, which is Portrait, Landscape, or either one upside down. Turn it upside down when its USB cable is at the bottom or on the other side. In Landscape, the tiles go in two columns. |
| Backlight | **A** makes the screen dark, and turns it back on. The app keeps running. The backlight is on at every start. |
| Save the picture | Saves what the screen shows, at its own size. It goes as a PNG in the folder Smart Screen in your Pictures folder. Explorer then opens there with the new file selected. |
| Save a report | Saves every value of this moment as a text file, in the folder Smart Screen in your Documents folder. The report has the date, the time and its offset from UTC. |

## Values

The screen shows a tile for each value, in this order. **A** puts a value on the screen or takes it off. You start with CPU, GPU, Power, RAM, Battery and Network.

| Tile | What it shows |
|---|---|
| CPU | The CPU's load, with its clock and temperature |
| GPU | The GPU's load, with its temperature |
| CPU temp, GPU temp | The temperature in large, with a bar from 0 to 100 °C |
| Power | The power the whole chip draws, CPU and GPU together |
| RAM | The memory in use, without the part the graphics took |
| Battery | How full it is, and whether the charger is in |
| Network | Download and upload |
| Disk | Reads and writes of the drives |
| Weather | The temperature and the sky at the place chosen on the Weather card |

A temperature turns orange from 80 °C and red from 90 °C. On battery, the charge turns orange at 20 % and red at 10
%. The **Network adapter** row picks the adapter that the Network tile measures, or all of them added up.

The temperatures, the power and the GPU's load come from AMD's driver, as in Windows Portable Test. On a handheld
without that driver, the GPU's load comes from Windows. The CPU's temperature and the power then show **—**. Windows
does not report a fan.

## Look

| Row | What it does |
|---|---|
| Theme | Dark (with the suite's amber), Light, Midnight, Ember, Forest or Mono |
| Text, Tiles, Accent and Background color | Your own color instead of the theme's, from a palette of fourteen. **X** puts the theme's color back. |
| Header text | Your own text at the top of the screen, up to 24 characters. It starts as the handheld's name, such as ROG XBOX Ally X. When it is empty, the header shows only the time. |
| Background | Your own picture behind the tiles, cut to the screen's shape. It can be a PNG, JPEG, WebP or BMP. **X** takes it away. |

**A** on **Header text** opens a page with a field. **R3** (the right stick pressed) opens Windows' touch keyboard,
and **X** pastes what you copied. **A** keeps the text.

**A** on **Background** opens the file browser, with your usual folders and every drive. **A** opens a folder or
takes the picture, and **B** goes up. The app remembers where the picture is and makes no copy, so leave it there.

## Clock

The time in the screen's header is Windows' own, in its time zone. Summer and winter time follow by themselves.

| Row | Choices |
|---|---|
| Time | 24-hour, or 12-hour with AM and PM |
| Time zone | Not shown, or its offset from UTC. In Amsterdam that is UTC+1 in winter and UTC+2 in summer. |
| Date | Not shown, or under the time. It shows as the weekday with the day and the month, DD-MM-YYYY, MM/DD/YYYY or YYYY-MM-DD. |

## Weather

The weather comes from [Open-Meteo](https://open-meteo.com/), which is free and needs no account.

1. Press **A** on the **Place** row and type a city or a town.
2. Press **A** on one of the places found. That also puts the Weather tile on the screen.

**No weather** forgets the place.

Sometimes Open-Meteo is too busy to answer (error 503), or the app cannot reach it. The Weather card's **☰ Info** then says so,
and the app asks again 30 minutes later. Until then the tile keeps its last weather. When it has none yet, it says
**unavailable now**.

The app sends the name you search for. While the Weather tile is on the screen, it also sends the coordinates of the
place every 30 minutes. It sends nothing else about you. Without a place, nothing goes over the network.

## Start

| Row | What it does |
|---|---|
| Start with Windows, minimized | The app starts minimized when you sign in, and the screen shows the values from then on. This is a shortcut in your Startup folder, and nothing goes into the registry. It works only for the installed app. |
| When the app closes | The screen goes dark, or keeps the last picture it had. |
| Run in the background now | Minimizes the app. The screen goes on showing the values, and the controller belongs to your games again. The app acts only while its window is in front. Open it again from the taskbar or the portal. |
| The app's log | Shows the log in the pane. The d-pad scrolls it, and **B** goes back. |

## Install it on its own

The portal installs it. To install it on its own, download `wp-smart-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-smart-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-smart-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-smart-v<x.y.z>\install.ps1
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
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-smart\app\` | The program, `Smart-Screen.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-smart\windows-portable-smart.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-smart.ini` | The settings |
| `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Smart Screen.lnk` | Start with Windows, while it is on |
| `Pictures\Smart Screen\`, `Documents\Smart Screen\` | The pictures and reports you saved. The app never removes them. |
