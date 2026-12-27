<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Game Loader](../images/apps/loader.webp){ .app-logo }

# Game Loader

Game Loader plays the games of your emulators from one place. You see your games, choose one and play. The emulator
stays out of sight.

It plays PS2 games with PCSX2, PSP games with PPSSPP, PS3 games with RPCS3, PS4 games with shadPS4, PS Vita games
with Vita3K and XBOX 360 games with Xenia.

Game Loader is on the [portal](../portal.md)'s **Gaming** tab. **A** on its tile installs it, and then opens it. From
then on, **RT** in the portal opens it from every page. It is also in the Start menu, in the **Windows Portable Suite**
folder. It opens full screen.

## What you need

You need your own games. Put them in the folder of their system, in your user folder:

| System | Folder | Games |
|---|---|---|
| PS2 | `Games\PS2` | Disc images (ISO, CHD, CSO, ZSO or GZ) |
| PSP | `Games\PSP` | Disc images (ISO, CSO or CHD), or folders with an `EBOOT.PBP` |
| PS3 | `Games\PS3` | Disc games copied from your own discs, or `.pkg` files with their `.rap` license |
| PS4 | `Games\PS4` | Dumped game folders with an `eboot.bin`, or `.pkg` files |
| PS Vita | `Games\Vita` | `.vpk` or `.zip` files, dumped game folders, or `.pkg` files |
| XBOX 360 | `Games\XBOX360` | Disc images (ISO or ZAR), unpacked discs with a `default.xex`, or Games on Demand and Arcade packages |

Game Loader makes these folders. On an SD card, make them yourself.

