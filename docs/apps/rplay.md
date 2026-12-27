<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

![Remote Play](../images/apps/rplay.webp){ .app-logo }

# Remote Play

Remote Play plays your **PS4** and **PS5** on the handheld, over your home network. It finds the consoles, wakes
them from rest mode and streams them full screen. The handheld's controls are the console's controller.

The app is the BC250 Bazzite Suite's [Console Link](https://robertotorino.github.io/bc250-bazzite/apps/consoles/),
made for the handheld, with the same protocol code. The handheld's graphics chip decodes the picture when it has a
video decoder, as in the ROG XBOX Ally X.

Remote Play is on the [portal](../portal.md)'s **Gaming** tab. **A** on its tile installs it, and then opens it. It
is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## What you need

- **Remote Play on the console.** Turn it on under Settings > System > Remote Play > Enable Remote Play.
- **Two switches, to wake the console from rest mode.** They are **Stay Connected to the Internet** and **Enable
  Turning On PS5 from Network**. On a PS5 they are under Settings > System > Power Saving > Features Available in
  Rest Mode. A PS4 has the same two under Settings > Power Saving Settings > Set Features Available in Rest Mode.
- **One home network** for the handheld and the console. The app does not play over the internet. A cable to the
  console and good Wi-Fi for the handheld make the smoothest stream.
