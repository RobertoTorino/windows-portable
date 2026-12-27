<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![Windows Portable Suite](images/wiki-icon.webp){ .app-logo }

# Portal

The portal installs, updates, opens and removes the suite's apps. Each app comes from its own GitHub release. The
portal checks each download against the checksum it carries for that release. Windows Portable Test is always
installed with the portal and is the first tile.

Start the portal from the Start menu (**Windows Portable Suite**) or the Desktop shortcut. It opens full screen with a
short intro. Any button, key or tap skips the intro.

## The apps page

The apps are tiles under tabs. Each category that has apps has a tab (Sustainable, Graphics, Gaming, Utilities), with
two rows of four tiles. A tab with more than eight apps has more pages. A dot for each page is then under the tiles,
and the dot of the page you see is amber.

To turn the page:

- Move past the last tile on the right for the next page, or past the first on the left for the one before
- Tap the dots for the next page, and on the last page for the first

At the right of the tabs, a check with **12/20** shows how many of the apps the portal lists are on this device. A tile
shows the app's icon, its name and a symbol for its state:

| Symbol | Meaning |
|---|---|
| Arrow into a tray | The app is not on this device. |
| Check with x.y.z | The version this portal pins is installed. |
| Two arrows with x.y.z | An older release is installed, and this portal brings x.y.z. The tile has a red dot at its top right. |
| Exclamation mark | The app is there, but this portal did not install it. |
| Downloading… 40 MB | The release is coming in. |
| Installing… | Its installer runs in a PowerShell window. |

The strip under the tiles shows the focused app's name, its versions and what it does.

| Button | What it does |
|---|---|
| D-pad, left stick | Move the amber focus between the tiles |
| LB, RB | The tab to the left or right |
| A | Install the app, or open it once it is installed |
| Y | Update the portal while a newer one is out (**Y Update suite**). Otherwise update or reinstall the app, when the row at the bottom offers it. |
| X | The app's details |
| ☰ (Menu) | The Settings page. On that page, it shows what the settings do. |
| D-pad up from the top row | The buttons beside the tabs: Steam, XBOX, Armoury Crate, Command Center (**A Start**) |
| LT | The portal to the next screen, with a second screen attached |
| RT | Game Loader with your games, when it is installed |
| R3 (the right stick pressed) | Shows or hides Windows' touch keyboard. The row at the bottom shows **R3** with a keyboard symbol (⌨). |
| B | Back from a page to the tiles. On a tile it does nothing. |
| ⧉ (View) | Exit the portal, after its question |

The row at the bottom lists every action with its button, for the focused app:

- **A Install** or **A Open**
- **X Details**
- **Y Update**
- **☰ Settings**
- **RT Games**
- **⧉ Exit**

Every tile works by touch, and so does the row. A tap on an entry does what the button does. On a keyboard, the arrow
keys move, Enter presses and Escape goes back.

On the Settings page, the setting with the focus has the amber edge. The d-pad stays on that page, and **B** goes back
to the tiles.

## Steam, XBOX, XBOX mode, Armoury Crate and Command Center

Beside the tabs are five icons:

| Icon | What it does |
|---|---|
| Steam | Opens Steam's library in Big Picture mode. When Steam is not running, it starts first, and the library opens once Steam has signed in. |
| XBOX | Starts the XBOX app |
| XBOX mode ↔ Desktop (a screen, two arrows) | Switches between XBOX mode and the desktop, either way, as **Win + F11** and the Settings page's row do |
| Armoury Crate | Starts Armoury Crate SE on the ROG Ally and the ROG XBOX Ally, and Armoury Crate on an ASUS laptop |
| Command Center (three sliders) | Opens Armoury Crate SE's Command Center by pressing **Ctrl + Alt + C**. Set that shortcut once, as described below. |

Steam, XBOX and Armoury Crate show their programs' own icons, which the portal reads from the device when it starts.
ASUS gives Command Center the same icon as Armoury Crate, so the portal shows three sliders for it.

