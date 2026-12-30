<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<span class="page-icon">:material-tag-outline:</span>

# Releases

A release brings a new version of an app or of the portal to the devices. The owner makes it in Nexus Release Tool.
GitHub builds it, and the portal's part waits as a draft until it was tried on a device.

Only code of an app, of core or of the portal needs a release. The wiki is published on every push to `main`. The
development apps are never released.

## What a release is

| Release | Tag | What is in the zip |
|---|---|---|
| An app | `wp-<app>-v<x.y.z>`, such as `wp-test-v5.2.0` | `program/`, `install.ps1`, the license, the notices and the app's wiki chapter as `MANUAL.md` |
| The portal | `wp-portal-v<x.y.z>` | The same, with the release of Windows Portable Test in `bundle/` |

Beside each zip is `SHA256SUMS`, with its checksum. `tools/build_release.py` builds both.

`portal/apps.toml` pins one release of each app, by its tag and its SHA-256. The portal installs exactly that release.
So a new version of an app reaches the devices with the next portal release.

## Before a release

- The tests pass, and the change was tried on the device.
- Each part that changed has its entry in its `CHANGELOG`. [Versions and
  CHANGELOGs](architecture.md#versions-and-changelogs) has the format.
- The chapter of the app, and every other page that names what changed, are up to date.
- The app's line on the website is right, in `dev/website/nexus_website/copy.md`.
- What another suite can use is in [Nexus Improvements](dashboard.md#to-copy).
- A new color, font or size is in `DESIGN.md`. A new icon is in `ICONS.md`.
- A new program or package is in the catalog of [Nexus Dependencies](dashboard.md#deps).
- An app that goes online says so in its chapter, and [Home](../index.md) names where to.

## Make the release

Open **Release Tool** in [Nexus Dashboard](dashboard.md). The **Nexus release** tab has the steps as numbered pills.
The pill with the orange edge is the one to press now. A pill that is blue all over runs now, here or on GitHub.

| Pill | What it does |
|---|---|
| 1. Git pull | Brings in what GitHub has and this checkout does not |
| 2. Commit | Commits your changes, after the quick checks |
| 3. Push | Sends them to GitHub |
| 4. CI passes | Waits until CI passed on that commit |
| 6. Start release | Writes the versions, commits, pushes and starts the release on GitHub |
| 9. Device test | Installs the draft of the portal on this device, and starts it |
| 10. Publish | Publishes the portal, after a good test |
| 11. Not OK | Leaves the portal a draft, after a bad one |
| 14. Finished | Turns green when the release is out and nothing runs on GitHub anymore |
| 15. Pull | Brings in the commit with the pins |

**Contents** shows what the release holds, with the version of each part. The versions follow from the CHANGELOG
entries, and you can type another. When CI passes while the window is open, the release starts by itself.

The other pills are for when something goes wrong. **Run CI again** starts the failed jobs again. **Stop run** and
**Resume run** stop the release on GitHub and take it up again. What is out already is skipped. The
**GitHub build** pill at the top opens the run on GitHub.

An orange banner asks for a new Portal Tour when the portal's look changed, or for the website when it is behind.
Windows shows a notification when such a banner appears. A click on it brings the window to the front.

## What GitHub does

**Start release** starts `.github/workflows/release.yml` on the release commit:

1. It waits until CI passed.
2. It builds each app that has no release yet, on Windows, and publishes it.
3. It writes the checksums of those releases in `portal/apps.toml`, in one commit that starts with "Pin".
4. It builds the portal from that commit, as a draft. No portal offers a draft.

**Publish** makes the portal's tag. From then on, the portals offer the update.

## The device test

**Device test** runs `tools/check-release.ps1 draft`. It installs the draft and starts it. Use it as a user would.
Install the app that changed, open it and update it.

When you close the portal, a device that had the suite gets its own install back. A device without it gets clean
again. To keep the tested portal, or for the other tests, use PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File tools\check-release.ps1 draft --keep    # keep the tested portal
powershell -ExecutionPolicy Bypass -File tools\check-release.ps1 local           # the portal of this checkout
powershell -ExecutionPolicy Bypass -File tools\check-release.ps1 status          # what is installed here
powershell -ExecutionPolicy Bypass -File tools\check-release.ps1 restore         # put your own install back
```

## Build a release on your PC

This builds the zip that GitHub would build, in a folder you choose:

```powershell
.venv-windows\Scripts\python.exe tools\build_release.py wp-test-v5.2.0 C:\Temp\release
powershell -NoProfile -ExecutionPolicy Bypass -File tools\installer-tests\test.ps1 -Release C:\Temp\release\wp-test-v5.2.0.zip
```

The version in the tag must be the one in the app's `VERSION`.

## Take an app back

The **Retract app** tab is for a release that must not be used anymore. It marks the release as withdrawn in
`portal/apps.toml`, with the reason. After the next portal release, the portals show that reason and remove the app.
