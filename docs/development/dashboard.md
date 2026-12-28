<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<span class="page-icon">:material-view-dashboard-outline:</span>

# Dashboard

**Nexus Dashboard** (`dev/dash/`) is the door to the tools for working on the suite. Its tiles start the development
apps of the checkout, each in a window of its own. The **Test local apps** tab starts the portal, the apps and the
wiki from the checkout.

A development app runs from the checkout it lives in. It is not in a release, and the portal does not install it. All
of them are called Nexus, with one design and one icon.

## Start it

Run these lines in PowerShell at the root of the repository, with [the venv](index.md#set-up-and-test) in place:

```powershell
# Open it
dev\dash\run.ps1
# Add it to the Start menu and the Desktop. With --no-desktop-shortcut, to the Start menu only
powershell -ExecutionPolicy Bypass -File dev\dash\install.ps1
# Remove both. With --purge, its settings too
powershell -ExecutionPolicy Bypass -File dev\dash\install.ps1 --uninstall
```

The installer copies nothing. The shortcuts start the app of this checkout. When you move the checkout, install again.

Each app below has a `run.ps1` of its own. All but Nexus Installer Tests and Nexus Sound Lab have an `install.ps1`
too, with the same options. An app keeps its settings in `%APPDATA%\<app id>\`, such as `%APPDATA%\nexus-dashboard\`.

## The window

| Key | Controller | What it does |
|---|---|---|
| Arrow keys | D-pad or left stick | Move to the next tile or button |
| Enter | A | Open the tile |
| Page Up and Page Down, or Q and E | LB and RB | Open the other tab |
| Esc | B | Close the dashboard |

The box at the bottom says what a click did, and where the log of the app is. The apps keep running when you close the
dashboard.

## The development apps

| Tile | What it does |
|---|---|
| **Release Tool** | Makes a release of the suite, step by step ([Releases](releases.md)) |
| **Dependencies** | Shows what the suite needs, what is missing and what has a newer version ([below](#deps)) |
| **Improvements** | Keeps the issues of every app ([below](#improvements)) |
| **Installer Tests** | Runs the installer tests one at a time ([below](#installer-tests)) |
| **Sound Lab** | Makes short sound effects for the windows ([below](#sound-lab)) |
| **Text Check** | Checks the spelling, the grammar and the style of the text ([below](#text-check)) |
| **Website** | Writes the suite's website and publishes it ([below](#website)) |

## The other tiles

- **Portal video tour** and **Apps video tour** record a tour from the real windows, without showing them. The videos
  go to your Videos folder. The portal's tour can also write the copy of [Portal Tour](../portal-tour.md). They need
  ffmpeg.
- **Convert icons** makes the icons of a category from your image, in every size. It copies them to the apps of that
  category. The image must be square.

## Test local apps

This tab shows the portal, every app and the wiki, as they are in the checkout. A click starts one, so you can try a
change before its release.

- When a portal is open already, the dashboard says so and starts no second one.
- An app that changes the device has an orange **!** on its icon, and asks first.
- When an app stops with an error, the end of its log shows below.
- The last icon serves the wiki, and opens it in the browser. It follows every save. With **Wiki on the network**
  checked, the other devices on your network can open it too.

The logs are in `%LOCALAPPDATA%\nexus-dashboard\`.

## Dependencies { #deps }

**Nexus Dependencies** (`dev/deps/`) shows what the suite needs on this PC. The left side has this PC, the emulators
of Game Loader and the other pins. The right side has the Python packages and the programs.

| Symbol | Meaning |
|---|---|
| Check | It is in order |
| Orange arrow | A newer version is out |
| Red warning | It is missing, broken or has a known vulnerability |
| Line | It is not here, and nothing needs it |
| Network | It could not be checked |

- The tools symbol in the header fixes what is missing and updates this PC. It shows every command first, and asks.
- The arrow button on a row updates that row alone.
- The pin button puts a newer version in the checkout, for the next release of the app. [The pinned
  versions](index.md#the-pinned-versions) says what it changes.
- The **i** on a row has all the words.

The installer also adds an hourly check that starts when you sign in. It shows a notification when something needs you.

## Improvements

**Nexus Improvements** (`dev/improvements/`) keeps the issues of every app of the suite. Three symbols at the top show
the lists, each with the number of its issues:

| Symbol | List |
|---|---|
| Ring | What is open |
| Check | What is done |
| Two sheets | What to copy to another suite |

The apps are at the left. Choose one to see its issues at the right.

- The plus adds an issue. Choose the app, type the issue, and add a note if you want one. Enter saves it.
- Check an issue when it is done. The app asks first, and keeps the date. Uncheck it to open it again.
- The number of an open issue is its priority. Drag an issue by its dots to move it.
- The **i** of an issue opens its note. The pen changes it.
- Right-click an issue to edit, format, move or delete it.

Every change is saved at once in `dev/improvements/issues.json`. The file is in git, so commit it as any other change.
The round arrow reads the file again.

### To copy

The owner's other suites share much of this code. They are bc250-windows, bc250-bazzite and ps5-bazzite. An
improvement that one of them can use goes in this list. Its note names the suites that need it and the files to copy.
Check it when every suite has it.

### The file

`issues.json` has a list of apps, each with its issues. `next` is the number of the next issue. An issue has these
values, and only the first two are always there:

| Value | What it is |
|---|---|
| `id` | Its number, which never comes back |
| `text` | The issue, with `**bold**`, `*italic*` and `~~strikethrough~~` |
| `note` | A longer text in Markdown |
| `tag` | The word at its right, such as the suite it is for |
| `copy` | `true` for an issue to copy to another suite |
| `done` | The day it was done |

## Installer tests

**Nexus Installer Tests** (`dev/itests/`) runs the scripts in `tools/installer-tests/` one at a time, and shows their
output and their result. A test installs an app in a temporary folder and removes it again. Nothing of yours is
touched.

## Sound Lab

**Nexus Sound Lab** (`dev/sounds/`) makes short sound effects for the windows, such as the tick when the focus moves.
Start from a preset, shape it with the sliders and save it as a WAV file.

## Text Check

**Nexus Text Check** (`dev/textcheck/`) runs `tools/text_check.py` on the whole suite, or on a file you choose. It
lists the files worst first. Choose a file to see each problem with its line. A word that is right but unknown goes in
`tools/text_check/words.txt`. The text never leaves your PC.

## Website

**Nexus Website** (`dev/website/`) writes [the suite's
website](https://robertotorino.github.io/windows-portable-suite/). It takes the apps from `portal/apps.toml` and the
words from `dev/website/nexus_website/copy.md`.

1. Add the line of a new app to `copy.md`. The window says when one is missing.
2. Press **Retake** when the portal's look changed.
3. Press **Preview** and read the page.
4. Press **Publish**. It writes the page in the checkout of the website, commits it and pushes it.
