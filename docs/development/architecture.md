<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<span class="page-icon">:material-sitemap-outline:</span>

# Architecture and consistency

Once you know one app of the suite, you know them all. Every app has the same folders, the same start, the same window
and the same installer. This chapter describes that structure, and names the test that guards each part.

[Windows Portable Test](../apps/test.md) is the model.

## Principles

- **One way to do a thing.** What more than one app needs is in `bc250_core`. An app holds only what is its own.
- **Made for the hands.** A window works with the controller, with touch and with a keyboard, on a screen of 1280 x 720.
- **Any Windows handheld.** The ROG XBOX Ally X is the first device. Read what the hardware reports, and never expect
  one model.
- **Symbols, not text.** A window shows a symbol where one can say it. The words are behind Info. When no symbol fits,
  a new one is drawn. The keys at the bottom keep their words.
- **What Windows reports comes from its own functions.** An app asks Windows through ctypes, or with one PowerShell
  query that answers in JSON. It never reads the text of a tool such as netsh, because that is in the language of
  Windows.
- **Nothing blocks the window.** A slow read runs beside the window.
- **Checked by a test.** A rule that a test can check has one.

## The app folder

The name of the folder is the app's key. The same key is in `portal/apps.toml`, in the release tag, in the installer
test and in the wiki chapter.

```
apps/<name>/
├── <package>/              the Python package
│   ├── __init__.py         the names, the version and INFO
│   ├── __main__.py         the start
│   ├── main_window.py      the window, on PortableWindow
│   └── ...                 the app's own modules
├── images/                 <app id>.webp (512 px) and <app id>-128.png
├── tests/                  conftest.py and test_*.py
├── install.ps1             install, update and uninstall, from a release
├── run.ps1                 start it from the checkout
├── requirements.txt        the Python packages it needs
├── requirements-dev.txt    the same, with pytest
├── VERSION                 the version
├── CHANGELOG               the history, newest first
├── LICENSE
├── .gitignore
└── README.md
```

`tools/tests/test_layout.py` checks this layout.

## The package

`__init__.py` holds the app's names, and nothing that needs Qt:

```python
APP_NAME = "Windows Portable Test"
APP_ID = "windows-portable-test"
EXE_NAME = "Windows-Portable-Test"      # the program's file name in a release
SUITE = "windows-portable-suite"
__version__ = "5.2.0"                   # equal to VERSION

INFO = AppInfo(app_id=APP_ID, name=APP_NAME, version=__version__, logo=LOGO_PATH, tag_prefix="wp-test-v",
               settings_org=SUITE, settings_ini=True)
```

`__main__.py` starts every app in the same steps:

1. `create_app()` sets the name, the icon and the suite's theme.
2. `instance.already_running()` shows the window that is open already, and the second start ends.
3. `applog.setup()` starts the log.
4. The window opens full screen, or in a window with `--windowed`.
5. `exec_app()` runs the app until it closes.

