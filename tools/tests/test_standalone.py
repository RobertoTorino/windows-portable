# SPDX-License-Identifier: GPL-3.0-or-later
"""The repository runs on its own: its scripts look for core and the venv in it, never in a folder around it, and what
it downloads and links to is its own GitHub repository, not Nexus's (which is gone)."""

from __future__ import annotations

import importlib.util
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UP = re.compile(r"Join-Path \$(?:PSScriptRoot|app|portal) '((?:\.\.\\?)+)'", re.I)


def test_the_powershell_scripts_find_the_repository():
    scripts = [*ROOT.glob("apps/*/run.ps1"), ROOT / "portal" / "run.ps1", *ROOT.glob("dev/*/*.ps1"),
               *ROOT.glob("tools/installer-tests/*.ps1")]
    wrong = []
    for script in scripts:
        for up in UP.findall(script.read_text(encoding="utf-8")):
            if (script.parent / up.replace("\\", "/")).resolve() != ROOT:
                wrong.append(f"{script.relative_to(ROOT).as_posix()}: {up}")
    assert len(scripts) > 20 and not wrong, wrong


def test_a_release_is_staged_with_this_repositorys_core(tmp_path):
    spec = importlib.util.spec_from_file_location("standalone_stage_app", ROOT / "tools" / "stage_app.py")
    stage_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stage_app)
    assert stage_app.core_dir() == ROOT / "core" / "bc250_core"
    for name in ("test", "portal"):
        assert (stage_app.stage(name, tmp_path / name) / "bc250_core" / "__init__.py").is_file()


def test_nothing_points_at_nexuss_repository():
    """The repository and its Pages site, in what runs, is released or is read by a user; a CHANGELOG is history, and a test may name any repository."""
    names = subprocess.run(["git", "ls-files", ".github", "core/bc250_core", "portal", "apps", "dev", "docs", "tools",
                            "README.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    found = []
    for name in names:
        path = ROOT / name
        if "/tests/" in name or path.name in ("CHANGELOG", "new_app.py") or not path.is_file():
            continue            # new_app.py: its Bazzite template
        if re.search(rb"RobertoTorino/nexus|robertotorino\.github\.io/nexus", path.read_bytes()):
            found.append(name)
    assert not found, found


def test_the_workflows_run_from_the_root():
    """The checkout is the suite: no step runs in a windows-portable/ folder, which only Nexus's checkout had."""
    for workflow in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "working-directory: windows-portable" not in workflow.read_text(encoding="utf-8"), workflow.name


def test_the_wiki_is_published_where_the_suite_links_to():
    """docs.yml publishes the wiki on this repository's own Pages; mkdocs.yml, core and the READMEs name that address."""
    address = "https://robertotorino.github.io/windows-portable/"
    assert f"site_url: {address}\n" in (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    assert f'SUITE_MANUAL_URL = "{address}"' in (ROOT / "core/bc250_core/appinfo.py").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/docs.yml").read_text(encoding="utf-8")
    assert "mkdocs build --strict" in workflow and "actions/deploy-pages@" in workflow and address in workflow