Point at an icon with the mouse to see its name. To use an icon, tap it, or press up on the top row of tiles and then
**A**. While an icon has the focus, the row at the bottom says what **A** does, such as **A Start XBOX** or **A Open
Command Center**. Down goes back to the tiles.

A program that is not on the device shows its initials. Press it and a box says that it is missing.

### Command Center's shortcut

Windows has no way to open Command Center from another program. Armoury Crate SE opens it from the handheld's own
Command Center button, or from a keyboard shortcut you choose. The portal presses **Ctrl + Alt + C**, so set that
shortcut once:

1. Open Armoury Crate SE's settings.
2. Find the keyboard shortcut for Command Center.
3. Press **Ctrl + Alt + C**.

Until then, the icon presses the keys and nothing opens.

## RT Games

**RT Games** is in the row at the bottom of every page. It opens [Game Loader](apps/loader.md) with all your games.

Pull RT past halfway, or tap the entry. The entry is there once Game Loader is installed.

## The symbols

The portal and the apps use symbols where they can, with at most a name or a number beside them. The words are behind
**Info**, the **i** at the top right of a page. **☰** (Menu) opens it. On the portal's tiles, **☰** is Settings, and an
app's words are on its details page (**X**, then **☰**).

| Symbol | Meaning |
|---|---|
| Check | Done, or in order |
| Two turning arrows | At work. The number beside them is how far it is. |
| Two arrows that stand still | A newer version |
| Exclamation mark | Something is needed first, or worth knowing. **Info** says what. |
| Arrow into a tray | Not installed yet |
| Triangle | Opening, with the name of what opens |
| Clock | It waits until something else is done |
| Waste bin | Removed, or what a second press removes |
| Cross | Nothing found |
| A large symbol in an empty list | Nothing here yet. **Info** says how to fill it. |

When a press cannot do its job, a box says why by itself. **B** closes it, and so does the next button you press.

## Installing and updating an app

**A** on an app that is not installed downloads its release, checks it and runs its installer in a PowerShell window.
The tile counts the megabytes while it downloads. When the installer is done, the window closes by itself. When the
installer fails, the window stays open so you can read why. The portal then shows a box too.

An app the portal installs gets a Start-menu entry in the **Windows Portable Suite** folder. It gets no Desktop
shortcut, because you start it from the portal.

**Y** updates an app whose tile has the two arrows and a red dot. The portal installs the release it pins over the older one.

The portal looks for a newer portal at these moments:

- When it starts
- Every hour while it runs
- When you come back to it from a game or an app, if its last look was a quarter of an hour ago or more

When a look fails, for example because you are offline for a moment, the portal keeps the update it found before.

While a newer portal is out, an amber banner with two arrows and its version is on the line of the tabs. It shows on the tiles
and on the Settings page. **Y**, or a tap on the banner, updates the portal first, because the new portal brings the
apps' new releases. The row at the bottom then says **Y Update suite**. While the portal downloads, the banner counts
the megabytes. Once the portal is up to date, the banner is gone and **Y** updates an app again.

When the portal finds the update while its intro plays, the same banner is under the suite's name.

## Exiting the portal

**⧉** (View) asks first. The row at the bottom then shows the answers:

- **⧉ Yes, exit the portal** closes the portal, so a second **⧉** exits
- **B No, stay** keeps it open

Without an answer, the portal stays open after five seconds.

While a download or an installer runs, the line under the app says what exiting does to it. A download stops. An
installer finishes in its window, but the portal does not record it.

## The details page

**X** shows the app's details:

- The version that is installed
- The version this portal pins
- Its category
- Where its program is

**A Open** opens the app and **Y Remove** removes it. Remove shows no dialog. It asks for a second press within five
seconds, and the row at the bottom says **Press again to remove** meanwhile. **☰ Info** says what the app does and how
it is. **B** goes back to the tiles.

## The Settings page

**☰** opens the Settings page. Under its name is a check with this portal's version, or two arrows with the newer version
that is out. Press **☰** on the page for what that release changes, such as **updates 8 apps, adds BIOS Reader**. The
list of changes, app by app, from the old version to the new one, is below it. Then comes what the settings do.

