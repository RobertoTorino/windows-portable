<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<span class="page-icon">:material-code-braces:</span>

# Development

This chapter helps you work on the suite. It says how the repository is laid out, how to set it up and test it, and what
the machine needs.

You find the rest here:

- [Architecture and consistency](architecture.md) says how every app is built, and how to add one.
- [Dashboard](dashboard.md) describes the development apps, from Nexus Dashboard to Nexus Improvements.
- [Releases](releases.md) says how a release is made and published.
- [All tests](all-tests.md) lists every test and what it checks.
- [GitHub settings](github-settings.md) covers the repository's settings on GitHub and the code scanning.

## Layout

The repository is the suite. Paths in this chapter start at the root of the repository.

```
portal/                  the portal, with apps.toml: the pinned releases
apps/<name>/             a folder per app
core/bc250_core/         the Python package the apps share
tools/                   the scripts, for releases, CI and icons
tools/installer-tests/   the installer tests
dev/<name>/              the development apps, never released
docs/ mkdocs.yml         this wiki (MkDocs Material)
icons/                   the icons the others are made from
DESIGN.md design/colors/ every color of the suite, with a sample
ICONS.md                 every icon of the suite, and where it is used
ALL-TESTS.md             every test of the suite
test.sh                  runs every test folder
SYSTEM                   the system the suite is made for: windows
TAG_PREFIX               the start of every release tag: wp-
.github/                 the workflows, and the settings of the code scanning
```

## Set up and test

You work on the suite in Windows 10 or 11, on any PC. A handheld is only needed for the device test. Run this in
PowerShell, at the root of the repository:

```powershell
py -3.12 -m venv .venv-windows
.venv-windows\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Then start the portal, an app or a development app from the checkout:

```powershell
portal\run.ps1 --windowed
apps\test\run.ps1 --windowed
dev\dash\run.ps1
```

These are the checks. `./test.sh` runs in Git Bash, the others in PowerShell:

```powershell
./test.sh                                                         # every test folder, without a window
.venv-windows\Scripts\python.exe tools\check_versions.py          # each version is the same everywhere
.venv-windows\Scripts\python.exe tools\check_manifest.py --base origin/main
.venv-windows\Scripts\mkdocs.exe build --strict -f mkdocs.yml     # the wiki, into site\
powershell -NoProfile -ExecutionPolicy Bypass -File tools\installer-tests\test.ps1
```

`./test.sh` runs each test folder on its own, because their tests share file names. To run one folder by hand, start
pytest inside it:

```powershell
cd apps\ssd
..\..\.venv-windows\Scripts\python.exe -m pytest tests
```

### CI on GitHub

GitHub runs `.github/workflows/ci.yml` on every push and pull request:

| Job | What it does |
|---|---|
| `versions` | The versions, the portal's manifest, and the four files of every folder |
| `docs` | Builds the wiki |
| `nexus-tools` | The tests of core, the tools and two development apps, on Linux |
| `nexus-windows` | The tests of the other development apps, on Windows |
| `shell` | The shell scripts, the line endings and the executable bits |
| `plan` | Reads the lists for the next two jobs from the folders |
| `pytest` | The tests of core, the tools, the portal and every app, a job per folder |
| `installers` | A job per app and one for the portal: the installer test, then the release built and installed |
| `native` | Remote Play's native core, built and tested |
| `nexus-release-tool-installer` | The installer tests of the development apps |

A new app needs no edit here, because `tools/ci_matrix.py` reads the folders. A new development app does. It goes in the
list of `nexus-windows`, and its installer test in `nexus-release-tool-installer`.

A release waits for CI on its commit. A commit that CI did not pass gets no release.

GitHub runs two more checks on their own days:

- `upstream.yml` looks every Monday whether the emulators of Game Loader have a newer build. It writes what moved in an
  issue on GitHub.
- `codeql.yml` looks for security mistakes in the code. [GitHub settings](github-settings.md#code-scanning) has more.

### Before a push

`tools/git-setup.sh` sets up git's hook, once per checkout. From then on, every `git push` first runs
`tools/pre-push.sh`. It takes a few seconds and checks the versions, the portal's manifest, the line endings and the
executable bits. `tools/ci-local.sh` runs the Linux jobs of CI in a container. It needs Linux, with podman or docker.

### The list of tests

[All tests](all-tests.md) is `ALL-TESTS.md` of the repository. `tools/all_tests.py` writes it from the tests:

```powershell
.venv-windows\Scripts\python.exe tools\all_tests.py            # the list as the tests are now; the times stay
.venv-windows\Scripts\python.exe tools\all_tests.py --run      # run every test first, for its cases and time
.venv-windows\Scripts\python.exe tools\all_tests.py --check    # is the list up to date?
```

**Commit** in Nexus Release Tool runs the first form. When you commit by hand, run it after you add, rename or remove a
test. CI fails on a list that is behind.

### Keeping the wiki accurate

Two checks keep the wiki in step with the code:

- `tools/tests/test_wiki_names.py` fails when a page names a path, a function, a constant or an option that is gone.
- `tools/check_wiki.py` lists the sections that name a changed file, and did not change themselves. Read them again, and
  correct what is no longer true. Nexus Release Tool shows this list at **Commit**.

`tools/text_check.py` reads the spelling, the grammar and the style of the wiki, the READMEs and the windows.
[Text Check](dashboard.md#text-check) is its window. The rules are in `tools/text_check/writing.md`.

## The development machine

`./test.sh` and the wiki need these:

| Tool | What uses it | How to get it |
|---|---|---|
| Git for Windows, with Git Bash | Everything | `winget install --id Git.Git` |
| Python 3.12, the version CI uses | The venv and every tool | `winget install --id Python.Python.3.12` |
| The venv `.venv-windows` | The tests, the wiki and the builds | [Set up and test](#set-up-and-test) |

These are for one kind of work:

| Tool | What uses it | How to get it |
|---|---|---|
| GitHub CLI (`gh`) | Releases from a terminal, and the sign-in of Nexus Release Tool | `winget install --id GitHub.cli` |
| ffmpeg | The video tours | `winget install --id Gyan.FFmpeg` |
| Rust, from rustup, and MSYS2 in `C:\msys64` | Remote Play's native core | `winget install --id Rustlang.Rustup` and `winget install --id MSYS2.MSYS2`, then `bash tools/build_native.sh rplay --setup` in Git Bash |
| podman and Vale, on Windows or in WSL | The text check | `winget install --id errata-ai.Vale`, and podman inside WSL |

[Nexus Dependencies](dashboard.md#deps) shows what is missing or has a newer version, and updates it.

## Colors and icons

[DESIGN.md](https://github.com/RobertoTorino/windows-portable/blob/main/DESIGN.md) lists every color of the suite,
where it is and what it is for. `tools/make_design.py` writes it, with the samples in `design/colors/`. To change what
it says, change the list in that script and run it. A color that a change adds goes in the list too.

[ICONS.md](https://github.com/RobertoTorino/windows-portable/blob/main/ICONS.md) lists every icon. `tools/make_icons.py`
writes it, with the copies of the icons in the apps, the portal and the wiki.

## The pinned versions

Some apps install or build one version of a program that is not ours:

| What | Where the pin is |
|---|---|
| The six emulators of Game Loader | `apps/loader/game_loader/engines/`, a file ending in `_install.py` for each |
| FFmpeg of Remote Play | `apps/rplay/native/ffmpeg/build.sh` |
| The Python packages | `requirements.txt` of each app and of the portal, and `core/pyproject.toml` |

A pin has the SHA-256 of the file it was tried with. A newer version reaches the device only with a new release of its
app. [Nexus Dependencies](dashboard.md#deps) shows what moved, and its pin button puts the newer version in the
checkout. From a terminal, these scripts do the same:

```powershell
.venv-windows\Scripts\python.exe tools\move_pin.py --dry-run xenia              # say what would change
.venv-windows\Scripts\python.exe tools\move_pin.py xenia                        # or another emulator, or ffmpeg
.venv-windows\Scripts\python.exe tools\move_requirement.py cryptography         # a Python package
```

Both write the CHANGELOG entry too. Run the tests, and try the app on the device before its release.

## The video tours

`tools/record-tour.sh` records the portal's tour from the real portal, without showing it. `--wiki-only` writes the
copy of [Portal Tour](../portal-tour.md) and its poster. `tools/record-app-tour.sh` records a tour of one app. Both
need ffmpeg and run in Git Bash. [Nexus Dashboard](dashboard.md#the-other-tiles) has a tile for each.

The wiki keeps a fingerprint of the portal the tour was recorded from. When the portal's look changed since,
Nexus Release Tool asks for a new video before the release.
