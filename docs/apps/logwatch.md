<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Logwatch](../images/apps/logwatch.webp){ .app-logo }

# Logwatch

Logwatch keeps the logs of Windows, the suite's apps and the games in one place, and finds what went wrong in them. A
game that closed by itself, a handheld that switched off or a black screen leaves a line somewhere. Logwatch shows that
line, and what happened in the minute around it.

Everything stays on the handheld, and Logwatch sends nothing.

Logwatch is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then
opens it. It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and **⧉**
(View) exits it.

## Turn it on

1. Go to the **Recorder** card.
2. Press **A**. The card then says **On**.

From then on the recorder runs in the background, also when Logwatch is closed. Windows starts it when you sign in. The
first time, it also reads what Windows wrote in the last 7 days. That takes a few minutes, and after that it uses almost
nothing of the processor.

The recorder has the rights of your own account, and needs no administrator. A few logs are for administrators only, such as
Windows' Security log. Those are not in Logwatch.

## The window

Five cards are on the left: **Findings**, **Search**, **Recorder**, **Ignored** and **Settings**. The pane of the focused
card is beside them. The d-pad or the left stick moves the amber focus, and everything works by touch too.

- **A** opens the pane, or does what the focused row says.
- **Y** looks again. The window also does that by itself every 10 seconds.
- **B** goes back, and **⧉** (View) exits the app.
- **☰** (Menu) opens the information of the pane.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

## Findings

A finding is a line that says something went wrong. The same one is there once, with its newest time and how many times it
came.

| Finding | What it means |
|---|---|
| Crashed in *a file* | A program ended by itself. The file is where it happened, which is often a part of the graphics driver or of the game. |
| Ended with error *0x…* | A program ended with an error of Windows. `0xC0000005` is a crash. |
| Stopped responding | A program in front did not answer for 10 seconds. The next line of that program says how long it took, or how it ended. |
| Stopped responding and was closed | A program hung, and Windows or you closed it. |
| Stopped without a normal shutdown | The handheld went off or restarted at once. After a blue screen, or when the power button was held, the finding says so. An empty battery can be the reason too. |
| Blue screen *0x…* | Windows stopped, with this code. |
| GPU timeout | The graphics driver did not answer in time. The screen went black for a moment, and a game often closes. |
| The hardware reported an error | The processor saw an error in the hardware (WHEA). |
| Missing DLL, or a runtime it needs is missing | A program did not start because a file is not there. [Upscale & Runtimes](upscale.md) has most of them. |
| The drive reported an error, or the file system is damaged | Look at the drive with [SSD Check](ssd.md), and make a copy of your saves. |
| The service stopped by itself | Windows ended a part of itself that sound, Bluetooth or the network needs. Restart the handheld when one of them does not work. |
| The network was gone | The connection fell away while the handheld was awake, and came back. The line says after how many seconds. |
| A Bluetooth device dropped out | A controller or a headset lost its connection. Its battery can be empty. |
| The memory is almost full | Windows ran out of memory. Close other programs, or let Windows choose the size of its page file. |
| An update was not installed | Windows Update failed on an update. It tries again by itself. |
| A test failed | 3DMark stopped a test. The reason that 3DMark gives is behind it. |
| The installer ended with code *n* | An installer did not finish. You can have closed it yourself. |
| The emulator stopped by itself | An emulator of [Game Loader](loader.md) wrote that it gave up. |

**A** on a finding opens **Search** with every line from one minute before it to one minute after it.

## Search

The first row is the field. **A** opens it with Windows' touch keyboard, and **Enter** searches. A part of a word is enough,
and with more words each of them has to be in the line. Double quotes keep a phrase together. With an empty field, every line
is there.

- **LB** and **RB** choose the log: All, Windows, Apps, Games or Network.
- **X** opens the filter. It has the period, the level, and whether the same lines are there once.
- **A** on a line shows all of it. From there you can see the lines around it, or leave it out from now on.

Your name, the name of the handheld, network addresses, serial numbers, passwords and keys are masked on the screen. The
files on the disk have the lines as they came.