With a newer release, the row at the bottom offers **Y Update to x.y.z**. Otherwise it offers **Y Check again**.

There are three special cases, which **☰ Info** on the page names:

- **A portal newer than every published release.** This is a draft on its device test. The newest
  release is then **older than this portal, which is not published yet**.
- **A release of this portal's own version that was built again.** It shows as **a new build of this version** and is
  offered the same way. The portal compares the checksum (sha256) of the release's zip with the one it was installed
  from.
- **A portal installed without that checksum.** It dates from before the checksum was kept, or it was unpacked without
  its zip beside it. The portal offers the newest build once.

The status line at the top right shows:

- The weather, when a location is set, such as **Amsterdam ☁ 9°**. The portal looks it up again every 15 minutes.
- The date and the time, as the Clock settings say, such as **01:14 CET** or **1:14:32 AM UTC**.

The line under it shows the CPU and the GPU live, each with its load and its temperature, such as **CPU 12% 48°** and
**GPU 7% 47°**. The portal reads them every two seconds from AMD's driver and Windows. On a device without AMD's
driver, the GPU shows only its temperature. The battery is last, at the right. It shows its percentage, or **Plugged
in** while the device is on its charger. The apps' status lines show the battery the same way.

On the ROG XBOX Ally X, the performance mode's letter stands just before the battery:

- **S** for Silent
- **P** for Performance
- **T** for Turbo, in a bright red and heavier letters
- **W** for Windows

The full line then reads `CPU 12% 48°  |  GPU 7% 47°  |  T  |  82%`. The portal reads the mode from Windows' power plan
and power mode, which Armoury Crate's modes set. No letter shows when the two match none of the modes. Armoury Crate's
Command Center keeps its own record of the mode, so it can show another one.

**Y Update to x.y.z** downloads the new portal, and the page counts the megabytes. The portal then closes, installs the
new release in a PowerShell window and starts again. The new release brings the apps it pins. Their tiles then say
**Update** where a newer release is pinned.

The settings are under the release, in four columns:

- **Look and device** has how the portal looks, the performance mode and XBOX mode
- **Sound and music**
- **Start, clock and weather** has starting at sign-in and the top of the page
- **Screens**

The portal keeps them for the next start. The d-pad moves up and down a column and left and right between them. **A**
changes a setting. **B** goes back to the tiles.

The information icon at the top right of the page explains everything on it. Press **☰** on the Settings page, or tap
the icon. It shows:

- What each setting does
- Which pictures in your wallpaper folder cannot be used, and why
- What each button at the bottom does

