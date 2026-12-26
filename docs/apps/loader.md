<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Game Loader](../images/apps/loader.webp){ .app-logo }

# Game Loader

Game Loader plays the games of your emulators from one place. You see your games, choose one and play. The emulator
stays out of sight.

It plays PSP games now, with PPSSPP. The other systems follow, one at a time. Until then, each of them keeps its own
manager.

Game Loader is on the [portal](../portal.md)'s **Gaming** tab. **A** on its tile installs it, and then opens it. It is
also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen.

## What you need

You need your own PSP games. They can be:

- Disc images of your UMDs (ISO, CSO or CHD)
- Memory stick games, each a folder with an `EBOOT.PBP`

Put them in `Games\PSP` in your user folder. Game Loader makes that folder. On an SD card, make `Games\PSP` yourself.
PSP games need no BIOS.

## Play a game

1. Choose a game with the d-pad or the left stick.
2. Press **A**, or tap the game twice.
3. To quit, hold **View**, **LB** and **RB** together for two seconds.

The first time, Game Loader downloads PPSSPP and then starts the game. The download is about 20 MB. The app checks it
before it unpacks it.

Your games show under tabs. **Recent** has the games you played last. Each system has a tab of its own. A page holds
twelve games. Move past the last game on the right for the next page.

A game shows its own picture. A game without one shows its title and its system. The strip under the games says when you
last played the chosen game.

When the chip stays above 90 °C for half a minute, a warning shows over the game.

| Button | What it does |
|---|---|
| D-pad, left stick | Move between the games |
| LB, RB | The tab to the left or right |
| A | Play the game |
| X | The game's details |
| Y | Look for new games |
| ☰ (Menu) | The Emulators page |
| B | Back to the games |
| ⧉ (View) | Exit the app |

Every entry in the row at the bottom also works by touch.

## Details of a game

**X** shows the game's number, its version, how long you played it and where its file is.

**Y Remove game** deletes the game from the device. The first press says what goes and how big it is. A second press
within five seconds deletes it. Your saves stay.

## Emulators

**☰** shows each emulator with its state:

| State | Meaning |
|---|---|
| Ready | You can play. |
| Not installed | It installs with the first game you play. **A** installs it now. |
| Update | This version of Game Loader brings another version. **A** installs it. |

**X Saves** counts your saves and save states. **Y Remove** takes the emulator away on a second press. Your games and
saves stay.

There are no emulator settings here. Game Loader sets what matters itself. For PPSSPP it turns off one thing, the
notice of a newer version, because a new PPSSPP comes with Game Loader. The rest is PPSSPP's own choice.

## PPSSPP Manager

Game Loader and [PPSSPP Manager](ppsspp.md) use the same PPSSPP. So your saves are in both, and a setting you changed in
PPSSPP Manager stays. Removing PPSSPP in one app removes it for the other too.

Game Loader does not use Steam. Games that PPSSPP Manager put in Steam stay there, and still work while PPSSPP Manager is
installed.

## When a game does not start

The strip under the games says why. The log has more, see [Files](#files).

- **PPSSPP is already open:** close it first, then start the game.
- **The game is no longer there:** its file was moved or deleted, or its SD card is out. Press **Y**.
- **It stopped right after its start:** try another game. When that one works, the file of the first is likely damaged.

## Install it on its own

The portal installs it. To install it on its own, download `wp-loader-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-loader-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-loader-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-loader-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The log, the list of games, PPSSPP and your saves stay. |
| `--uninstall --purge` | Also remove the log and the list of games. PPSSPP and your saves stay. |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\app\` | The program, `Game-Loader.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\games.json` | The list of your games, with when you played them |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\pictures\` | The games' own pictures |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\windows-portable-loader.log` | The log |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-ppsspp\emulator\` | PPSSPP, with your saves in `memstick\` |
