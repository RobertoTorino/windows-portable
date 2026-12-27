# SPDX-License-Identifier: GPL-3.0-or-later
"""The words behind a row's Info: what a package or a program is, who uses it, what is wrong and what to do. Rich text,
without a window."""

from __future__ import annotations

from collections.abc import Iterable
from html import escape
from urllib.parse import quote

from bc250_core import SUITE_MANUAL_URL
from bc250_core.platform import private

from .dependencies import App, Dependency, DependencyStatus, ExternalTool, ToolSource, is_program, refused_fix, release
from .system import Source, Update

SHOWN = 12                              # updates listed; the rest by name


def _app_name(owner: str, apps: dict[str, App]) -> str:
    app = apps.get(owner)
    return app.name if app else owner


def _manual_link(source: ToolSource, apps: dict[str, App]) -> str:
    """The owner's name, linked to its chapter in the wiki, or to the address its catalog entry names."""
    label = escape(_app_name(source.owner, apps))
    app = apps.get(source.owner)
    url = app.manual if app and app.manual else SUITE_MANUAL_URL + f"apps/{quote(source.owner, safe='-')}/"
    if source.anchor:
        url += f"#{quote(source.anchor, safe='-')}"
    return f"<a href='{escape(url, quote=True)}'>{label}</a>"


def _short_path(path: str) -> str:
    """*path* with the user's folders as %LOCALAPPDATA%, %APPDATA% and %USERPROFILE%: no user name on screen."""
    return private(path)


def _names(items: Iterable[str]) -> str:
    return ", ".join(items)


def tool_advice(tool: ExternalTool, installed: frozenset[str], apps: dict[str, App], note: str = "") -> str:
    """What a missing tool keeps from working: the features of the installed apps that use it."""
    sources = [source for source in tool.sources if source.owner in installed]
    if not sources:
        return ""
    name = " or ".join(tool.executables) if len(tool.executables) > 1 else tool.name
    lead = (f"{escape(note)} Install a {escape(tool.name)} that has it" if note else f"Install {escape(name)}")
    rows = [f"{_manual_link(source, apps)}: {escape(source.usage)}"
            f"{' <b>(required)</b>' if source.need == 'required' else ''}" for source in sources]
    how = f" winget installs it: <code>winget install --id {escape(tool.winget)}</code>." if tool.winget else ""
    if len(rows) == 1:
        return f"<b>Advice:</b> {lead} to be able to use {rows[0]}{how}"
    items = "".join(f"<li>{row}</li>" for row in rows)
    return f"<b>Advice:</b> {lead} to be able to use:<ul style='margin:0;'>{items}</ul>{how.strip()}"


def package_advice(result: DependencyStatus, apps: dict[str, App]) -> str:
    """What to do about a missing, wrong or vulnerable package, and which apps it keeps from working."""
    name = escape(result.dependency.name)
    parts = []
    for env in result.missing + result.unmet:
        users = escape(_names(_app_name(owner, apps) for owner in env.owners))
        if is_program(env.environment):             # the program carries it: only a release of the app changes it
            parts.append(f"{users} carries {name} in its program. A release of {users} with the {name} it needs "
                         "brings it, from the portal.")
            continue
        parts.append(f"Fix installs {name} in {escape(_short_path(env.environment))}, which {users} needs. "
                     "Installing the app again from the portal does too.")
    fixes = {}
    for version, vuln in result.vulnerabilities:
        if vuln.fixed:
            fixes.setdefault(version, []).append(vuln.fixed)
    users: dict[str, list[str]] = {}
    specifiers = {source.owner: source.specifier for source in result.dependency.sources}
    for env in result.environments:
        if env.version not in fixes:
            continue
        refusing = refused_fix(result.dependency, env)[1]
        for owner in refusing:                      # the fix is a release this app does not accept: not for Fix
            fixed = max(fixes[env.version], key=release)
            parts.append(f"{escape(fixed)} fixes the known vulnerabilities of {name} {escape(env.version)}, but "
                         f"{escape(_app_name(owner, apps))} accepts only {escape(specifiers[owner])}. Fix cannot "
                         f"install it: a version of {escape(_app_name(owner, apps))} that accepts it has to come "
                         "first.")
        if not refusing and is_program(env.environment):
            fixed = max(fixes[env.version], key=release)
            owners = escape(_names(_app_name(owner, apps) for owner in env.owners))
            parts.append(f"{escape(fixed)} fixes the known vulnerabilities of {name} {escape(env.version)}. "
                         f"{owners} carries {name} in its program, so a release of {owners} with {escape(fixed)} or "
                         "newer brings the fix, from the portal.")
        elif not refusing:
            users.setdefault(env.version, []).extend(_app_name(owner, apps) for owner in env.owners)
    for version, names in users.items():
        fixed = max(fixes[version], key=release)
        parts.append(f"Update {name} {escape(version)} to {escape(fixed)} or newer for "
                     f"{escape(_names(dict.fromkeys(names)))}. That release fixes the known vulnerabilities.")
    return ("<b>Advice:</b> " + " ".join(dict.fromkeys(parts))) if parts else ""


def needs_update_text(result: DependencyStatus, apps: dict[str, App]) -> str:
    """Why the package must be updated, per environment: the app wants a newer one, or a release fixes a known
    vulnerability."""
    reasons = []
    specifiers = {source.owner: source.specifier for source in result.dependency.sources}
    for env in result.needs_update:
        reasons.extend(f"{_app_name(owner, apps)} needs {specifiers[owner]}, installed is {env.version}."
                       for owner in env.outdated)
        if env.fixes:
            fixed = max((vuln.fixed for vuln in env.fixes), key=release)
            reasons.append(f"{fixed} fixes known vulnerabilities in {env.version}.")
    return " ".join(dict.fromkeys(reasons))


