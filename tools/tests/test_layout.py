# SPDX-License-Identifier: GPL-3.0-or-later
"""Every app of every suite has the same layout: its Python package(s) and images/ directly in <suite>/apps/<name>/, no
wrapper folder; the Nexus apps in dev/<name>/ (Nexus Dashboard, Nexus Release Tool, Nexus
Installer Tests, Nexus Sound Lab, Nexus Deps) the same."""

from __future__ import annotations

import re
from pathlib import Path

SUITE = Path(__file__).resolve().parents[2]         # the checkout
SKIP = {"tests", "__pycache__", ".pytest_cache"}


def _suites() -> list[Path]:
    """Every suite: the root itself when it has portal/apps.toml (this repository), else a folder under the root
    with one."""
    if (SUITE / "portal" / "apps.toml").is_file():
        return [SUITE]
    return sorted(p for p in SUITE.iterdir() if p.is_dir() and (p / "portal" / "apps.toml").is_file())


def _apps() -> list[Path]:
    folders = [suite / "apps" for suite in _suites()] + [SUITE / "dev"]
    return sorted(path for folder in folders if folder.is_dir() for path in folder.iterdir()
                  if (path / "VERSION").is_file() and path != SUITE / "dev" / "shared")      # a package, no app


def _visible(path: Path, app: Path) -> bool:
    parts = path.relative_to(app).parts
    return not (set(parts) & SKIP) and not any(part.startswith(".venv") for part in parts)


def test_packages_sit_at_the_app_root():
    """apps/<name>/<package>/__main__.py, never apps/<name>/<folder>/<package>/__main__.py."""
    nested = [str(main.relative_to(SUITE)) for app in _apps() for main in app.rglob("__main__.py")
              if _visible(main, app) and main.parent.parent != app]
    assert not nested, f"packages in a wrapper folder: {', '.join(nested)}"


def test_every_app_has_a_package_and_images_at_its_root():
    for app in _apps():
        if not any(app.glob("*/__main__.py")) and not any(app.glob("*.sh")):
            raise AssertionError(f"{app.name}: no package or script at the app root")
        assert (app / "images").is_dir(), f"{app.name}: no images/ at the app root"


def _windows(suite: Path) -> bool:
    return (suite / "SYSTEM").is_file() and (suite / "SYSTEM").read_text(encoding="utf-8").strip() == "windows"


def _installer(app: Path) -> Path:
    """An app's installer: install.ps1 in a Windows suite (windows-portable), install.sh everywhere else: a Nexus
    app in dev/ too, which has an install.ps1 beside it where it installs on Windows."""
    windows = app.parent.name == "apps" and _windows(app.parent.parent)
    return app / ("install.ps1" if windows else "install.sh")


def _installers() -> list[Path]:
    """Every installer, with the install.ps1 a Nexus app has beside its install.sh (Nexus Release Tool and Nexus
    Dashboard on Windows)."""
    return [*(_installer(app) for app in _apps()),
            *(app / "install.ps1" for app in _apps() if _installer(app).name != "install.ps1"
              and (app / "install.ps1").is_file()),
            *(suite / "portal" / "install.sh" for suite in _suites() if not _windows(suite))]


def test_every_app_has_an_installer_at_its_root():
    missing = [f"{app.name} ({_installer(app).name})" for app in _apps() if not _installer(app).is_file()]
    assert not missing, f"no installer at the app root: {', '.join(missing)}"


def test_installers_take_the_standard_options_and_refuse_root():
    """--no-desktop-shortcut, --uninstall, --uninstall --purge, --help; run as your own user, not with sudo (on
    Windows: not as administrator)."""
    for installer in _installers():
        text = installer.read_text(encoding="utf-8")
        windows = installer.suffix == ".ps1"
        for option in ("--no-desktop-shortcut", "--uninstall", "--purge", "--help"):
            assert (f"'{option}'" if windows else f"{option})") in text, \
                f"{installer.relative_to(SUITE)} does not handle {option}"
        assert "only goes with --uninstall" in text, f"{installer.relative_to(SUITE)} accepts --purge alone"
        refusal = "not as administrator" if windows else "not with sudo"
        assert refusal in text, \
            f"{installer.relative_to(SUITE)} does not refuse to run as {'administrator' if windows else 'root'}"


