<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# How to write the text

The standard for every text a person reads: the wiki, the READMEs, the text in the apps' windows (hints, tooltips,
dialogs, notes, labels, log lines), the portal's texts in `portal/apps.toml` and the messages the scripts print. It is
the BC250 suites' standard (owner, 12-11-2026), taken over on 26-12-2026. The CHANGELOGs are history and stay as they
are. A new CHANGELOG entry follows this standard too.

`tools/text_check.py` checks a text by these rules, with LanguageTool (spelling, grammar, American English) and
Vale (style, readability). Run `.venv-windows\Scripts\python.exe tools\text_check.py --details FILE` after writing. A text is done when it
has nothing left to fix: every problem is fixed, or is a false alarm. Vale's advice (passive voice, wordy phrases)
is taken where the sentence reads better for it. Then read it back as the person who uses the app.

## The rules

1. **Purpose first.** Say what the reader gets before you say how it works. The file path and the setting behind it
   come later, or in the Files section.
2. **One fact per sentence.** Keep sentences under 25 words. Never over 30.
3. **No chains.** Do not join facts with a semicolon. Do not go on after a colon with more of the sentence. Do not
   hide a fact in parentheses. Put a short name or a unit in parentheses, nothing longer than four words.
4. **A list for three or more parts.** When a sentence would name three or more things with their details, make it
   a list. A list item that is not a sentence has no period and no semicolon.
5. **Explain a term the first time.** Write "the firmware, the software inside the
   camera", not just "the firmware". Write the project's own terms only after they are explained.
6. **Talk to the reader.** Write "you" and say what they see and do. Name the labels in the window in **bold**,
   exactly as the window shows them.
7. **Plain words, in American English.** "Turn on" over "enable", "remove" over "uninstall it from the system",
   "restart" over "reboot". The manual is **the wiki**. American English, also in labels: color, gray, canceled,
   behavior, license, catalog, labeled, authorized; **check** and **uncheck** a box, never tick or untick; **ID**;
   afterward, toward; anymore.
8. **No long text in the window** (owner, 01-11-2026). A hint under a control is one or two short lines. A longer
   explanation goes behind an info symbol (core's `InfoButton`) in its group, with a link to the wiki.
9. **Dialogs ask one question.** The first line is the question. Then what will happen, one fact per line. The last
   line says when Windows will ask for your permission.
10. **Correct facts, never change them.** A rewrite keeps every command, path, number, link and limit. When the old
    text was wrong, fix it and say so in the CHANGELOG.

## What stays

- **Headings** stay word for word, so the links to them keep working.
- **Button and field labels** change only to correct their English (Untick becomes Uncheck). The tests and the wiki
  that name a label change with it.
- **The disclaimer** and the names of other companies' products stay as they are.
- **Commands, paths, code and numbers** stay exactly as they are. So do the strings the code compares or parses,
  and settings keys.