## Where an app keeps its files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\<app id>\app\` | The program |
| `%LOCALAPPDATA%\windows-portable-suite\<app id>\` | The log, and what the app saves |
| `%APPDATA%\windows-portable-suite\<app id>.ini` | The settings |

The suite keeps nothing in the registry. Benchmark writes there only what a game itself keeps there. A log never holds the user's name, because `applog.setup(private=True)` writes the
folders as `%LOCALAPPDATA%` and the like.

## The window

Every window has the suite's design, from `core/bc250_core/portable.py`. It is near black, with one amber for the
focus and the main action. The theme is `PORTABLE`. These are its main parts:

- `PortableWindow` is the window. It fills the screen it is on, moves the focus with the controller, and shows the
  keys at the bottom.
- `PortableHeader` has the name at the left, and the battery and the clock at the right.
- `Card` is a tile with a symbol and a few values. `Row` is a line of a list. `Pane` is a part of the page.
- `Pill` and `IconPill` are buttons. `InfoPill` opens the words of a page.
- The symbols are drawn in `core/bc250_core/glyphs.py`. A new symbol goes there.

The controller does the same in every app. **A** chooses, **B** goes back and View exits the app.

Look at a window at 1280 x 720, the size of the handheld's screen at 150 %. Its lowest height is 720 at most.

## Shared code: bc250_core

`core/bc250_core` holds what more than one app needs. It imports no app. Each app gives its names to core as `AppInfo`.

| Module | What it holds |
|---|---|
| `appinfo`, `app`, `instance` | The app's names, its start, and one open window per app |
| `portable`, `theme`, `glyphs`, `widgets`, `text` | The design: the window and its parts, the colors, the symbols |
| `gamepad` | The controller, read with pygame-ce |
| `settings`, `applog`, `platform` | The settings, the log, and the folders and programs of Windows |
| `updates` | The newest release on GitHub, and slow work beside the window |
| `lists`, `sharing` | A list with its rows and choices, and a line of a log without names, addresses and keys |
| `browse`, `keep` | Choosing a file with the controller, and what to keep before something is deleted |
| `chip`, `power`, `heat` | The temperatures and the load, the battery, and the warning for heat |
| `play` | A game that runs, and the way out of it |
| `sound_output` | Where Windows plays the sound |
| `xbox`, `steam`, `steam_art` | The apps in the XBOX app and in Steam |
| `nexus` | The design of the development apps |

Each release carries the core it was tested with. `tools/stage_app.py` copies it beside the app's package. So a change
to core reaches a device only with a new release of an app.

What only the development apps share is in `dev/shared/nexus_shared`, which no release holds.

## The installer

`install.ps1` runs as your own user and refuses an administrator's window. Every installer takes the same options:

```
install.ps1                          install or update
install.ps1 --no-desktop-shortcut    the Start-menu entry only
install.ps1 --uninstall              remove the app, and keep its settings and log
install.ps1 --uninstall --purge      also remove its settings and log
```

It puts the program in its folder, with a Start-menu entry and a Desktop shortcut. The program is one folder that
PyInstaller built. It holds the Python, the Qt and the core it was tested with.

## Tests

- **The tests of an app** are in `apps/<name>/tests/`. They run without a window. The `conftest.py` puts the settings
  and the folders of Windows in a temporary folder, so a test never touches yours.
- **Fakes stand in for the device.** A window takes what it reads and starts as arguments, and the tests give their own.
- **The installer test** is `tools/installer-tests/<name>.ps1`. It installs, updates and uninstalls in a temporary
  folder. With `-Release`, it does the same with a release zip.

`tools/tests/test_installer_tests.py` fails on an app without an installer test, and on one that CI does not run.

## Versions and CHANGELOGs

`VERSION` is the one source of a version. `tools/check_versions.py` checks the copies in the code. The owner sets the
versions, at a release.

Every change gets an entry at the top of the `CHANGELOG` of the folder it changes. A change of the whole suite goes in
the one at the root. An entry has the time in Amsterdam, an empty line and plain sentences. Each sentence starts with
its kind:

| The entry starts with | What changed | Release |
|---|---|---|
| `Breaking.` | Something is gone, or works in another way | major, 1.2.3 to 2.0.0 |
| `Added.` | Something new, and everything else still works | minor, 1.2.3 to 1.3.0 |
| `Fixed.` | A fault or a security fix | patch, 1.2.3 to 1.2.4 |

```
Changelog: 28-12-2026 08:05:00

Added. What is new, in one or two sentences.
```

## Adding a new app

`tools/new_app.py` writes a new app from this chapter:

```powershell
.venv-windows\Scripts\python.exe tools\new_app.py windows-portable demo "Demo App" --category utilities --summary "What it does."
```

It writes the app's folder, its installer test and its wiki chapter. It lists the app in `portal/apps.toml`, the
icons, the wiki, the README and Nexus Improvements. Then it runs the checks. These parts are yours:

- the window and its tests
- the text of the chapter, and the entry in the CHANGELOG
- the app's line in `dev/website/nexus_website/copy.md`, for the website
- the description of a new Python package or program, in the catalog of Nexus Dependencies

An app that changes the device sets `changes_board` in `portal/apps.toml`. Its `board_change` says what it changes and
how to undo it. The box at the top of its chapter has the same words, and `tools/check_manifest.py` compares them.

## Code style

- Python 3.12, with `from __future__ import annotations`, type hints and lines of about 120 characters.
- Every file starts with its SPDX line. A module then says in a docstring what it is for.
- A comment says why. It names the date of a decision, or of a finding on the device.
- A module that reads or decides imports no Qt, so it can be tested on its own.
- A PowerShell script stops at the first error, shows its usage with `--help`, and uses `-LiteralPath` for paths.
- Every text file has LF line endings in git. `tools/fix-modes.sh` marks the `.sh` files as executable.

## The checks at a glance

| Rule | Checked by |
|---|---|
| The layout of an app, and the options of its installer | `tools/tests/test_layout.py` |
| Every app has an installer test, and CI runs it | `tools/tests/test_installer_tests.py` |
| Each version is the same everywhere | `tools/check_versions.py` |
| `portal/apps.toml` and the version of the portal | `tools/check_manifest.py` |
| Every file has its SPDX line | `tools/tests/test_spdx.py` |
| `DESIGN.md` and `ICONS.md` are up to date | `tools/tests/test_make_design.py`, `tools/tests/test_make_icons.py` |
| The wiki names only what is there | `tools/tests/test_wiki_names.py` |
| Every app has a line on the website | `dev/website/tests` |
| Every app has a place in Nexus Improvements | `dev/improvements/tests/test_store.py` |