def about_text(item: Dependency | ExternalTool, apps: dict[str, App]) -> str:
    """What it is, and what each app uses it for."""
    parts = [f"<p>{escape(item.description)}</p>"]
    if isinstance(item, ExternalTool):
        if item.root:
            parts.append("<p><b>Needs an administrator.</b> Windows asks before it runs.</p>")
        rows = "".join(f"<li><b>{escape(_app_name(source.owner, apps))}</b> ({source.need}): "
                       f"{escape(source.usage)}</li>" for source in item.sources)
        commands = ", ".join(item.executables) or ", ".join(item.locations)
        parts.append(f"<p>Looked for: {escape(commands)}</p>")
    else:
        users: dict[str, list[str]] = {}            # the same version for many apps is one row
        for source in item.sources:
            users.setdefault(source.specifier, []).append(_app_name(source.owner, apps))
        rows = "".join(f"<li><b>{escape(specifier)}</b>: {escape(_names(names))}</li>" for specifier, names in users.items())
        parts.append(f"<p>Python package on <a href='https://pypi.org/project/{quote(item.name)}/'>PyPI</a>.</p>")
    parts.append(f"<p>Used by:</p><ul>{rows}</ul>")
    return "".join(parts)


def _absent(owners: Iterable[str], installed: frozenset[str], apps: dict[str, App]) -> str:
    names = [_app_name(owner, apps) for owner in owners if owner not in installed and apps.get(owner, App("", "")).launchers]
    return f"<p>Not installed here: {escape(_names(names))}.</p>" if names else ""


def package_text(result: DependencyStatus, installed: frozenset[str], apps: dict[str, App]) -> str:
    """A package's Info: what it is, the version in each app, PyPI's latest, its vulnerabilities and what to do."""
    lines = []
    for env in result.environments:
        users = escape(_names(_app_name(owner, apps) for owner in env.owners))
        text = f"{users}: <b>{escape(env.version or 'missing')}</b>"
        if env.unmet:
            text += f" (not what {escape(_names(_app_name(owner, apps) for owner in env.unmet))} needs)"
        lines.append(text)
    parts = [about_text(result.dependency, apps)]
    if lines:
        parts.append(f"<p>{'<br>'.join(lines)}</p>")
    parts.append(f"<p>Latest on PyPI: {escape(result.latest or result.error or 'unknown')}</p>")
    if result.vulnerabilities:
        rows = "".join(f"<li><a href='{escape(vuln.url, quote=True)}'>{escape(vuln.id)}</a> in {escape(version)}"
                       f"{': ' + escape(vuln.summary) if vuln.summary else ''}"
                       f"{f' (fixed in {escape(vuln.fixed)})' if vuln.fixed else ''}</li>"
                       for version, vuln in result.vulnerabilities)
        parts.append(f"<p><b>Known vulnerabilities</b></p><ul>{rows}</ul>")
    elif result.cve_error:
        parts.append(f"<p>Vulnerabilities could not be checked: {escape(result.cve_error)}</p>")
    advice = package_advice(result, apps)
    if advice:
        parts.append(f"<p>{advice}</p>")
    if result.capped:
        parts.append(f"<p><b>Move cap</b> lets {escape(_names(_app_name(owner, apps) for owner in result.capped))} take "
                     f"{escape(result.latest)}, in this checkout.</p>")
    return "".join(parts) + _absent((source.owner for source in result.dependency.sources), installed, apps)


def tool_text(tool: ExternalTool, path: str, installed: frozenset[str], apps: dict[str, App]) -> str:
    """A program's Info: what it is, where it was found, and what a missing one keeps from working."""
    text = about_text(tool, apps)
    if path:
        return text + f"<p>Found: {escape(private(path))}</p>"
    advice = tool_advice(tool, installed, apps)
    return text + (f"<p>{advice}</p>" if advice else "")


def update_row(update: Update) -> str:
    """"node 26.13.0_1 → 26.13.0_2"; a package pip would add: "pytest 9.2.0 (missing)"."""
    if not update.current:
        return f"{update.name} {update.latest}" + (" (missing)" if update.latest else "")
    return f"{update.name} {update.current} → {update.latest}" + (" (major)" if update.major else "")


def source_text(source: Source) -> str:
    """Info of one of the machine's sources, an emulator or a pin: what it is, what is newer and what needs care."""
    parts = [source.about]
    if source.error:
        parts.append(f"<p><b>Could not be checked:</b> {escape(source.error)}</p>")
    if source.problem:
        parts.append(f"<p><b>{escape(source.problem)}</b></p>")
    if source.updates:
        rows = "".join(f"<li>{escape(update_row(update))}</li>" for update in source.updates[:SHOWN])
        rest = source.updates[SHOWN:]
        more = f"<p>And {len(rest)} more: {escape(_names(update.name for update in rest))}.</p>" if rest else ""
        parts.append(f"<ul>{rows}</ul>{more}")
    if source.note:
        parts.append(f"<p><b>{escape(source.note)}</b></p>")
    if source.held:
        parts.append(f"<p>Held back by requirements-dev.txt: {escape(_names(update_row(u) for u in source.held))}.</p>")
    if source.links:
        parts.append("<p>" + " · ".join(f"<a href='{escape(url, quote=True)}'>{escape(text)}</a>"
                                        for text, url in source.links) + "</p>")
    return "".join(parts)
