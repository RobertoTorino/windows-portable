<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Icons

The icons of the Windows Portable Suite, and where each is used. Written by `tools/make_icons.py`: change the listing
there and run it. The paths are relative to this repository's root.

## The suite's icon

| Icon | File | Used for |
| --- | --- | --- |
| <img src="icons/windows-portable-256.png" width="48" alt=""> | `icons/windows-portable-<size>.png` (1024, 512, 256 and 128 px) | The icon of the Windows Portable Suite, the owner's drawing (26-10-2026): the set its portal's and wiki's copies are made from. |
| <img src="icons/windows-portable-white.png" width="48" alt=""> | `icons/windows-portable-white.png` (1024 x 514) | The white handheld, the owner's picture (29-10-2026, cropped to the handheld): the hero of the suite's wiki home, as the board is the BC250 wiki's. |
| <img src="apps/test/images/windows-portable-test.webp" width="48" alt=""> | `apps/test/images/windows-portable-test.webp` (512 px), `-128.png` | Windows Portable Test, the suite's test app: the suite's icon (the test app is the suite's base, as BC-250 Bazzite Test is the BC250 suite's), its window header and window icon, and its Start-menu shortcut. Lossless copies of the drawing, written by this tool. |
| <img src="portal/images/windows-portable-suite.webp" width="48" alt=""> | `portal/images/windows-portable-suite.webp` (512 px), `-128.png` | The Windows Portable Suite's portal: its window icon and its Start-menu shortcut, and the portal's release in Nexus Release Tool. Lossless copies of the drawing, written by this tool. |
| <img src="docs/images/wiki-icon.webp" width="48" alt=""> | `docs/images/wiki-icon.webp`, `.png` (256 px) | The suite's wiki: the header logo (`.webp`) and the favicon (`.png`), written by this tool. |
| <img src="docs/images/home/device.webp" width="48" alt=""> | `docs/images/home/device.webp` (1024 x 514) | The suite's wiki home: the handheld under the headline, a WebP copy of the owner's white handheld. |
| <img src="docs/images/home/portal.webp" width="48" alt=""> | `docs/images/home/portal.webp` (1280 x 720) | The suite's wiki home, One portal for every app: the portal at the Ally's 1280 x 720, its Gaming tab, rendered offscreen by tools/portal_shots.py and scaled, as WebP. |
| <img src="docs/images/apps/test.webp" width="48" alt=""> | `docs/images/apps/<key>.webp` (256 px) | An app's chapter in the suite's wiki: its icon at the top, a WebP copy of the app's drawing. |
| <img src="portal/images/apps/test.webp" width="48" alt=""> | `portal/images/apps/<key>.webp` (256 px) | The icon on an app's tile in the portal: Windows Portable Test's is the suite's drawing, written by this tool; another app's is a copy of its own icon. |

## The category icons

Every app but Windows Portable Test and the apps under Own icons has the icon of its category:
`icons/<category>/` at 1024, 512, 256 and 128 px (PNG), copied by this tool from the portal's `apps.toml` to the app's `images/<app id>.webp` (512 px)
and `-128.png`, its tile `portal/images/apps/<key>.webp` (256 px) and its chapter's icon `docs/images/apps/<key>.webp`
(256 px). A new picture for a category is converted by `tools/sync_icons.py` (the
dashboard's Convert icons), as `icons/categories.toml` says: PNG, the Gaming pictures 2:1.

| Icon | Category | Apps |
| --- | --- | --- |
| <img src="icons/gaming/gaming-128.png" width="64" alt=""> | Gaming: the owner's pictures of the handheld (29-10-2026), wide (2:1: 1024 x 512 down to 128 x 64): the tile and the wiki show them as they are, the window, program and Start-menu icons centered on a transparent square | Remote Play (`rplay`)<br>DatStation (`datstat`)<br>Upscale Boost (`upscale`)<br>Benchmark (`benchmark`) |
| <img src="icons/utilities/utilities-128.png" width="64" alt=""> | Utilities: the owner's picture of a circuit board (01-11-2026), square (1024 x 1024 down to 128 x 128) | USB HD Cam (`hdcam`)<br>BIOS Reader (`bios`)<br>sFTP Tools (`sftp`)<br>Smart Screen (`smart`)<br>Support Checker (`support`)<br>HD Controller (`hdcontrol`)<br>SSD Check (`ssd`)<br>Logwatch (`logwatch`) |

## Own icons

An app with a folder of its own, `icons/<key>/`, has that icon instead of its category's. Its sizes, its copies and
how a new picture is converted are the same.

| Icon | Source | Apps |
| --- | --- | --- |
| <img src="icons/loader/loader-128.png" width="64" alt=""> | The owner's picture of a controller (26-12-2026), square (1024 x 1024 down to 128 x 128) | Game Loader (`loader`) |

## The Nexus icon

The apps in `dev/` all have one icon, `icons/nexus/`, copied by this tool to `images/<app id>.webp` (512 px) and
`-128.png`.

| Icon | Source | Apps |
| --- | --- | --- |
| <img src="icons/nexus/nexus-128.png" width="64" alt=""> | The owner's drawing of the N in a hexagon (26-12-2026), square (1024 x 1024 down to 128 x 128) | `dash`<br>`deps`<br>`improvements`<br>`itests`<br>`nrt`<br>`sounds`<br>`textcheck`<br>`website` |

## Material Design icons in the wiki

Drawn by MkDocs Material in the wiki's colors.

| Icon | Name | Used for |
| --- | --- | --- |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/stethoscope.svg" width="24" alt=""> | `material-stethoscope` | Home: the card "Sustainable". |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/gamepad-variant.svg" width="24" alt=""> | `material-gamepad-variant` | Home: the card "Gaming". |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/toolbox.svg" width="24" alt=""> | `material-toolbox` | Home: the card "Utilities". |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/download.svg" width="24" alt=""> | `material-download` | Home: the Download button. |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/code-braces.svg" width="24" alt=""> | `material-code-braces` | Development: the chapter's page. |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/sitemap-outline.svg" width="24" alt=""> | `material-sitemap-outline` | Development: Architecture and consistency. |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/view-dashboard-outline.svg" width="24" alt=""> | `material-view-dashboard-outline` | Development: Dashboard. |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/tag-outline.svg" width="24" alt=""> | `material-tag-outline` | Development: Releases. |
| <img src="https://cdn.jsdelivr.net/npm/@mdi/svg@7.4.47/svg/github.svg" width="24" alt=""> | `material-github` | Development: GitHub settings. |
