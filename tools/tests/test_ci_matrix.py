# SPDX-License-Identifier: GPL-3.0-or-later
"""tools/ci_matrix.py: the CI matrices read from a suite's folders (stage 2 of the release redesign), as the plan
job of each suite's CI and tools/ci_local.py read them."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ci_matrix", ROOT / "tools" / "ci_matrix.py")
cm = importlib.util.module_from_spec(spec)
sys.modules["ci_matrix"] = cm
spec.loader.exec_module(cm)


def suite(root: Path, name: str, system: str, apps: dict[str, bool]) -> Path:
    """A suite with *apps* (name: whether it has tests/), its portal and tools with tests, and some folders that
    never count."""
    folder = root / name
    (folder / "portal" / "tests").mkdir(parents=True)
    (folder / "portal" / "apps.toml").write_text("", encoding="utf-8")
    (folder / "tools" / "tests").mkdir(parents=True)
    (folder / "SYSTEM").write_text(f"{system}\n", encoding="utf-8")
    for app, tested in apps.items():
        (folder / "apps" / app).mkdir(parents=True)
        (folder / "apps" / app / "VERSION").write_text("0.1.0\n", encoding="utf-8")
        if tested:
            (folder / "apps" / app / "tests").mkdir()
    (folder / "apps" / "zed" / "node_modules" / "tests").mkdir(parents=True)        # no VERSION, and never listed
    (folder / "site" / "tests").mkdir(parents=True)
    (folder / ".venv-linux" / "lib" / "tests").mkdir(parents=True)
    return folder


def test_the_pytest_matrix_is_every_folder_with_tests(tmp_path):
    bazzite = suite(tmp_path, "bc", "bazzite", {"gpu": True, "fan": True, "noui": False})
    assert cm.pytest_dirs(bazzite, tmp_path) == ["bc/apps/fan", "bc/apps/gpu", "bc/portal", "bc/tools"]
    windows = suite(tmp_path, "wp", "windows", {"test": True})
    assert cm.pytest_dirs(windows, tmp_path) == ["core", "wp/apps/test", "wp/portal", "wp/tools"]


def test_the_installers_matrix_is_every_app_then_the_portal(tmp_path):
    windows = suite(tmp_path, "wp", "windows", {"test": True, "pcsx2": True, "noui": False})
    assert cm.installer_apps(windows) == ["noui", "pcsx2", "test", "portal"]


def test_the_real_suite_matches_its_workflow_and_the_layout_rule():
    """The suite's CI reads its matrices from this tool, and the list is what tools/tests/test_layout.py wants: every
    folder with tests/, core first, once. The Nexus apps in dev/ are left out: the nexus-tools job tests them."""
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "tools/ci_matrix.py pytest" in text and "tools/ci_matrix.py installers" in text
    assert "dir: ${{ fromJSON(needs.plan.outputs.dirs) }}" in text
    assert "app: ${{ fromJSON(needs.plan.outputs.apps) }}" in text
    dirs = cm.pytest_dirs(ROOT)
    assert dirs[0] == "core" and dirs.count("core") == 1 and all((ROOT / d / "tests").is_dir() for d in dirs)
    assert not [d for d in dirs if d.startswith("dev/")] and {"portal", "tools"} <= set(dirs)
    apps = cm.installer_apps(ROOT)
    assert apps[-1] == "portal" and all((ROOT / "apps" / a / "VERSION").is_file() for a in apps[:-1])


def test_the_command_line(capsys):
    assert cm.main(["pytest"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("dirs=[") and "portal" in json.loads(out.removeprefix("dirs="))
    assert cm.main(["installers"]) == 0
    assert json.loads(capsys.readouterr().out.removeprefix("apps="))[-1] == "portal"
    assert cm.main(["--suite", "nowhere", "pytest"]) == 2 and "no suite" in capsys.readouterr().err
