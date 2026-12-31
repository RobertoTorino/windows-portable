<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Benchmark](../images/apps/benchmark.webp){ .app-logo }

# Benchmark

Benchmark measures how fast a game runs on your handheld. It starts the game's own benchmark six times by itself, and keeps
the frame rates with the power and the temperatures. Then it compares two series: Silent with Turbo, the battery with the
charger, or an old graphics driver with a new one. It does the same with the scores of 3DMark Steel Nomad and Geekbench 7.

Benchmark is on the [portal](../portal.md)'s **Gaming** tab. **A** on its tile installs it, and then
opens it. It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and **⧉**
(View) exits it.

!!! warning "It changes the graphics settings of the game"
    Each series writes the same settings into the game: 1920 x 1080, High, no VSync, no ray tracing and no upscaling. Your own
    graphics settings of that game are gone afterward. Set them again in the game, or write them down first.

## The games

| Game | From | What it gives |
|---|---|---|
| Shadow of the Tomb Raider | GOG or Steam | The average and the lows |
| Cyberpunk 2077 | GOG or Steam | The average and the lows |
| Far Cry 6, the free trial | Ubisoft Connect | The average only |

Install the game yourself, and start it once before the first series. Then the game has its settings, and has asked what it
wants to know. Set the game to English: Benchmark knows its screens by their English words.

## The tests with a score

These two test the graphics without a game. They give a score in points, and more points is faster. Their free versions are
enough.

| Test | From | What it measures |
|---|---|---|
| 3DMark Steel Nomad | Steam, also as the free demo, or [benchmarks.ul.com](https://benchmarks.ul.com/3dmark) | It draws a heavy scene, as a game does |
| Geekbench 7 | [geekbench.com](https://www.geekbench.com/) | The GPU calculates, with Vulkan |

Install them yourself, and start each of them once. They change no settings of a game.

!!! warning "Geekbench puts your scores on the internet"
    The free version of Geekbench 7 sends every result to geekbench.com, where everyone can see it, with the model of your
    handheld. It does not work without the internet. Benchmark says so before the start.

**3DMark Steel Nomad**: Benchmark opens 3DMark, reads the screen to find the **Run** button and presses it. It reads the score from
the name of the file that 3DMark saves, and does not open that file. The picture of the screen is deleted right after it is read.

On a handheld, 3DMark can show **Steel Nomad Light** first. That is another test, with other scores, so Benchmark does not start it.
You hear the warning sound then. Choose **Benchmarks** and **Steel Nomad** in 3DMark, and press **Run**. The other runs start by
themselves.

**Geekbench 7**: it runs without a window of its own, and Benchmark stays on the screen. Leave the handheld alone all the same.

Benchmark keeps the version of the test with each series. Two versions do not always give the same score, and Compare says so
when they differ. A series stops when the test was updated in the middle of it.

## Run a series

1. Choose the mode of the handheld first, in Armoury Crate or with the portal's
   [Performance Mode page](../portal.md#the-performance-mode-page).
2. Go to the **Games** card and choose the game with **A**.
3. Read what is not right yet, if there is anything, and press **A** on **Start**.
4. Put the handheld down until the window is back. That takes 20 to 35 minutes for a game, and 10 to 20 for a test.

Before the start, Benchmark says when something makes the numbers unfair. You can start anyway. It looks at these:

- The screen is not at 1920 x 1080, for a game
- The battery is under 40 %, without the charger
- The battery saver is on
- Game Bar records in the background

The first run warms the game and the handheld up, and does not count. The result is the average of the other five. The mode, the power and the driver
have to stay as they were at the start. When one of them changes, the series stops. It also stops when the battery is under
20 %, or when a Windows update waits for a restart.

### When a run does not start by itself

Benchmark presses the keys of the menus, and looks at the screen before each of them. An update of the game can change a
menu. Then you hear a warning sound every 10 seconds. Start the benchmark in the game yourself, and the series goes on from
there. The steps are in Benchmark's own window. Any button stops the sound.

### Stop, and go on later

**A** on the **Run** card stops a series, after the run that goes on or at once. The runs that count stay. The game has a
triangle on **Games** then, and **A** goes on with the runs that are left. The same goes for a game that hung, or a handheld
that restarted.

### When the handheld restarted

The next time you open Benchmark, it asks Windows what happened around the restart. That can be a blue screen, the power
button, an empty battery or the graphics driver. It can also be a program that restarted the handheld, such as Windows
Update. The answer is behind **Info** of the Games card. It is also in the box of the series on **Results**, and in a file beside the series.

## The window

Four cards are on the left: **Games**, **Run**, **Results** and **Compare**. The pane of the focused card is beside them. The
d-pad or the left stick moves the amber focus, and everything works by touch too. The app uses symbols where it can, with the
words behind **Info**. See [The symbols](../portal.md#the-symbols).

| Number | What it is |
|---|---|
| Average | The average frame rate of a run |
| 1% low, 0.1% low | The frame rate of the slowest frames. A low far under the average is a game that stutters. |
| FPS per watt | The average, divided by the power of the chip. Higher is better for the battery. |
| Score, Score per watt | The points of a test, and those points divided by the power of the chip |
| W | The power that the whole chip draws, so the processor and the graphics together |
| °C | The temperature of the GPU |

The power and the temperatures come from AMD's graphics driver. A handheld with another chip does not show them, and has no
FPS per watt.

## Compare

**X** on a row of **Results** chooses a series, and a second one of the same game goes beside it. Without a choice, Compare
shows the two newest series of the same game.

The numbers are the averages of the runs that count. A series of version 0.1.0 has four of them, and stays as it is.

The percentage is how much the second series differs from the first. It shows only when every run of one is faster than every
run of the other. If not, you see ≈, and the difference can be chance.

**X** shares the comparison. **A** chooses how:

- **Picture** saves it as a PNG on your Desktop. Explorer opens with the file selected, and can share it.
- **Copy** puts that picture on the clipboard, to paste it in a chat.
- **Web page** saves a page with more numbers on your Desktop.

The picture and the page have the name of the handheld's model, its driver and its BIOS. Your own name is not in them.

Change one thing at a time. A series on Turbo with a new driver says nothing about the driver when the other one was on
Silent.

## What it does not do

- It turns nothing off in Windows, and needs no administrator
- It has no games or tests of its own
- It sends nothing itself. Geekbench sends its scores, as [above](#the-tests-with-a-score)
- It does not change the mode of the handheld. That choice is yours

Its pictures of the menus come from another computer with the same games at 1920 x 1080. Menus can look different on your
handheld. Then you start the run by hand, as above.

## Install it on its own

The portal installs it. To install it on its own, download `wp-benchmark-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-benchmark-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-benchmark-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-benchmark-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the series and the log stay. |
| `--uninstall --purge` | Also remove the settings, the series and the log |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-benchmark\app\` | The program, `Benchmark.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-benchmark\windows-portable-benchmark.log` | The log |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-benchmark\runs\` | The series, with the frame times and the readings of their runs, `steps.log` with every key it pressed, and a `-restart-` file for each restart |
| `Desktop\Benchmark-<date>.png`, `.html` | A comparison that you saved. The app never removes it. |
| `%APPDATA%\windows-portable-suite\windows-portable-benchmark.ini` | The settings |