| Setting | |
|---|---|
| Wallpaper | A picture behind the tiles, which show it through them. It shows in every app of the suite, each from its next start. **A** picks the next one. The order is **Off** (the plain dark background), **Built-in** (the suite's own picture), then your own pictures by file name (see below). |
| Transparency | How much of the dark background lies over the picture, so the text stays easy to read. **A** adds 10 %, up to 90 %, then starts at 0 %. It starts at 59 %. |
| Sound | The intro's sound when the portal starts, and a short sound on each controller button. **Off** silences both until Windows starts again. After a restart the sound is on. |
| Music | A track that plays quietly, over and over, while the portal is in front. **A** picks the next one. The order is **Off**, **Built-in** (the portal's own track), then your own tracks by file name (see below). It plays at once, and the portal keeps your choice. Music and Sound are apart, so either can be off while the other is on. The music waits while the intro plays and while another window has the focus, such as a game or an app. It plays on from where it was when you are back. |
| Start at sign-in | **On** starts the portal by itself, full screen, each time you sign in to Windows. The first **A** says what it does. A second **A** within five seconds turns it on, and the row says **press A again** meanwhile. **A** turns it off at once. It is a shortcut to the installed portal in your Startup folder (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Windows Portable Suite.lnk`), in your own account. Windows lists it too, under Settings > Apps > Startup. Uninstalling the suite takes it away. A portal run from a checkout cannot start at sign-in. |
| Clock | The time at the top in **24 hours** (17:04) or **12 hours** (5:04 PM). **A** switches. |
| Seconds | **On** shows the seconds too (17:04:09). **A** switches. |
| Time zone | **CET** is Amsterdam time. In summer, it is CEST, as Europe switches on the last Sundays of March and October. **UTC** is the other choice. The zone's name follows the time. **A** switches. |
| Location | The place whose weather shows at the top, or **Off**. **A** opens its page. Type part of the name and press **A** to search. **R3** opens Windows' touch keyboard. The page lists up to five places, each once, with where they are, such as **Amsterdam, North Holland, Netherlands**. The d-pad picks one and **A** takes it. **Y** goes from the name to the list and back. **Off** in the list takes the place away. Weather data by [Open-Meteo.com](https://open-meteo.com/). |
| Performance mode | The active mode, only on the ROG XBOX Ally X. It says **Other** when the power plan and the power mode match none of the modes. **A** opens the Performance Mode page, below. |
| XBOX mode ↔ Desktop | **A** switches between XBOX mode and the desktop, either way, as **Win + F11** does. |
| PC screen only | **A** has Windows show its picture on the handheld's screen only, with the sound on its speakers. The name is the one **Win + P** uses (see below). |
| Duplicate | **A** has Windows show the same picture on both screens, also in XBOX mode. The sound goes to the second screen. |
| Extend | **A** has Windows use both screens, the second one beside the handheld's. XBOX mode stays on the main screen, the handheld's. |
| Second screen only | **A** has Windows show its picture on the second screen only, a TV or a monitor. XBOX mode, the portal, the games and the sound are then all there. The handheld's screen goes dark. |
| Screen | The screen the portal is on, **PC screen** (the handheld's own) or **Other screen**. It shows only with a second screen attached, such as a TV or a monitor. **A**, or **LT** on any page, moves the portal to the next screen (see below). |

**Your own music** goes in the folder `%LOCALAPPDATA%\windows-portable-suite\music`, which the portal makes. Paste that
address in File Explorer's address bar and drop the tracks there. The portal offers the Ogg, Opus, MP3, FLAC, WAV and
M4A sound files in that folder. Take a track out of the folder and the portal plays its own again. Your tracks stay
where they are when you uninstall the suite.

**Your own wallpapers** go in the folder `%LOCALAPPDATA%\windows-portable-suite\wallpapers`, which the installer makes.
Paste that address in File Explorer's address bar and drop the pictures there. The portal offers only pictures in that
folder that fill the screen without blurring. A picture must be:

- A PNG, JPEG or WebP
- Wider than high
- At least 1280 x 720 pixels

A picture of 1920 x 1080 or larger looks sharp on a TV too.

The portal crops the picture to the screen and never stretches it. The page's information names each picture that does
not follow these rules, with the reason, such as **Not used: small.png (800 x 450, smaller than 1280 x 720)**. Take a
picture out of the folder and the apps show the built-in one again. Your pictures stay when you uninstall the suite.

### XBOX mode on a TV

XBOX mode runs on Windows' main screen only, the handheld's. With a TV attached and both screens on (**Extend**), the
TV stays empty (white) in XBOX mode, while the sound goes to it. Before you switch to XBOX mode, choose where to play
on the Settings page, under **Screens**. The choices have the names **Win + P** gives them:

- **Second screen only** puts Windows' picture, XBOX mode, the games and the sound on the TV
- **Duplicate** shows the same picture on the handheld and the TV
- **Extend** uses both screens, with the TV beside the handheld's, and XBOX mode stays on the handheld
- **PC screen only** goes back to the handheld's screen only

After each choice, the portal starts again by itself, sized for the screen. Each choice changes Windows' display
setting for everything on the handheld. Windows' own way, **Win + P**, offers the same four.

When you exit the portal (**⧉**), it sets **PC screen only** again if you had set another one on its Settings page. A
restart of the handheld also comes back on its own screen. For that, the portal keeps a shortcut in your Startup
folder until then:

`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Windows Portable Suite - PC screen only.lnk`

The shortcut sets **PC screen only** when you sign in. Choose **PC screen only** on the Settings page, or exit the
portal, and the shortcut is gone. The portal's uninstaller takes it away too.

**XBOX mode ↔ Desktop** on the Settings page switches to XBOX mode, and from XBOX mode back to the desktop. It presses
**Win + F11** for you, Windows' own switch. When you come back to XBOX mode after the desktop, Windows may ask whether
to restart the handheld for better performance. That question comes from Windows, and you answer it with the
controller. Windows' own way out still works too. Press the Windows key and choose **Exit XBOX mode**.

### Sound on a TV

With a TV attached over HDMI, Windows plays the sound on the TV. It decides whether the TV is there by the HDMI
connection, not by what the TV shows. Most TVs keep a port connected when you switch them to another input. Windows
then still sees the TV and keeps sending the sound to it, but the TV no longer plays it.

The sound moves to the handheld's speakers only when the HDMI connection goes down. That happens when the handheld's
screen turns off. When you wake the screen, the connection comes back and the sound goes to the TV again.

This is how it went on a ROG XBOX Ally X with a TV and YouTube playing. Windows' sound outputs were read every two
seconds:

| What you do | What Windows does | What you hear |
|---|---|---|
| YouTube plays on the TV | The TV's HDMI output is on and is the default output. | The sound on the TV. |
| Switch the TV to another input | Nothing changes. The TV's output stays the default, and Windows still counts two screens. | Nothing. |
| Leave the handheld until its screen turns off | The TV's output goes (unplugged), and the handheld's speakers become the default. | The sound on the handheld. |
| Wake the handheld's screen | The TV's output is back and is the default again. | Nothing again. |

The same happens after a restart. With the TV on and the cable in, Windows starts with the TV as its sound output,
even when the TV shows another input.

While the portal runs, a Windows notification tells you each time the sound moves. You see it whatever is in front.
It starts with **Sound plays on** and names one of these:

- **PC speakers** for the handheld's own, or other speakers
- **Other screen** for the HDMI or DisplayPort of a TV or a monitor
- **headphones**

The portal goes by the kind of output Windows reports, never by a device's name. It cannot tell you the moment the TV
switches to another input, because Windows does not see that. Windows holds notifications back while **Do not
disturb** is on. It can turn that on by itself during a game or a full-screen app.

The portal does not choose where the sound plays. To hear it on the handheld, do one of these:

- Choose the handheld's speakers in Windows' **Settings > System > Sound**, and the TV there when you watch on it.
- Look in the TV's settings for an option that turns an HDMI port off when it is not selected. It is often under energy
  saving or HDMI-CEC. Windows then sees the TV go when you switch inputs and plays the sound on the handheld.
- Take the cable out when the TV is in use for something else.

## The Performance Mode page

On the ROG XBOX Ally X, the Settings page's **Performance mode** row opens a page with the performance modes of Armoury
Crate's Command Center. They are **Silent**, **Performance**, **Turbo** and **Windows**.

Each row shows the mode's sustained, slow and fast watt limits, as measured on the Ally X. The limits are those for the
power source the device is on now. The symbol under the title shows which, a plug or a battery. Armoury
Crate keeps one set for the charger and one for the battery. The rows change when you plug the charger in or out. The
active mode has a check, and has the focus when the page opens.

| Mode | On the charger | On battery |
|---|---|---|
| Silent | 13 / 16 / 20 W | 13 / 16 / 20 W |
| Performance | 17 / 21 / 26 W | 17 / 21 / 26 W |
| Turbo | 35 / 44 / 55 W | 25 / 30 / 36 W |
| Windows | 17 / 21 / 26 W | 17 / 21 / 26 W |

- **Silent** uses the least power and stays the coolest and quietest.
- **Performance** is the middle.
- **Turbo** uses the most and drains the battery fastest. In a game that already reaches its frame cap, it brings
  nothing.
- **Windows** goes back to Windows' own Balanced power plan. Windows' power mode stays as you chose it.

**A** sets the mode with the focus. It sets the power plan and Windows' power mode at once, as Command Center would. It
sets the watt limits through the helper (below). The letter in the header follows. The line under the title shows
what happened, such as a check with **Turbo**. When the watts were not written, a box says why. **B** goes back to the Settings page, and **☰** shows what the page does.

**Watt limits** is the row under the modes. Only an administrator may write the watts, so a small helper does that. You
install it once:

1. Press **A** on **Install**. Windows shows its administrator prompt.
2. Answer yes. The row then says **Installed**.

From then on, a mode you set here gets its watts too. The helper also sets the whole mode again a few seconds after you
plug the charger in or out. By then Armoury Crate has set its own mode for that power source. **A** on **Installed**
removes the helper, with the same prompt. Uninstalling the suite removes it too. Without the helper, a mode you set
here leaves the watts as Armoury Crate set them.

The helper is one of the suite's three parts that run as administrator. The other two are:

- Allow access in [USB HD Cam](apps/hdcam.md), which installs one driver
- Read the settings in [BIOS Reader](apps/bios.md), which only reads

The helper is a script in `C:\Program Files\windows-portable-suite\`, which only an administrator may change. The
scheduled task **Windows Portable Suite\Operating Mode** (Task Scheduler) runs it as the system account. The portal
only names the mode, as one letter in `C:\ProgramData\windows-portable-suite\operating-mode`. The watts come from the
helper's own table. What it did last is in `operating-mode-result` and `operating-mode.log` beside that file.

The helper also sets the mode again after a restart. It does so 20 seconds and 2 minutes after you sign in. By then
Armoury Crate's services have set their own mode at Windows' start.

Command Center keeps its own record of the mode. After a change here, it may still show the mode picked there.

The window fits the screen it is on. Its layout is made for the Ally's 1280 x 720, at Windows' 150 % scaling. It is
drawn larger on a larger screen, such as a TV, and smaller on a smaller one.

**With a second screen** attached, the portal and the suite's apps open on the screen they were last moved to. That is
**PC screen**, the handheld's own as Windows reports it built in, or **Other screen**, any other one of any make.
When that screen is not there, they open on Windows' main display.

To move the portal or an app to the other screen, use one of these:

- **Screen** on the Settings page, for the portal
- **LT**, when the row at the bottom shows **LT Screen**
- **Win + Shift + Left** (or **Right**) with its window in front, which works for every app of the suite

The row at the bottom shows those keys at its left, after a symbol of two screens with an arrow between them.

You can also drag the portal to the other screen. Take it by the name or the clock at its top, with a finger or
the mouse, drag it toward that screen, and let go. The portal is full screen without a title bar, so it does not follow the finger. It
moves once you let go, to the screen under your finger or the one in the direction of the drag. A short drag does
nothing. The suite's other apps cannot be dragged.

On a screen of another size, the app starts again there in a second or two, sized for that screen. A download or an
install finishes first, and the portal shows a clock until then.

The window always fills the screen it is on, exactly. Windows may move it or change its size, for example when you
attach a screen or change a resolution, the scaling or the display setup. The app then puts itself back on that
screen's full area a second or two later. When the screen now has another size, the app starts again there, sized for
it.

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\portal\app\` | The portal's program. `build.sha256` there is the checksum of the release zip it was installed from. |
| `%LOCALAPPDATA%\windows-portable-suite\portal\releases\<tag>\` | The release each app was installed from, kept for its uninstaller |
| `%LOCALAPPDATA%\windows-portable-suite\portal\installed.json` | Which release of each app the portal installed |
| `%LOCALAPPDATA%\windows-portable-suite\portal\portal.log` | The portal's log |
| `%APPDATA%\windows-portable-suite\portal.ini` | Its settings, such as the last tab |
| `C:\Program Files\windows-portable-suite\` | The Performance Mode helper, on the ROG XBOX Ally X once installed from its page |
| `C:\ProgramData\windows-portable-suite\` | The mode the helper applies, its last result and its log |