**PS2 games need a BIOS.** It comes from your own PS2. PCSX2's page on the
[BIOS](https://pcsx2.net/docs/setup/bios) says how to dump it. Put the dump in `Games\PS2\BIOS`, with the files that
came with it. Game Loader gives it to PCSX2. PSP and XBOX 360 games need no BIOS.

**PS3 games need the firmware.** Download `PS3UPDAT.PUP` from
[Sony's page](https://www.playstation.com/en-us/support/hardware/ps3/system-software/) and put it in `Games\PS3\Firmware`.
RPCS3 gets it with the first game. That takes a minute or two.

**PS Vita games need the firmware.** Vita3K installs it from two files, which you download from Sony:

- [The system software](https://www.playstation.com/en-us/support/hardware/psvita/system-software/)
- [The font package](http://dus01.psp2.update.playstation.net/update/psp2/image/2019_0924/sd_8b5f60b56c3da8365b973dba570c53a5/PSP2UPDAT.PUP?dest=us)

Both files are named `PSP2UPDAT.PUP`. Rename one, and put both in `Games\Vita\Firmware`. Vita3K gets them with the first
game. That takes a minute or two for each file.

**Some PS4 games need system modules.** Those are `.sprx` files from the firmware of your own PS4. Put them in
`Games\PS4\Modules`. shadPS4 gets them with the next game. Many games play without them.

**PS3, PS4, PS Vita and XBOX 360 games need Microsoft's Visual C++ runtime.** Steam and most games install it
already. When it is missing, Game Loader says so. Then install
[vc_redist.x64.exe](https://aka.ms/vs/17/release/vc_redist.x64.exe) from Microsoft.

Keep an XBOX 360 package in the folders the console made for it, such as `4D5307E6\00007000`. Game Loader finds it by them.

## Play a game

1. Choose a game with the d-pad or the left stick.
2. Press **A**, or tap the game twice.
3. To quit, hold **View**, **LB** and **RB** together for two seconds.

The first time, Game Loader downloads the emulator of that system and then starts the game. The download is about 4 to
37 MB. The app checks it before it unpacks it.

In a PS2 game, **View** and **Menu** together also end the game. In a PS4 game they open shadPS4's own quit window.

Your games show under tabs. **Recent** has the games you played last. Each system has a tab of its own. A page holds
twelve games. Move past the last game on the right for the next page.

PSP, PS3, PS4 and PS Vita games show their own picture. A PS2 disc has none, so the tile shows the title and the system. The title
comes from PCSX2's own list, once PCSX2 is installed. An XBOX 360 game also shows its title and its system. The strip
under the games names the chosen game. A clock beside it says when you last played it.

Game Loader uses symbols where it can. The words are behind **Info**, the **i** at the top right:

| Symbol | Meaning |
|---|---|
| Exclamation mark | Something is missing first, such as the BIOS or the firmware |
| Arrow into a tray | Not installed yet, or downloading |
| Two turning arrows | Game Loader is at work |
| Two arrows that stand still | Another version of the emulator is ready to install |
| Check mark | Done, or ready |
| Waste bin | What a second press deletes, or what is gone |
| Folder | No games in this tab yet. **X Info** says where to put them. |
| ⧉ LB RB and a power sign | The buttons to hold to quit a game |
| Dots at the top right | The pages of the tab, with the page you see in amber |

When the chip stays above 90 °C for half a minute, a warning shows over the game.

| Button | What it does |
|---|---|
| D-pad, left stick | Move between the games |
| LB, RB | The tab to the left or right |
| A | Play the game |
| X | The game's details, or Info in a tab without games |
| Y | Look for new games |
| ☰ (Menu) | The Emulators page. On that page and on the details of a game: Info |
| B | Back to the games |
| ⧉ (View) | Exit the app |

Every entry in the row at the bottom also works by touch.

## PS3 games

A disc game is a folder with the file `PS3_DISC.SFB` and the folder `PS3_GAME`. It plays from where it is.

A `.pkg` file is a game bought digitally, an update or an add-on. RPCS3 installs it in its own storage first. A package that
is not installed yet has the arrow into a tray, and the name of its file. **A** installs a game and then starts it. A large game takes minutes. An update or
an add-on only installs. Install the game before its update.

Put the `.rap` license of a game beside its `.pkg`. RPCS3 gets it before the game.

The first start of a game can take minutes, because RPCS3 prepares it for the device. PS3 games ask a lot of a handheld.
RPCS3's [compatibility list](https://rpcs3.net/compatibility) shows how each game runs.

## PS4 games

A dumped game is a folder with the file `eboot.bin`. It plays from where it is.

A `.pkg` file is a packed game or an update. Game Loader unpacks it first, in a folder beside the file. A package that is
not unpacked yet has the arrow into a tray. **A** unpacks a game and then starts it. A large game takes minutes, and needs its own
size in free space.

An update shows as a tile of its own, such as **Iron Tide (update)**. **A** unpacks it, and the tile goes away. Unpack the
game before its update. Game Loader does not unpack add-ons.

shadPS4 is young, and many games do not run yet. Its [compatibility list](https://shadps4.net/compatibility/) shows how each
game runs.

## PS Vita games

Vita3K plays only what it has installed in its own storage. A game in `Games\Vita` that it has not installed yet has the
arrow into a tray. **A** installs the game and then starts it. A large game takes minutes.

A `.pkg` file also needs its license key, a zRIF. That is a long line that starts with `KO5i`. Copy the key on the device,
then press **A** on the game. Game Loader takes the key from the clipboard and does not keep it.

An update or an add-on shows as a tile of its own, such as **Lumines (update)**. **A** installs it, and the tile goes away.

## Get the space back

The files of a PS Vita game, and the `.pkg` files of a PS3 or PS4 game, stay where you put them when the game is installed. The
emulator does not need them anymore. To delete them, press **X** on the game for its details, then **X Delete install
files** twice. The game stays.

## Details of a game

**X** shows the game's number, its version, how long you played it and where its file is.

**Y Remove game** deletes the game from the device. The first press shows what goes and how big it is. A second press
within five seconds deletes it. Your saves stay. The title updates and add-ons of an XBOX 360 package stay too.

For a PS3, PS4 or PS Vita game, its updates, its add-ons and the files it was installed from go too. For a PS4 game, the
mods beside it go as well. Your licenses stay.

## Emulators

**☰** shows each emulator with its state. **☰ Info** says it in words for the chosen one.

| Symbol | Meaning |
|---|---|
| Check mark, with a version | You can play. |
| Exclamation mark, BIOS | Put the BIOS of your PS2 in `Games\PS2\BIOS`. |
| Exclamation mark, firmware | Put the firmware in `Games\PS3\Firmware` or `Games\Vita\Firmware`. |
| Exclamation mark, Visual C++ runtime | Install it from Microsoft, see [What you need](#what-you-need). |
| Arrow into a tray | Not installed. It installs with the first game you play. **A** installs it now. |
| Two arrows, with a version | This version of Game Loader brings another version. **A** installs it. |

**X Saves** counts your saves and save states. For the PS2 it counts the memory cards. For the
PS4, the PS Vita and the XBOX 360 it counts the games with saves. For the PS4 it also counts the system modules. **Y Remove** takes the emulator away on a second press. Your
games and saves stay.

There are no emulator settings here. Game Loader sets what matters itself, and the rest is the emulator's own choice:

- **PCSX2:** no setup wizard, no updates of its own, no question when a game ends and no mouse pointer in a game. The
  first controller is player 1. The resolution is 3x the PS2's own, about 1080p.
- **PPSSPP:** no notice of a newer version. PPSSPP itself can install the PSP firmware from your game disc at the first
  start. You see a progress bar then.
- **RPCS3:** games full screen, no welcome window, no updates of its own and no question when a game ends. The first
  controller is player 1. RPCS3 does not tell Discord what you play. The resolution stays the PS3's own, 720p.
- **shadPS4:** games full screen, no question about older saves at the first start, and **View** and **Menu** together open
  its quit window. The rest is shadPS4's own default.
- **Vita3K:** games full screen, no welcome window, no updates of its own and no question when it closes. The resolution is
  2x the PS Vita's own, about 1080p. Vita3K does not tell Discord what you play.
- **Xenia:** a profile named Player, when you have none. A game saves only to a profile. The profile stays on the device.
  Xenia does not tell Discord what you play. It closes when you quit a game from the game's own menu.

A newer emulator comes with a newer Game Loader.

## When a game does not start

A box says why. **B** closes it. The log has more, see [Files](#files).

- **PS2 games need the BIOS:** see [What you need](#what-you-need).
- **PS3 or PS Vita games need the firmware:** see [What you need](#what-you-need).
- **A PS3 game has no valid PS3_DISC.SFB:** copy that file from the disc too, beside `PS3_GAME`.
- **A PS3 game could not be installed:** the `.pkg` file may be damaged or not complete.
- **A PS4 game could not be unpacked:** the `.pkg` file may be damaged or not complete, or the drive is full.
- **A PS4 game stops right after its start:** it may need the system modules, or it does not run in shadPS4 yet.
- **A PS Vita game could not be installed:** the file may be damaged, or the license key is for another game.
- **The Visual C++ runtime is missing:** see [What you need](#what-you-need).
- **The emulator is already open:** close it first, then start the game.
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
| `--uninstall` | Remove the app. The log, the list of games, the emulators and your saves stay. |
| `--uninstall --purge` | Also remove the log and the list of games. The emulators and your saves stay. |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\app\` | The program, `Game-Loader.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\games.json` | The list of your games, with when you played them |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\pictures\` | The games' own pictures |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-loader\windows-portable-loader.log` | The log |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-pcsx2\emulator\` | PCSX2, with your saves in `memcards\` and `sstates\` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-ppsspp\emulator\` | PPSSPP, with your saves in `memstick\` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-rpcs3\emulator\` | RPCS3, with the firmware in `dev_flash\` and your installed games and saves in `dev_hdd0\` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-shadps4\emulator\` | shadPS4, with your saves in `user\home\` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-vita3k\emulator\` | Vita3K, with your firmware, games and saves in `portable\` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-xenia\emulator\` | Xenia, with your profile and saves in `content\` |
