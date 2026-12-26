<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

## What this is

The **Windows Portable Suite** (exactly that name): tools for Windows 10/11 on portable gaming devices, any Windows
handheld, first the owner's ASUS ROG XBOX Ally X. Its `SYSTEM` is `windows` and its `TAG_PREFIX` `wp-` (owner,
26-10-2026): tags are `wp-<app>-v<x.y.z>` and `wp-portal-v<x.y.z>`. A **portal** installs and starts the apps listed
in its manifest. **test** (Windows Portable Test) is always installed and always listed first; every other listed
app is an optional tile. The wiki is at robertotorino.github.io/nexus/windows-portable-suite/.

## Rules

For a first look start with a knowledge learning analysis of this projects logic, structure and design.

## How an app is built

Every app is built the same way; Windows Portable Test is the model:

- `apps/<name>/<package>/` (`__init__.py` with `APP_NAME`, `APP_ID` = `windows-portable-<name>`, `EXE_NAME`, `SUITE`,
  `__version__` and an `AppInfo` with `settings_org=SUITE, settings_ini=True`; `__main__.py`; `main_window.py` on
  `PortableWindow`), `images/` (`<app id>.webp` and `-128.png`), `tests/` (with a conftest that keeps settings out of
  the registry), `install.ps1`, `run.ps1` (from the checkout, full screen or `--windowed`), `requirements.txt`,
  `requirements-dev.txt`, README.md and the four files.
- Its chapter in the wiki is `docs/apps/<name>.md` with a nav line in `mkdocs.yml`; the release carries it as
  MANUAL.md.
- Its release is `wp-<name>-v<x.y.z>.zip` from `tools/build_release.py`: `program/` (PyInstaller one-folder,
  `<EXE_NAME>.exe` beside `_internal/`), `install.ps1`, LICENSE, THIRD-PARTY-NOTICES.txt and MANUAL.md, with
  SHA256SUMS and notes.md.
- What Windows reports is read through its own APIs (ctypes) or one CIM or PowerShell query that returns JSON, never
  the text of a tool such as netsh or powercfg, which is in Windows' language. Slow reads run off the window's
  thread.
- A new app adds its `portal/apps.toml` entry and its installer test `tools/installer-tests/<name>.ps1`;
  `tools/new_app.py` does all of it. The suite's CI needs no edit: its pytest matrix
  (every folder with `tests/`) and its `installers` matrix (a job per app: the installer test, the release built
  and installed) are read from the folders by its plan job (`tools/ci_matrix.py`; `tools/tests/test_layout.py`
  and `tools/tests/` check them). The suite's CI runs on every push to this repository.

## Checks of the suite

From PowerShell at the root of the repository:

```powershell
.venv-windows\Scripts\python.exe tools\check_versions.py
.venv-windows\Scripts\python.exe tools\check_manifest.py --base origin/main
Get-ChildItem tools\installer-tests\*.ps1 | ForEach-Object { powershell -NoProfile -ExecutionPolicy Bypass -File $_.FullName }
.venv-windows\Scripts\python.exe tools\build_release.py wp-test-v<VERSION> <folder>
powershell -NoProfile -ExecutionPolicy Bypass -File tools\installer-tests\test.ps1 -Release <folder>\wp-test-v<VERSION>.zip
.venv-windows\Scripts\mkdocs.exe build --strict -f mkdocs.yml   # then remove site
```

`./test.sh` (Git Bash) runs every test suite: core, the tools, `dev/`, the portal and the apps. A window's layout is checked
at 1280 x 720 offscreen (its minimum height at most 720), and looked at on the Ally by the owner.

## Releases

Before a release, check each of these and say in the handover what is done and what is left:
- the wiki: the app's chapter and every other chapter that names what changed
- the website: the app's line in Nexus Website's copy.md, and the article written into bc250-bazzite-suite
- the CHANGELOGs: an entry with its kind for each part that changed, the website's included
- Nexus Improvements (dev/improvements/issues.json): under To copy, what the other suites need to copy
- portal/apps.toml: the app's entry, and its board_change matching the wiki box
- the READMEs, the home page and the apps lists
- the Privacy page and the disclaimer: every app that goes over the network, and every name that belongs to someone else
- the Deps catalog, DESIGN.md and ALL-TESTS.md
- the default designs, one for the apps and one for the portal: every color, font and size a change adds
- the tests of what changed, the installer test and the text check

Everything about releases is the owner's the version bumps, the tags (`wp-` first), the
release zips and the pins in `portal/apps.toml`. 
When finished work needs a release, the handover says which appand why.

The manual (`docs/`, built with MkDocs) is called **the wiki** in user-facing text.
