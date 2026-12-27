<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

![DatStation](../images/apps/datstat.webp){ .app-logo }

# DatStation

DatStation brings PlayStation knowledge to your handheld. It has a quiz against the clock, the history of the
consoles, their system software versions, region codes, user guides and PS news.

It is the PlayStation knowledge part of the [DatStation](https://github.com/RobertoTorino/DatStation) app for
Android. The BC250 Bazzite Suite has the same app as Bazzite DatStation. It keeps your quiz scores and trophies on
the handheld.

DatStation is on the [portal](../portal.md)'s **Gaming** tab. **A** on its tile installs it, and then opens it. It
is also in the Start menu, in the **Windows Portable Suite** folder. It opens full screen. **B** goes back, and
**⧉** (View) exits it.

## The front page

The front page has seven tiles, each with a controller shape:

- **PlayStation Quiz**
- **PlayStation History**
- **System Versions**
- **Region Codes**
- **User Guides**
- **PS News**
- **Scores & Trophies**

The d-pad moves between them. **☰ Info** says what the tiles open. By touch, one tap
gives a tile the focus and a second tap opens it. **B** on a page goes back to its tile.

The app uses symbols where it can, with the words behind **Info**. See [The symbols](../portal.md#the-symbols).

| Button | On the front page |
|---|---|
| **A** | Open the tile's page. **User Guides** opens Sony's site in your browser. |
| **Y** | Add to Steam, or Update in Steam once it is there |
| **X** | Take out of Steam, on a second press within five seconds |
| **☰** (Menu) | About the app. On a page, the information of that page. |
| **⧉** (View) | Exit |

### In Steam

**Y** adds DatStation to Steam's library as a non-Steam game, for every Steam user on the handheld. Its artwork
comes from the app's icon. You can then start it from Steam, also from its full-screen mode.

Steam closes for the change and starts again afterward. Once DatStation is there, **Y** brings the entry up to date.
**X** takes it out again with its artwork, on a second press. Your other non-Steam games stay as they are.

Without Steam on the handheld, the row at the bottom leaves these buttons out.

## PlayStation Quiz

Pick a category with the d-pad and press **A**. The number at the bottom is how many questions the category has.

- **Quick Quiz** has 6 questions from all categories, and saves nothing.
- The others are ALL, TRUE/FALSE, PS1 to PS5, PSVITA, PSP, CONTROLLER, GENERAL, DIALOGUE and APPS.

A round starts with 42 seconds on the clock:

- A right answer adds 5 seconds and the points of the question
- A wrong answer or a skip takes 5 seconds

The clock stops while an answer shows and while the game is paused. The right answer turns green and a wrong choice
red. After a wrong answer the app names the right one, sometimes with an explanation. A game repeats a question only
when the category has no new ones left.

| Button | In a round |
|---|---|
| **d-pad** | Move between the answers |
| **A** (or a tap) | Answer |
| **X** | Skip the question, for 5 seconds |
| **Y** | Pause. Press it again to resume. |
| **LB** | Music on or off. The app remembers it. |
| **B** | Leave the round, on a second press within five seconds. The round is lost. |

With a keyboard, the keys **1** to **4** answer too.

The round ends when you answered all questions, or when the clock runs out. The results show the right and wrong
answers, the time left, the score and the share of right answers.

A complete round also gets a review with a star:

| Star | Right answers |
|---|---|
| Bronze | 50 % and more |
| Silver | 75 % and more |
| Gold | 95 % and more |

A round with every answer right is a **Perfect round**. **A** (Next round) then asks five questions more, and you
keep the score and the clock. After any other round, **A** (Retry) starts the category again from zero. **B** goes
back to the categories.

Every finished round of a saved game adds a score to Scores & Trophies. A perfect round adds a Perfect trophy. The
quick quiz adds nothing. The music plays during a round.

## PlayStation History

This page lists every console since 1994, from the PlayStation to the PlayStation 5 and the PlayStation Portal. The
Sony PSX is there too, and so are both handhelds, the PlayStation Portable and the PlayStation Vita.

Beside the list you see how many the console sold, how many titles it had, and a short overview of its legacy. **A**
opens pictures of it on the web, in your browser.

## System Versions

The systems are in a list, from the PlayStation 6 to the PlayStation 1. The PlayStation 6 is a placeholder until
there is one.

Beside the list is every system software release of the system with the focus. Each has its version, its release
date and its notes. Some also have their region, model, color, size and hardware facts.

**A** or right goes into the versions. Up and down on the d-pad scroll them, and so does a finger. **B** goes back
to the list.

## Region Codes

This page says what the start of a title ID means, such as PPSA, ELJM, BCES or SLUS. A table for each PlayStation
shows the market and the publisher. For the PS1 and PS2, it also says what the last digit of the model number means
for the region. The list and the text work as on System Versions.

## User Guides

The tile opens Sony's online user guides for every PlayStation product (`manuals.playstation.net`) in your browser.

## PS News

This page shows the latest announcements from PlayStation.Blog, newest first. It needs an internet connection, and
loads them only when you open the page. Under the list is when the post with the focus appeared.

| Button | On PS News |
|---|---|
| **A** | Open the post in your browser |
| **X** | PlayStation's Upcoming Games page |
| **RB** | New Releases in the PlayStation Store |
| **Y** | Load the news again |

The app opens only links to PlayStation's own sites, which are `playstation.com`, `blog.playstation.com` and
`store.playstation.com`. It blocks any other link, and a box says so.

## Scores & Trophies

This page shows your best score, your top ten rounds and your trophies, newest first. Each round has its category
and its time. **X** clears every score and trophy, on a second press within five seconds. You cannot undo that.

## Install it on its own

The portal installs it. To install it on its own, download `wp-datstat-v<x.y.z>.zip` and `SHA256SUMS` from its release.
Then run this in PowerShell, in that folder:

```powershell
(Get-FileHash wp-datstat-v<x.y.z>.zip).Hash -eq (-split (Get-Content SHA256SUMS))[0]   # True: the download is intact
Expand-Archive wp-datstat-v<x.y.z>.zip . -Force
powershell -ExecutionPolicy Bypass -File wp-datstat-v<x.y.z>\install.ps1
```

It then gets a Start-menu entry and a Desktop shortcut. Afterward the installer asks whether to remove the download.

| Option | |
|---|---|
| `--no-desktop-shortcut` | The Start-menu entry only |
| `--uninstall` | Remove the app. The settings, the scores and the log stay. |
| `--uninstall --purge` | Also remove the settings, the scores and the log |

## Files

| Where | What |
|---|---|
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-datstat\app\` | The program, `DatStation.exe` |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-datstat\scores.json` | The quiz scores and trophies |
| `%LOCALAPPDATA%\windows-portable-suite\windows-portable-datstat\windows-portable-datstat.log` | The log |
| `%APPDATA%\windows-portable-suite\windows-portable-datstat.ini` | The settings, such as the music on or off |
| Steam's `userdata\<user>\config\shortcuts.vdf` and `grid\` | The non-Steam game and its artwork. **Y** adds them, and **X** removes them. |

## Privacy

The app collects no personal data and sends none. It has no accounts, no analytics and no crash reports. It goes
over the network only when you ask for it:

- When you open PS News, it loads the feed from `blog.playstation.com` over HTTPS. The request names the app as
  `windows-portable-datstat/<version>`.
- When you open a PlayStation page or a picture search, your browser loads it.

Your scores and settings stay in the files above.

## When something does not work

- **"Could not load announcements":** the handheld has no internet, or the feed did not answer. The box says
  why. **Y** tries again.
- **"Blocked unexpected link":** a post in the feed points outside PlayStation's sites, which the app does not open.
- **No music:** the music needs an audio output. Check that the row at the bottom shows **LB Music off**, because
  the music is on then. The quiz plays the same without it.
- **"Steam was not changed: Steam did not close":** Steam did not close within 30 seconds, and nothing was changed.
  Close Steam yourself and press **Y** again.
- **"Steam has no users on this system yet":** sign in to Steam once, then press **Y** again.