- **Your PSN account ID.** This is the number of your PlayStation Network account, not your online name. PlayStation
  does not show it anywhere, but the sign-in on the [Register](#register) card reads it for you.

You can also type the account ID yourself. The app takes the number, for example `4782394583276428394`. It also
takes the 12-character code that ends with `=`, which other Remote Play apps show. The ID is the same for every
console you register with this account.

At the first search, Windows may ask whether Remote Play may use the network. Allow it for **private networks**,
such as your home network.

## The screen

Five cards are on the left: **Consoles**, **Register**, **My consoles**, **History** and **Settings**. The right
side, the pane, shows what the focused card does. The d-pad or the left stick moves the amber focus.

The row at the bottom lists every action with its button. Press the button, or tap the entry.

- **B** goes back from a list to its card.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

No button is grayed out. When a button cannot do its job now, press it and a box says why. The app
searches only when you press **X**.

## Consoles

The pane lists the consoles that answered the search. Each shows its name, its model, its address and its state,
**On** or **Rest mode**. It also shows whether the handheld is registered with it.

- **X Search the network** asks every PS4 and PS5 on the network. A console answers within two seconds when it is
  on, or in rest mode with Remote Play on.
- **A Change** on the **Search an address** row opens a page with its field. Use it for a console that the search
  does not find. The console shows its address under Settings > Network, View Connection Status.
- **Y Search the address** asks only that address. The consoles found before stay on the list.
- **A Register** on a console chooses it on the Register card.
- **A My consoles** on a registered console goes to it there.

A router can give a console a new address. When a registered console answers there, the app keeps the new address.

## Register

Register the handheld with a console before you play it. The handheld can then wake the console and play it with
your PSN account. The pane has a row for each thing it needs:

- **Console** is the console you chose on the Consoles card. **A Next console** steps through the ones the handheld
  is not registered with yet.
- **Account ID from the PlayStation sign-in** reads your account ID, see below.
- **Account ID** is for typing or pasting the ID yourself. **A Change** opens a page with its field.
- **PIN** is the 8-digit number that the console shows for a few minutes. **A Change** opens the page to type it.

To get the account ID from PlayStation:

1. Press **A Sign in**. The official PlayStation sign-in opens in your browser.
2. Sign in with the PSN account you use on the console. You then see a page that only says "redirect".
3. Copy the address of that page from the browser's address bar, within a few minutes.
4. Go back to the app. It takes the address by itself and fills in the account ID.

The app sends the code in that address to PSN once, and keeps the account ID.

To see the PIN on the console:

- **On a PS5**, open Settings > System > Remote Play > **Link Device**.
- **On a PS4**, open Settings > Remote Play Connection Settings > **Add Device**.

On the page of a field, **R3** (the right stick pressed) shows or hides Windows' touch keyboard. **X Paste** puts in
what you copied on the handheld. **A Keep** keeps the text, and **B** goes back without it.

Then press **X Register** while the console shows the PIN. The app uses the PIN once and never saves it. The console
then lists the handheld under Link Device (PS5) or Add Device (PS4).

## My consoles

The pane lists the consoles the handheld is registered with. Each shows its name, its model, its state at the last
search and whether it is in Steam.

**☰ Info** tells more about the console with the focus. It shows its model, its Remote Play version
and what runs on it. For a PS4 it also shows the system software. A PS4 Pro shows as one after you played it once.

- **A Play** plays the console full screen. When the console rests, the app wakes it first, which takes about 20
  seconds. When it answers at another address, the app searches for it. Two arrows turn on
  the screen until the picture comes, with the buttons that end the stream.
- **X Its page** opens the console's page.

### Playing

The handheld's buttons, sticks and triggers are those of the console's controller. The guide button is the PS
button.

You can also connect a DualShock 4 or DualSense to the handheld, by cable or over Bluetooth. Pair it with the
handheld, not with the console. Its touchpad and motion work, and so do the console's rumble and light bar.

**To end the stream, hold View, LB and RB together for two seconds**, as in a game of Game Loader. You can also
touch the screen and hold it for two seconds. The console keeps running. The app then shows how the stream went.
When the console ends the stream, or the network fails, the app comes back by itself.

## The console's page

**A** acts on the row with the focus. **B** goes back to My consoles.

| Row | What A does |
|---|---|
| Wake from rest mode | Turns the console on from rest mode. A search then shows it as On. |
| Test session | Starts a session and closes it after three seconds. This tests the registration and the connection. |
| Test stream | Also runs the stream for five seconds, without showing it. This tests the network and the decoding. |
| Resolution | Automatic, 360p, 540p, 720p or 1080p. Automatic is 1080p from a PS5 or a PS4 Pro, and 720p from a PS4. A PS4 that is not a Pro streams 720p at most. |
| Frame rate | 60 or 30 fps |
| Bitrate | Automatic, or 5 to 50 Mbit/s. Automatic is 15 Mbit/s at 1080p and 10 at 720p. Lower it when the picture stutters on Wi-Fi. |
| Picture | How the picture fits the screen, which is Fit, Stretch or Fill. See below. |
| Sound later by | 0 to 500 ms. The sound waits for a picture that comes late. |
| Low latency | A shorter sound buffer and the decoder's low-delay mode. You get less lag, and maybe a gap in the sound. |
| Login passcode | The 4-digit login passcode of the PSN account, when it has one. The console asks for it when a session starts. Type it on the page that opens. Leave the field empty to remove it. |
| In Steam | Adds the console to Steam's library as a game of its own, see below. |
| Rest mode | Puts the console in rest mode through a short session, on a second press within five seconds. A game on it stops. |
| Remove this console | Forgets the console and its Steam entry, on a second press within five seconds. To use it again, register again. A PS5 still lists the handheld under Link Device, so remove it there too. |

The three choices for **Picture** are:

- **Fit** shows the whole picture, with black bars where the shape differs.
- **Stretch** fills the whole screen and distorts the picture.
- **Fill** fills the whole screen and cuts off the picture's edges.

A change to the stream counts from the next stream. Each console has its own settings, and its Steam entry uses them
too.

**In Steam** makes an entry such as "Living room PS5 (Remote Play)", with pictures from the app's icon. Started from
Steam, also from its full-screen mode, it wakes the console when needed and streams it without the app's window.
Steam closes for the change and starts again. When the entry is there, **A** brings it up to date. **Y** takes it
out, on a second press.

## History

The pane lists the games you played through the app, newest first. Each shows the console, how long you played and
when you last did. While it streams, the app asks the console every 30 seconds which game runs, also when you
started from Steam. It does not see what you play on the console itself. **X Clear** forgets it all, on a second
press within five seconds.

## Settings

**A** changes a setting.

| Setting | Default | What it does |
|---|---|---|
| Personal details | Hidden | Masks your PSN account ID, your online ID and the consoles' addresses on the screen. **Shown** shows them in full. |

When they are hidden, you see only the last four characters of the account ID and the last part of an address
(`•••.•••.•••.20`). Of the online ID you see nothing.

The last row, **The app's log**, shows the log in the pane. The d-pad scrolls it, and **B** goes back. The log
always masks the personal details, whatever the setting.

## Privacy

What the app sends, and to whom:

- **To your consoles, on your own network.** The app sends the account ID once, when you register. After that it
  sends the keys from the registration, to wake the console and start a session. During a stream it sends your
  controller's input. It also asks the console which game runs, for the history. That answer stays on the handheld.
- **To PlayStation (PSN), only with the sign-in.** The app sends the one-time code from the sign-in once, to read
  your account ID and online ID. You sign in in your browser, so the app never sees your password.
- **To nobody else.** The app has no statistics and no crash reports.

The names of the consoles, such as PS4-728 or Living room PS5, are not masked. When you gave a console your own
name, check for it before you share a log or the statistics of a stream. The app does not keep the online ID. **In
Steam** writes the console's name into Steam's list of non-Steam games on the handheld.

## When it does not work

- **The search finds nothing:** check that Remote Play is on, and that the console is on or in rest mode with the
  two switches on. Try **Search an address** with the console's address.
- **Windows does not let the app use the network:** allow it in Windows Security > Firewall & network protection >
  Allow an app through firewall.
- **Registration: no answer:** the console must show the PIN while you register, and the PIN works only for a few
  minutes. The PIN is under Link Device on a PS5 and Add Device on a PS4.
- **The console was switched off completely:** Play, Wake and the tests reach only a console that is on, or in rest
  mode with the two switches on. See [What you need](#what-you-need).
- **Remote Play is already in use:** another device has a session with the console. Close it there.
- **The console asks for the login passcode:** set it on the console's page, under **Login passcode**.
- **Test session works, but the stream does not start:** the stream uses UDP ports 9296 and 9297 of the console. A
  firewall or a router may block them. Try **Test stream** on the console's page.
- **The picture stutters:** lower the bitrate or the resolution on the console's page, or bring the handheld closer
  to the Wi-Fi. Each stream writes statistics to the `streams` folder, a line for every second. They show where it
  stuttered. See [Files](#files).
- **The controller does nothing in the stream:** the log names each controller the stream found. A DualShock 4 or
  DualSense must be connected to the handheld. While it is still paired with the console, its PS button connects it
  there, and the console then ends Remote Play.

## Install it on its own

The portal installs it. To install it on its own, download `wp-rplay-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-rplay-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-rplay-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-rplay-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the log, the registered consoles and the history stay. |
| `--uninstall --purge` | Also remove the settings, the log, the history and the registered consoles with their keys |

A console's Steam entry starts the installed program. Take it out in the app before you uninstall, or remove it in
Steam itself.

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-rplay\app\` | The program, `Remote-Play.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-rplay\consoles.json` | The registered consoles, their keys and their stream settings. With the keys, anyone on your network could start a session with your account, so share this file with nobody. It stays on this device, and not in the roaming `%APPDATA%`. |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-rplay\history.json` | The games played and their time |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-rplay\streams\` | Each stream's statistics, a line per second, the newest 20 |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-rplay\windows-portable-rplay.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-rplay.ini` | The settings, the account ID and the address searched last |

## License

AGPL-3.0. The protocol code comes from [chiaki-ng](https://github.com/streetpea/chiaki-ng), through Console Link.
chiaki-ng is AGPL-3.0-only with an OpenSSL exception. The README in the app's folder says which files that are.

The release brings FFmpeg (LGPL-2.1-or-later), linked into the app's native core, and SDL 3 (Zlib). Their licenses
are in THIRD-PARTY-NOTICES.txt beside the program.
