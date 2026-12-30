---
template: home.html
hide:
  - navigation
  - toc
---
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<section class="home-hero" markdown>
<div class="home-hero__pictures" markdown>
![A Windows portable device](images/home/device.webp){ .home-hero__device }
</div>
<div class="home-hero__text" markdown>
# Awesome tools to get more out of your portable. { .home-hero__lead }
<p class="home-hero__claim">More control. More performance. More play.</p>
<p class="home-hero__stage"><strong>Beta</strong> The suite is in active development. Features and layout may still change between releases.</p>
</div>
</section>

<section class="home-section home-section--dark" markdown>
<div class="home-section__inner" markdown>
## In the suite

These apps are for a Windows portable device, first the ASUS ROG XBOX Ally X. They are made for the device in your
hands. They run full screen, fit a small screen and work with a controller and touch. The amber focus shows where the next press of A goes.

<div class="home-grid" markdown>
<div class="home-card" markdown>
#### :material-stethoscope: Sustainable

[Windows Portable Test](apps/test.md) shows what Windows reports about the device, both what is built in and what is
plugged in. It measures the network with a timed download. It tests every button, stick and trigger of the controller,
with the back buttons and the stick lights. The temperatures, the power draw and the screen's refresh rate stay in its header.
</div>
<div class="home-card" markdown>
#### :material-gamepad-variant: Gaming

[Remote Play](apps/rplay.md) plays your PS4 and PS5 on the handheld. It finds them on the network and registers the
handheld with them. It wakes them from rest mode, streams them full screen and puts them in Steam.

[DatStation](apps/datstat.md) puts PlayStation knowledge on your handheld. It has a quiz against the clock, the
consoles' history, system software versions, region codes, user guides and PS news.

[Upscale Boost](apps/upscale.md) puts HelixSR, the DLSS-like upscaler for AMD graphics, in your games. You put its build
in each game and set it there.

[Game Loader](apps/loader.md) plays your PS2, PSP, PS3, PS4, PS Vita and XBOX 360 games from one place. It installs the
emulator for you.

[Benchmark](apps/benchmark.md) runs a game's own benchmark six times and compares two series, such as Silent and Turbo.
</div>
<div class="home-card" markdown>
#### :material-toolbox: Utilities

[USB HD Cam](apps/hdcam.md) makes the PS5 HD Camera a webcam. You install its driver once, then load its firmware with
the A button.

[BIOS Reader](apps/bios.md) shows the BIOS's setup screens and defaults from a BIOS file, with the hidden menus. It
only reads.

[sFTP Tools](apps/sftp.md) moves files to and from another computer over SFTP. It also starts or stops
that computer's SSH server.

[Smart Screen](apps/smart.md) shows your handheld's live values on a Turzx USB screen, such as the Turing Smart
Screen 3.5 inch, in your look.

[Support Checker](apps/support.md) checks what the suite's apps need on this handheld. It looks at Windows' updates, the
tools and runtimes, and the apps' versions.

[HD Controller](apps/hdcontrol.md) is for your USB HD controllers. It shows what each one is and its firmware, tests its
buttons and changes its settings.

[SSD Check](apps/ssd.md) shows the health, power cycles and power-on hours of the handheld's SSD and the drives on
it.

[Logwatch](apps/logwatch.md) keeps the logs of Windows, the apps and the emulators, and finds what went wrong.
</div>
</div>

[Install](install.md){ .md-button }
</div>
</section>

<section class="home-section home-section--light" markdown>
<div class="home-section__inner home-split" markdown>
<div markdown>
## One portal for every app

The portal installs, opens, updates and removes the apps. Each comes from a tested release, which the portal checks
before it unpacks it. The apps are tiles, on a tab for each category:

- **LB** and **RB** change the tab
- **A** installs or opens the focused app
- **Y** updates it
- **X** shows its details

Every tile and button also works by touch.

[About the portal](portal.md){ .md-button }
</div>
![The portal with its app tiles](images/home/portal.webp){ .home-split__picture }
</div>
</section>

<section class="home-section home-section--accent" markdown>
<div class="home-section__inner" markdown>
## Get started

Download the newest portal on your portable device. It is the newest `wp-portal-v<x.y.z>` on GitHub. Check it with
`Get-FileHash` and run its installer. The installer adds Windows Portable Test too. You install every other app from the
portal.