| Level | Meaning |
|---|---|
| CRITICAL | Windows or a program stopped by itself |
| ERROR | Something failed |
| WARNING | Something may be wrong. Many of these are harmless. |
| INFO | Something happened |

Windows writes many errors that do no harm. An ERROR that is not among the findings is seldom a reason to worry.

## Recorder

The pane shows how many lines there are, how many of them are CRITICAL, ERROR and WARNING, and how much they take on the disk.

- **A** turns the recorder on or off. What was recorded stays.

| Log | What is in it | How often |
|---|---|---|
| Windows | The event logs that your account can read, the errors of PowerShell, the crash reports of Windows, and [what happens to the windows and the devices](#the-windows-the-screen-and-the-devices) | 5 seconds |
| Apps | The logs of the suite's own apps and the portal | 5 seconds |
| Games | What PCSX2, RPCS3, shadPS4, Vita3K and Xenia say went wrong. PPSSPP writes no log. | 10 seconds |
| Games | The log of 3DMark, and [the last lines of a program that failed](#the-last-lines-of-a-program-that-failed) | 30 seconds |
| Network | Which program connected to which address, and never what it sent | 15 seconds |
| Counters | The load, the temperatures, the power, the memory and the battery. Search does not show them. | 5 seconds |

While [Benchmark](benchmark.md) runs a series, the recorder only looks at Windows and at programs that fail.

### The windows, the screen and the devices

Windows writes in no log which window took the screen from your game. Logwatch does. It records:

- which program came to the front, was minimized or ended, and with which code
- a message that a program opens, with its words
- a program that does not answer
- the resolution, the refresh rate and the scale of the screen, when they change
- a sound output, a controller, a USB device or a Bluetooth device that came or went

It never records the title of another window, since that can be the page you read. A device that goes is a line and no
finding. The controls of a handheld also go for a moment, when it sleeps or when you change their mode.

### The last lines of a program that failed

A game or a store often writes the reason in a log of its own. Logwatch reads that log only when the program crashed, hung
or ended with an error, and keeps its last 40 lines. It does so for these:

- Shadow of the Tomb Raider, Rise of the Tomb Raider and Far Cry 6
- Steam, GOG Galaxy, Ubisoft Connect and the Epic Games Launcher
- an installer, from the logs in your folder for temporary files

The log of a store can have the name of your account in it. Like everything in Logwatch, it stays on the handheld.

## Ignored

The lines you left out, as a known issue or as a false alarm. The number is how many times each of them came since. **A**
records a line again.

## Settings

**A** changes a row, and the recorder follows at once.

| Row | What it does |
|---|---|
| Logging | Full records everything. **From WARNING up** records only what may be wrong, without the network and the counters. |
| Windows, Apps, Games, Network, Counters | Records that log, or not |
| Retention | How long the lines stay, from 1 to 4 weeks. Above 1 GB the oldest days go sooner. |
| Message | Shows a message on the screen when something CRITICAL was recorded. It waits until your game is over. |
| Purge | Deletes everything that was recorded, after a question. The apps' own logs stay. |

## Install it on its own

The portal installs it. To install it on its own, download `wp-logwatch-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-logwatch-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-logwatch-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-logwatch-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download. An
update stops the recorder for a moment, and starts it again.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app and stop the recorder. The settings and the recorded lines stay. |
| `--uninstall --purge` | Also remove the settings, the recorded lines and the logs |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-logwatch\app\` | The program, `Logwatch.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-logwatch\days\` | The recorded lines, their index and the counters, each day in files of its own |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-logwatch\*.json` | How far each log was read, and how often an ignored line came |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-logwatch\windows-portable-logwatch.log`, `recorder.log` | The logs of the window and of the recorder |
| `%APPDATA%\windows-portable-suite\windows-portable-logwatch.ini`, `windows-portable-logwatch-ignored.json` | The settings, and the ignored lines |
| `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Logwatch Recorder.lnk` | Starts the recorder at sign-in, while it is on |