def test_installers_read_a_programs_path_once():
    """Which programs run is asked while they start and end. One that ends between two reads of its path has none at the
    second, and the install stopped on it (CI, 26-12-2026)."""
    for path in [*SUITE.glob("apps/*/install.ps1"), *SUITE.glob("portal/install.ps1"), SUITE / "tools" / "new_app.py"]:
        text = path.read_text(encoding="utf-8")
        assert "([string]$_.Path).StartsWith(" in text and "$_.Path -and" not in text, path.relative_to(SUITE)


def test_installers_upgrade_the_python_packages():
    """pip install -r with --upgrade: installing again brings each package to the newest version its requirements
    allow, a security fix within the range included (owner's decision, 13-10-2026)."""
    installers = sorted([*SUITE.glob("*/apps/*/install.sh"), *SUITE.glob("*/apps/*/packaging/*/*.sh"),
                         *SUITE.glob("*/portal/install.sh")])
    calls = [(path, line) for path in installers for line in path.read_text(encoding="utf-8").splitlines()
             if re.search(r"\bpip\"? install\b.* -r ", line) and not line.lstrip().startswith("#")]
    assert calls or not installers                  # every suite with an install.sh has one (Windows: install.ps1)
    assert [(path.relative_to(SUITE), line) for path, line in calls if "--upgrade -r" not in line] == []


def test_every_suite_names_its_system():
    import importlib.util
    spec = importlib.util.spec_from_file_location("nexus_suites", SUITE / "tools" / "suites.py")
    suites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suites)
    for folder in _suites():
        assert suites.system(folder) in suites.SYSTEMS, f"{folder.name}/SYSTEM: one of {', '.join(suites.SYSTEMS)}"