[:material-download: Download](https://github.com/RobertoTorino/windows-portable/releases?q=wp-portal){ .md-button .md-button--primary }
[Install steps](install.md){ .md-button }
</div>
</section>

<section class="home-section home-faq" markdown>
<div class="home-section__inner" markdown>
## FAQ

### Do the apps change my device?

Only when you choose it. Windows Portable Test only reads and shows what Windows reports. Game Loader
installs each emulator in its own folder and writes its settings there. These change something outside their own folder:

- [The portal](portal.md) sets the performance mode, the screens Windows uses and whether it starts at sign-in
- [USB HD Cam](apps/hdcam.md) gives the camera Microsoft's own USB driver
- [HD Controller](apps/hdcontrol.md) updates a controller's firmware and changes its settings
- [Upscale Boost](apps/upscale.md) puts HelixSR in the folder of a game
- [Benchmark](apps/benchmark.md) overwrites the graphics settings of the game it tests, and does not put them back
- [Remote Play](apps/rplay.md) and [DatStation](apps/datstat.md) can add an entry to Steam

### Do I need administrator rights?

No. Everything installs for your own user, and the installers refuse an administrator's window. The suite keeps nothing
in the Windows registry. Three things ask Windows for an administrator, and only when you choose them:

- The watt limits helper of [the portal](portal.md)
- Allow access in [USB HD Cam](apps/hdcam.md), which gives the camera Microsoft's own USB driver
- Read the settings in [BIOS Reader](apps/bios.md), which reads your device's BIOS settings and changes nothing

### Where do the apps keep their files?

The programs, their logs and what they save are in `%LOCALAPPDATA%\windows-portable-suite\`. The settings are in
`%APPDATA%\windows-portable-suite\`, with one `.ini` per app. Each app's chapter lists its files.

### Do I have to install the apps one by one?

No. Install the portal, and it installs, updates and removes the apps. See [Install](install.md).

### Does it work on other devices?

The suite is made and tested on the ROG XBOX Ally X with Windows 11. It is meant for any Windows portable device. The
apps read what Windows reports. They say so where something does not apply, such as the back buttons on another
maker's device.

### How do I check a download?

Every release comes with a `SHA256SUMS` file. In PowerShell,
`(Get-FileHash <file>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]` prints `True` when the download is intact.
See [Install](install.md).

### Why does Windows ask before it runs a program?

The programs are not signed, so Windows may ask once whether to run a file a browser downloaded. The portal checks
what it downloads by itself.

### Is it open source?

Yes. The code of every app is on [GitHub](https://github.com/RobertoTorino/windows-portable), under the license below.

### What does the suite know about me?

Nothing goes to its makers. The suite has no accounts of its own, no statistics and no crash reports. It goes online only
for these:

- GitHub, for the releases and updates of the portal, the apps and the programs they install
- GitHub, for the speed test of Windows Portable Test's Network card, when you ask for it
- [Open-Meteo](https://open-meteo.com/), for the weather of the place you choose
- Sony, for firmware, PS news and the sign-in of [Remote Play](apps/rplay.md)

The chapter of an app says what it goes online for. The network's name and the access point's address are never read
out.

### Where do I get help?

Open an issue on [GitHub](https://github.com/RobertoTorino/windows-portable/issues).

## License

The suite is licensed under GPL-3.0-or-later. Each application retains its own individual license. [Remote
Play](apps/rplay.md) is licensed under AGPL-3.0, as its protocol code comes from chiaki-ng.

The icons and pictures were generated using AI tools and subsequently refined by hand in Photoshop. The music used in
the video tours was also generated using AI tools.

All sounds were created without AI assistance. The portal's intro sound is generated entirely through arithmetic
operations in its own code. The portal's controller-action sound and the quiz music of DatStation were manually
created in Audacity.

All assets are distributed under the license applicable to their respective folders, in the same manner as the
accompanying code.

Each release also carries `THIRD-PARTY-NOTICES.txt`, with the licenses of what its program bundles, such as Python, Qt
and the fonts. In USB HD Cam that includes FFmpeg, because Qt shows and records its picture with FFmpeg's libraries.

</div>
</section>
