<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![sFTP Tools](../images/apps/sftp.webp){ .app-logo }

# sFTP Tools

sFTP Tools moves files between the handheld and another computer. It uses **SFTP**, the file transfer of SSH. It can
also start or stop that computer's SSH server.

The other computer can be any computer with an SSH server, such as a NAS, a Linux PC, a Raspberry Pi or a BC-250
with Bazzite. The app is the BC250 Bazzite Suite's [SFTP
Tools](https://robertotorino.github.io/bc250-bazzite/apps/sftp/), made for the handheld. Uploads and downloads wait
their turn in a queue, while you go on browsing.

sFTP Tools is on the [portal](../portal.md)'s **Utilities** tab. **A** on its tile installs it, and then opens it.
It is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## What you need

- **The other computer's SSH server** (`sshd`) runs, and its firewall lets it through. On Bazzite, run `sudo
  systemctl enable --now sshd` once in a terminal. `hostname -I` prints the address to connect to. The wiki of the
  BC250 suite has the [whole setup](https://robertotorino.github.io/bc250-bazzite/apps/sftp/#set-up-the-host),
  password logins included.
- **Your account on it.** You need its username, and its password or a key.
- **An SSH server that signs with SHA-2.** That is OpenSSH 7.2 (2016) or newer, which every current system has. The
  app refuses an older one that offers only SHA-1 (`ssh-rsa`). It also refuses an RSA key that can sign only with
  SHA-1.
- **A network you trust**, for both. Do not forward port 22 from your router to the internet.

Nothing is installed on the other computer.

## The screen

Six cards are on the left: **Connection**, **Server's files**, **This device**, **Transfers**, **SSH server** and
**Settings**. The right side, the pane, shows what the focused card does. The d-pad or the left stick moves the
amber focus.

The row at the bottom lists every action with its button. Press the button, or tap the entry.

- **B** goes back, a folder up or from a list to its card.
- **⧉** (View) exits the app. While a transfer runs or waits, it asks for a second press.
- **☰** (Menu) opens the information of the pane that shows. The **information icon** at the pane's top right does
  the same by touch.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

No button is grayed out. When a button cannot do its job now, press it and a box says why. Nothing
connects before you press **X**.

## Connection

The pane has a row for each field: **Host**, **Port** (22), **User**, **Password** and **Key**.

- **A Change** on the host, the port, the username or the password opens a page with that field. **R3** (the right
  stick pressed) shows or hides Windows' touch keyboard. **X Paste** puts in what you copied on the handheld. **A
  Keep** keeps the text, and **B** goes back without it.
- **A Next key** on the Key row steps through the private keys in `%USERPROFILE%\.ssh`. Those are `id_ed25519` and
  the files with a `.pub` beside them. With no key chosen, the app uses the default keys and the SSH agent. With a
  key, the password is the key's passphrase.
- **X Connect** connects, and **X Disconnect** disconnects. While transfers run, disconnecting asks for a second
  press, because they stop.

The first time, a box shows the server's key, such as `ED25519 SHA256:…`. Check that it is the right server:

1. Run `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the server.
2. Compare what it prints with what the app shows.
3. When they are the same, press **X Trust and connect**.

The app then adds the key to `%USERPROFILE%\.ssh\known_hosts`, which Windows' own `ssh` uses too. It never removes a
key from that file.

The app remembers a server you connected to, with its host, port, username and key. It is listed under the fields.
**A Fill in** puts it in the fields. **Y Forget** forgets it on a second press.

The app keeps a password until it closes, and never saves it. A password without a key needs at least 8 characters,
with a capital, a number and a special character. Without them the app does not connect.

## Server's files

The pane shows the server's folders. It starts at your home there, which the app shows as `~` (`~/Games`). Folders
come first, with a **›**. Files show their size.

- **A Open** opens a folder. **A Download** on a file downloads it.
- **X Download** downloads the folder with the focus, with everything in it.
- **Y Delete** deletes the file or folder on the server, on a second press within five seconds.
- **B** goes a folder up, and from your home back to the card. The **‹** row at the top goes above your home.

A download goes to the folder that is open on the **This device** card. While that card shows the places, it goes to
your Downloads folder. The characters that Windows does not allow in a name (`< > : " | ? *`) become `_`.

## This device

The pane shows your Downloads, Documents, Desktop and Games folders, as far as they are there. Every drive comes
after them, also an SD card or a USB stick. These are the places.

- **A Open** opens a folder. **A Upload** on a file uploads it to the folder that is open on the Server's files
  card.
- **X Upload** uploads the folder with the focus, with everything in it.
- **Y Delete** deletes the file or folder from the handheld, on a second press within five seconds.
- **B** goes a folder up, and from the places back to the card.

You can only open the places themselves. The app does not upload or delete a whole place or drive. It remembers the
folder you were in.

## Transfers

The pane lists every upload (**↑**) and download (**↓**). They run one at a time, in the order you asked for them.
The running one shows its percentage and its speed. You can browse and use the SSH server card meanwhile.

- **A Try again** on a failed transfer queues it again.
- **X Clear finished** takes the done and the failed transfers off the list.
- **Y Stop all** stops the running transfer and the waiting ones, on a second press. A file that is half moved stays
  as it is.

Transfers also stop when the connection ends or the app closes. With **Sound when a transfer is done** on, Windows'
own sound plays after each transfer.

## SSH server

This card is about the SSH server (`sshd`) of the computer you are connected to. That computer needs a Linux with
systemd, such as Bazzite.

- **A Read the state** asks whether the server runs.
- **X Start sshd** starts it. **X Stop sshd** stops it, on a second press. Your connection stays, but nobody can
  make a new one until `sshd` is started again on that computer.
- **Y sshd_config** shows `/etc/ssh/sshd_config`. Scroll through it with the d-pad, and go back with **B**. Change
  the file on the computer itself, or with the Server Manager of the BC250 app.

To start and stop the server, that computer must allow `sudo` without a password (`sudo -n`). When it asks for a
password, the app shows the error and nothing changes.

## Settings

**A** steps a setting to its next value. A change counts from the next transfer. Compression counts from the next
connection.

| Setting | Default | What it does |
|---|---|---|
| If a file is there already | Skip it | Skip the file, or overwrite it. |
| Hidden files | Not shown | Show names that start with a dot, and Windows' hidden and system files. |
| Speed limit | None | 1, 5, 10 or 50 MB/s for each transfer. |
| Downloaded files | The server's times | A downloaded file keeps the time the server has for it, or gets the time of the download. |
| Compression | On | zlib compression on the connection. It makes text faster, and does not help with pictures or videos. |
| Sound when a transfer is done | On | Windows' own sound. |

The last row, **The app's log**, shows the log in the pane. The d-pad scrolls it, and **B** goes back. The log never
holds a password, a host or a username.

## Install it on its own

The portal installs it. To install it on its own, download `wp-sftp-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-sftp-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-sftp-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-sftp-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings and the log stay. |
| `--uninstall --purge` | Also remove the settings and the log |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-sftp\app\` | The program, `sFTP-Tools.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-sftp\windows-portable-sftp.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-sftp.ini` | The settings, the fields and the remembered servers. Never a password. |
| `%USERPROFILE%\.ssh\known_hosts` | The servers' keys you trusted, shared with Windows' own `ssh`. The app never removes one. |