def test_the_suites_tags_never_mix():
    """At most one suite has plain tags; every other has a TAG_PREFIX of its own, and no app of the plain suite starts
    with one, so a tag names one suite."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("nexus_suites", SUITE / "tools" / "suites.py")
    suites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suites)
    prefixes = [suites.tag_prefix(folder) for folder in _suites()]
    assert prefixes.count("") <= 1 and len(set(prefixes)) == len(prefixes), prefixes
    for prefix in filter(None, prefixes):
        assert re.fullmatch(r"[a-z0-9]+-", prefix), f"TAG_PREFIX {prefix!r}: lowercase letters and digits, then -"
    plain = next((folder for folder in _suites() if not suites.tag_prefix(folder)), None)
    for app in (plain / "apps").iterdir() if plain else ():
        assert not any(app.name.startswith(prefix) for prefix in filter(None, prefixes)), app.name


def test_every_app_has_tests_and_ci_runs_them():
    import re
    for app in _apps():
        assert (app / "tests").is_dir(), f"{app.name}: no tests/"
        assert (app / "requirements-dev.txt").is_file(), f"{app.name}: no requirements-dev.txt (CI installs it)"
    # ci-nexus.yml (core, tools, dev/) lists its matrix; a suite's own ci-<suite>.yml reads it from the suite's
    # folders in a plan job (tools/ci_matrix.py, stage 2); a suite in a
    # repository of its own (owner, 13-11-2026), cloned here as its folder, has its ci.yml there
    import importlib.util
    spec = importlib.util.spec_from_file_location("ci_matrix", SUITE / "tools" / "ci_matrix.py")
    ci_matrix = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ci_matrix)
    listed = set()
    own = [suite / ".github" / "workflows" / "ci.yml" for suite in _suites() if (suite / ".git").exists()]
    for workflow in [*sorted((SUITE / ".github" / "workflows").glob("ci*.yml")), *own]:
        text = workflow.read_text(encoding="utf-8")
        for static in re.findall(r"dir: \[([^\]]*)\]", text):
            listed |= {entry.strip() for entry in static.replace("\n", " ").split(",")}
        for name in re.findall(r"tools/ci_matrix\.py (?:--suite (\S+) )?pytest", text):
            assert "dir: ${{ fromJSON(needs.plan.outputs.dirs) }}" in text, workflow.name
            listed |= set(ci_matrix.pytest_dirs(SUITE / name if name else SUITE, SUITE))
    folders = {path.parent.relative_to(SUITE).as_posix() for path in SUITE.glob("**/tests")
               if path.is_dir() and not (set(path.relative_to(SUITE).parts) & {".git", "site", "node_modules"})
               and not any(part.startswith(".venv") for part in path.relative_to(SUITE).parts)}
    assert folders <= listed, f"CI's pytest matrix misses {sorted(folders - listed)}"


def test_each_suite_has_its_own_ci_and_release_workflows():
    """A change to one suite never touches another's checks or releases (owner, 27-10-2026). A suite with a tag
    prefix has its own ci-<suite>.yml and release-<suite>.yml, which name no other suite's folder; a suite in a
    repository of its own has its ci.yml and release.yml there, and Nexus none of its."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("nexus_suites", SUITE / "tools" / "suites.py")
    suites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suites)
    workflows = SUITE / ".github" / "workflows"
    names = [folder.name for folder in _suites()]
    plain = [folder.name for folder in _suites() if not suites.tag_prefix(folder)]
    for folder in _suites():
        prefix = suites.tag_prefix(folder)
        if not prefix:
            continue
        if suites.own_repository(folder):   # a repository of its own (owner, 13-11-2026), cloned here: its workflows
            for name in ("ci.yml", "release.yml"):      # are in it, and none here is the suite's
                assert (folder / ".github" / "workflows" / name).is_file(), f"{folder.name} has no {name}"
            assert f'tags: ["{prefix}*-v' in (folder / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
            assert not list(workflows.glob(f"*{folder.name}*")), f"a workflow of {folder.name} in Nexus"
            continue
        own = [workflows / f"ci-{folder.name}.yml", workflows / f"release-{folder.name}.yml"]
        for workflow in own:
            assert workflow.is_file(), f"{folder.name} has no {workflow.name}"
            text = workflow.read_text(encoding="utf-8")
            assert not [name for name in names if name != folder.name and f"{name}/" in text], workflow.name
        assert f'tags: ["{prefix}*-v' in own[1].read_text(encoding="utf-8")
    assert len(plain) <= 1, plain


def test_nexus_checks_have_a_job_of_their_own():
    """Core, the tools and the Nexus apps in dev/ run in ci.yml's nexus-tools job on Linux, as Nexus's CI ran them,
    or, made for Windows alone, in its nexus-windows job; the suite's pytest matrix (tools/ci_matrix.py) runs core and the tools on Windows too, and never dev/."""
    ci = (SUITE / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    shared = {"core", "tools"} | {f"dev/{p.name}" for p in (SUITE / "dev").iterdir() if (p / "tests").is_dir()}
    listed = [entry.strip() for job in ("nexus-tools", "nexus-windows")
              for entry in re.search(rf"{job}:\n.*?dir: \[([^\]]*)\]", ci, re.S).group(1).split(",")]
    assert sorted(listed) == sorted(shared)
    import importlib.util
    spec = importlib.util.spec_from_file_location("ci_matrix", SUITE / "tools" / "ci_matrix.py")
    ci_matrix = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ci_matrix)
    for folder in _suites():
        entries = set(ci_matrix.pytest_dirs(folder, SUITE))
        assert not entries & (shared - {"core", "tools"}), f"{folder.name} runs dev/'s tests on Windows"
    for workflow in (SUITE / ".github" / "workflows").glob("*.yml"):     # no wait for Nexus's CI
        assert "--workflow ci-nexus.yml" not in workflow.read_text(encoding="utf-8"), workflow.name
    assert "need . ci-nexus.yml" not in (SUITE / "tools" / "tag-release.sh").read_text(encoding="utf-8")
