<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Upscale Boost](../images/apps/upscale.webp){ .app-logo }

# Upscale Boost

Upscale Boost puts HelixSR, the DLSS-like upscaler for AMD graphics, in your games. An upscaler draws the game at a
lower resolution and enlarges the picture, for a higher frame rate.

[HelixSR](https://github.com/lonewolf0622/HelixSR) runs NVIDIA's DLSS upscaling network on AMD graphics. It takes
the place of the game's own AMD FSR 3.1 file, so you choose **AMD FSR** in the game. Upscale Boost does the rest:

- It gets HelixSR and builds its network on your handheld
- It puts HelixSR into your games, and takes it out again
- It sets HelixSR's settings

The app is the BC250 Bazzite Suite's BC-250 Upscaler Manager, made for a Windows handheld.

Upscale Boost is on the [portal](../portal.md)'s **Gaming** tab. **A** on its tile installs it, and then opens it.
It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

Whether HelixSR helps, and how much, depends on the game and the graphics chip. You can report a problem at
[HelixSR](https://github.com/lonewolf0622/HelixSR/issues). Add the game's `helixsr.log`, which is next to HelixSR's
DLL in the game's folder.

## What you need

- **A game with AMD FSR 3.1** as a DLL of its own. That is `amd_fidelityfx_upscaler_dx12.dll` or
  `amd_fidelityfx_dx12.dll`. A game with only DLSS, XeSS or FSR 2 can use HelixSR through [OptiScaler](#optiscaler).
- **About 1.5 GB of free space** while HelixSR is built, and an internet connection.
- **Steam**, to find your games and start them. Without Steam you can add a game's folder yourself.

It needs no administrator. Everything runs as your own user, and you can change the games in Steam's folder.

## The screen

Five cards are on the left: **HelixSR**, **Games**, **Deployments**, **Settings** and **Log**. The right side, the
pane, shows what the focused card does. The d-pad or the left stick moves the amber focus.

The row at the bottom lists every action with its button, such as **A Get HelixSR**, **A Run with HelixSR** and **A
Change**. Press the button, or tap the entry.

- **B** goes back to where you came from, and from a pane to its card.
- **⧉** (View) exits the app.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

No button is ever grayed out. When a button cannot do its job now, press it and a box says why.
Some actions ask for a second press within five seconds. The entry says **Press again** meanwhile.

## HelixSR

The app keeps one built copy of HelixSR, the **payload**, and puts that in your games. The pane shows:

- The payload's version, whether its network is built, and whether it has OptiScaler
- The newest HelixSR release on GitHub
- The version to get
- Where NVIDIA's DLL comes from
- The newest lines of the build's output

**A Get HelixSR** gets the newest HelixSR 2.x release and builds it. **A** on the HelixSR card does the same. It
goes in three steps:

1. The app downloads the release from GitHub and checks it against the SHA-256, the checksum that GitHub publishes
   for it.
2. It downloads what HelixSR's own setup (`helixsr-setup.ps1`) asks for and is not here yet, and checks each file.
3. It runs HelixSR's own builder (`setup\helixsr_setup.py`), unchanged and without a window. The result becomes the
   payload.

The downloads of the second step are:

- NVIDIA's DLSS 310.7.0 DLL (59 MB), from NVIDIA's GitHub and under NVIDIA's license. The app deletes it after the
  build.
- Python with numpy
- Microsoft's DirectX Shader Compiler

This takes a few minutes. The pane counts the megabytes and shows the builder's output, and the log keeps all of it.
**X Cancel** stops it. When the payload already has that version, **A** asks for a second press.

The other buttons:

- **Y Check now** asks GitHub for the newest HelixSR. The app also asks at every start. You can turn that off on the
  **More** tab of the Settings card. A newer HelixSR shows as a red dot on the HelixSR card.
- **LB** switches the version to get, between the latest release and **HelixSR 1.8.1**. HelixSR's developer
  recommends 1.8.1 when the latest one does not work for you. It also brings OptiScaler, which the payload keeps
  when you switch back.
- **RB NVIDIA's DLL** opens a page to choose where NVIDIA's DLL comes from.
- **LT Import** takes a HelixSR release you built yourself. Open its folder in the browser and press **X**, or press
  **A** on its zip. The first place in the list is the newest release the app built. The app copies only HelixSR's
  own files.

NVIDIA's DLL can come from three places. A copy on your device saves the download.

- **Download it from NVIDIA** is the default.
- **Y Find in Steam** looks for a copy in a game you own. It lists only files with the exact checksum that HelixSR
  asks for.
- **Pick a file** takes a file you choose.

The app works with HelixSR 1.x and 2.x. When a later major version is out, the **Latest release** row names it. The
app then keeps getting the newest release it supports.

HelixSR's own setup also installs HelixSR into every game it finds, and builds frame generation. The app does
neither. Your games change only when you use the Games and Deployments cards.

The payload contains NVIDIA's software, so it is only for your own device. The app never shares or uploads it.

## Games

The list has every Steam game on the handheld, also those on an SD card, and the folders you added. The app looks in
each game for an FSR 3.1 DLL. The games that have one come first, with HelixSR's state:

| State | Meaning |
|---|---|
| **Not installed** | HelixSR is not in the game. |
| **HelixSR 2.0.0 installed** | HelixSR is in the game, with its version. For an older build it says which version **is available**. |
| **The game put its own DLL back** | This happens after a game update, or after Steam's file check. |

**☰ Info** says where the game's DLL is.

- **A Run with HelixSR** puts HelixSR in the game and starts the game through Steam. It changes the game only when
  HelixSR is missing, older, or replaced by the game's own DLL. The first time for a game, it asks for a second
  press. It does nothing while the game runs. Choose **AMD FSR** in the game's graphics settings.
- **A Put HelixSR in** shows on a folder you added. It does the same without starting the game. Start the game as
  you always do.
- **Y Go back** takes HelixSR out and gives the game its own DLL back, on a second press.
- **X OptiScaler** is for a game without FSR 3.1, see [OptiScaler](#optiscaler).
- **LB Add a folder** opens the browser. Open a place, then the game's folder, and press **X**.
- **RB Take off the list** shows on a folder you added. The game itself stays as it is.
- **LT Rescan** looks through every game again.

The app keeps the game's own DLL beside HelixSR as `.original.dll`. A newer HelixSR never replaces that copy, so
**Go back** always gives you the game's own file.

## Deployments

This card lists every place where the app put HelixSR, with its state now:

| State | Meaning |
|---|---|
| **In place** | HelixSR is there. |
| **Older build** | The payload is newer. |
| **Newer build** | The payload went back to 1.8.1. |
| **Original restored** | The game's own DLL is back. |
| **Network files missing** | Files of HelixSR's network are gone. |
| **Only the backup is left** | HelixSR is gone, and the game's own DLL is there only as the backup. |
| **Removed** | HelixSR is gone. |
| **Folder gone** | The game's folder is gone. |

**☰ Info** says the place, the version and when the app put it there.

- **RB Update older games** puts the payload's HelixSR into every game that has an older build or its own DLL back.
  The game's `helixsr.ini` and its backup stay as they are. The app skips a game that is running. After **Get
  HelixSR**, **☰ Info** on the HelixSR card says when there are such games.
- **Y Go back** takes HelixSR out there, on a second press. For an OptiScaler folder, it takes OptiScaler out too.
- **X Forget** removes the line from the list, on a second press. It does not touch the game.

## OptiScaler

Use OptiScaler for a game without FSR 3.1 that has DLSS, XeSS, FSR 2 or FSR 3.0.
[OptiScaler](https://github.com/OptiScaler/OptiScaler) hands the upscaling of the game to an FSR 3.1 DLL, and
HelixSR is that DLL. **X** on a game in the Games list opens its page. **A** changes the row with the focus:

- **OptiScaler beside the game's .exe** installs OptiScaler with `fakenvapi` and points its `OptiScaler.ini` at
  HelixSR.
- **Second upscaler** adds another FidelityFX upscaler DLL, for example AMD's `amd_fidelityfx_upscaler_dx12.dll`
  with FSR 4. **A** picks the file in the browser, and **A** again takes it out. The app adds it as
  `amd_fidelityfx_upscaler_dx12.amd.dll`. OptiScaler's FFX Upscaler menu then lists its upscalers after HelixSR.
- **Write helixsr.ini** adds the settings of the Settings card.

The first row needs a payload that has OptiScaler. HelixSR 1.7.0 to 1.8.1 bring it, so get 1.8.1 once, and the
payload keeps it. OptiScaler goes in as `dxgi.dll`, or under the name of an OptiScaler the game already has. The app
keeps a file it replaces in the folder `backup` of the HelixSR folder. Windows loads OptiScaler from the game's
folder by itself, so you need no launch options.

Then play the game:

1. Press **X Put HelixSR in**. It writes HelixSR, under both FidelityFX names, into the folder `HelixSR` in the
   game's folder. When it also installs OptiScaler, it asks for a second press.
2. Start the game and choose **DLSS**. OptiScaler's menu (Insert) shows FSR HelixSR.

You can also install OptiScaler yourself. **LB Copy lines** then copies the lines for its `OptiScaler.ini`, and you
paste them there.

**Y Go back** takes out the folder and OptiScaler, and puts back what they replaced.

## Settings

HelixSR reads its settings from the file `helixsr.ini` next to its DLL. Every setting has a default. The pane has
three tabs, **Sharpening**, **Model E** and **More**. **LB** and **RB** step through them, or tap one.

**A** on a row steps to its next value and saves it at once in the payload's `helixsr.ini`. From then on, every game
you put HelixSR in gets these settings. The app keeps HelixSR's own comments in the file and skips a value that
HelixSR cannot use. It does not show settings that the payload's HelixSR does not have.

- **Y Apply to a game** writes the settings into a game that already has HelixSR. Press **A** on the game. HelixSR
  reads them the next time the game starts.
- **X Defaults** sets every setting to HelixSR's default, on a second press.

| Tab | Settings |
|---|---|
| Sharpening | Mode (up to HelixSR 1.7), Sharpener (off, nvidia or rcas), Sharpness, Use the game's slider, Motion adaptive, Motion threshold, Motion limit, Motion reduction |
| Model E | Model E network, Network (up to HelixSR 1.7), Invert jitter, Invert motion vectors, Motion vector front end |
| More | helixsr.log, Forwarding DLL, Second upscaler, Look for a new HelixSR at start |

The **information icon** says what each setting of the tab does.

## Log

The pane shows where the app keeps HelixSR, and the newest lines of the app's log. The log has every download, the
builder's output and every game the app changed. **A View log** shows the whole log in the pane, and so does a tap
on the pane. The d-pad scrolls it, and **B** goes back.

## Install it on its own

The portal installs it. To install it on its own, download `wp-upscale-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-upscale-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-upscale-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-upscale-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the log and HelixSR stay. |
| `--uninstall --purge` | Also remove the settings, the log and HelixSR |

Uninstalling never changes a game. A game that still has HelixSR keeps its `.original.dll`. To put the game's own
DLL back later, install the app again and press **Y Go back** on the Games card.

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\app\` | The program, `Upscale-Boost.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\windows-portable-upscale.log` | The log |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\payload\` | The payload. It is HelixSR's DLL and its `helixsr.ini`, and OptiScaler when a release brought it. |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\work\` | The downloaded releases, and the newest one built |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\HelixSR\` | Python with numpy and the shader compiler, for HelixSR's builder |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-upscale\deployments.json` | Where HelixSR was put |
| `%APPDATA%\windows-portable-suite\windows-portable-upscale.ini` | The settings, such as the version to get, NVIDIA's DLL and the folders you added |

A game's folder has:

- HelixSR's DLL, under the name of the game's DLL
- The game's own DLL, as `*.original.dll`
- `helixsr.ini` and `helixsr.log`
- With OptiScaler, the folder `HelixSR`
