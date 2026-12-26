<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Steam artwork from SteamGridDB

PCSX2 Manager and PPSSPP Manager give a game they put in Steam its pictures. It gets a cover in Steam's library and a
banner on its page. **Update Steam** puts them there. Without a key, the apps draw these pictures themselves:

- A PS2 disc brings no pictures in Steam's shapes. PCSX2 Manager draws them from its icon with the game's title.
- A PSP game carries its own icon and background. PPSSPP Manager draws them from those.

With a SteamGridDB API key of your own, Update Steam looks each game up on [SteamGridDB](https://www.steamgriddb.com) by
its title. It then takes the pictures with the most votes. PCSX2 Manager takes all of them from there. PPSSPP Manager
takes the cover, and keeps the game's own pictures for the rest.

## The key

The key is free. To get one:

1. Sign in on [SteamGridDB](https://www.steamgriddb.com) and open **Preferences** in your account.
2. Click the **API** tab at the top.
3. On the API page, click **Generate API Key**.
4. Copy the key.

Signed in, the API page is also at
[steamgriddb.com/profile/preferences/api](https://www.steamgriddb.com/profile/preferences/api).

Copy the key in a browser on the device. Then press **Steam artwork** on the Your games pane of PCSX2 Manager or PPSSPP
Manager:

- **X Paste** puts the copied key in the field. A tap on the field lets you type it instead.
- **R3** with the keyboard symbol (the right stick pressed) opens Windows' touch keyboard to type it. R3 again closes
  it.
- **A Save** keeps it. **Y Remove key** takes it out again, on a second press.
- **B** goes back without saving.

It is one key for the whole suite, so the other apps use it too. It is kept in
`%APPDATA%\windows-portable-suite\steamgriddb-key`, in your own user folder. The apps send it only to SteamGridDB. Leave
the key empty, or remove it, and the apps look nothing up. The pictures found before stay in use.

## How a game is looked up

The next **Update Steam** looks up each game marked for Steam by its title. It leaves out tags such as `(USA)` or `[!]`
from a file name. It takes the game with exactly that name, or else the first one SteamGridDB finds. Of each picture it
takes the one with the most votes. It skips pictures marked as adult, humor or epilepsy. A picture SteamGridDB does not
have stays drawn.

SteamGridDB's pictures are made by its users. Many redraw the game's art in Steam's style. Few look like the box of the
console version, and a smaller game may have none. A game may get the other game's pictures when its title is not its
name, or when another game has the same name.

## Your own pictures

The app looks up a game once and keeps what it found in its covers folder. A later change to Steam takes the same
pictures, also offline. The folders are:

- PCSX2 Manager: `%LOCALAPPDATA%\windows-portable-suite\windows-portable-pcsx2\covers\`
- PPSSPP Manager: `%LOCALAPPDATA%\windows-portable-suite\windows-portable-ppsspp\covers\`

You can put your own picture there in place of one, under the same name. The app then takes yours.
