<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Status: Beta](https://img.shields.io/badge/status-Beta-17b6a7)
[![CI](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml/badge.svg)](https://github.com/RobertoTorino/windows-portable/actions/workflows/ci.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)


# Nexus Website

Nexus Website writes the suite's website, one page that presents the portal and every app in it. It takes the apps from
`portal/apps.toml`, the words from `nexus_website/copy.md`, and the license and the disclaimer from the suite's README. It
is a development app. It runs from the checkout it lives in and has no releases of its own. Start it from
[Nexus Dashboard](../dash), or with these commands:

| | PowerShell |
|---|---|
| Open it | `dev\website\run.ps1` |
| Say why the website is behind | `dev\website\run.ps1 --check` |
| Start-menu entry and Desktop shortcut | `powershell -ExecutionPolicy Bypass -File dev\website\install.ps1` |

The installer takes `--no-desktop-shortcut`, `--uninstall` and `--uninstall --purge` (the settings too). It copies
nothing. The entry starts the app of the checkout you installed it from.

## Keep the website up to date

1. Add a line for a new app to the Apps table in `nexus_website/copy.md`. The window says when one is missing.
2. Press **Retake** when the window says the portal changed.
3. Press **Preview** and look at the page.
4. Press **Publish**. It writes the page into the website's folder, commits every change there and pushes it to GitHub.

The website's folder is a checkout of
[windows-portable-suite](https://github.com/RobertoTorino/windows-portable-suite). The app finds it beside this checkout.
When yours is somewhere else, **Publish** asks for it. GitHub Pages serves it from the `main` branch.

Nexus Release Tool shows an orange banner while the website is behind this checkout. A release does not wait for it.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). The website's font is Inter, under the SIL Open Font License.
