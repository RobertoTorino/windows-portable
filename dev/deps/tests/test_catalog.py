# SPDX-License-Identifier: GPL-3.0-or-later
"""The suite's own catalog: the apps and the versions come from the checkout, and what is written by hand is about
programs and packages the suite really uses."""

from __future__ import annotations

import re
import tomllib

from nexus_deps import CATALOG, CHECKOUT, LOGO_PATH, ROOT
from nexus_deps.dependencies import from_checkout, load_apps, load_catalog, load_tools, tool_need


def test_the_app_lies_as_every_nexus_app():
    assert (ROOT / "nexus_deps" / "__main__.py").is_file() and (ROOT / ".checkout-only").is_file()
    assert LOGO_PATH.name == "nexus-deps.webp" and LOGO_PATH.is_file()
    assert CATALOG.name == "windows-portable.toml" and CATALOG.is_file()


def test_the_apps_are_the_portals():
    manifest = tomllib.loads((CHECKOUT / "portal" / "apps.toml").read_text(encoding="utf-8"))["apps"]
    apps = load_apps(CATALOG)
    assert set(apps) == set(manifest) | {"portal", "core", "dev"}
    assert all((apps[key].name, apps[key].launchers) == (entry["name"], tuple(entry["detect"]))
               for key, entry in manifest.items())
    assert apps["core"].launchers == () and apps["dev"].in_checkout
    exe = re.search(r"^\$Exe = '([^']+)'", (CHECKOUT / "portal" / "install.ps1").read_text(encoding="utf-8"), re.M).group(1)
    assert apps["portal"].launchers == (f"%LOCALAPPDATA%/windows-portable-suite/portal/app/{exe}",)


def test_every_requirement_is_there_and_described():
    packages = {package.name: package for package in load_catalog(CATALOG)}
    assert {"PyQt6", "pygame-ce", "cryptography", "paramiko", "hidapi", "winrt-runtime"} <= set(packages)
    owners = {source.owner for source in packages["PyQt6"].sources}
    assert {"portal", "core"} | {path.parent.name for path in (CHECKOUT / "apps").glob("*/requirements.txt")} == owners
    assert not [name for name, package in packages.items() if package.description == "A Python package."]   # write one


def test_a_new_app_needs_no_entry(tmp_path):
    """An app with a package the catalog does not describe, and one the portal does not list yet."""
    (tmp_path / "portal").mkdir()
    (tmp_path / "portal" / "apps.toml").write_text('[apps.a]\nname = "A"\ndetect = ["C:\\\\a.exe"]\n', encoding="utf-8")
    (tmp_path / "portal" / "requirements.txt").write_text("PyQt6>=6.11,<7\n", encoding="utf-8")
    (tmp_path / "core").mkdir()
    (tmp_path / "core" / "pyproject.toml").write_text('[project]\ndependencies = ["PyQt6>=6.11,<7"]\n', encoding="utf-8")
    for app in ("a", "b"):
        (tmp_path / "apps" / app).mkdir(parents=True)
        (tmp_path / "apps" / app / "requirements.txt").write_text("numpy>=2,<3   # why\n", encoding="utf-8")
    data = from_checkout({"app": {"portal": {"name": "Portal"}, "core": {"name": "Core"}},
                          "dependency": [{"name": "PyQt6", "description": "Qt"}]}, tmp_path)
    assert data["app"]["a"] == {"name": "A", "launchers": ["C:\\a.exe"]} and data["app"]["b"] == {"name": "b"}
    assert data["dependency"][0]["source"] == [{"owner": "portal", "specifier": ">=6.11,<7"},
                                               {"owner": "core", "specifier": ">=6.11,<7"}]
    assert data["dependency"][1]["name"] == "numpy"
    assert [source["owner"] for source in data["dependency"][1]["source"]] == ["a", "b"]


def test_every_program_is_used_by_the_owners_it_names():
    """Named in the owner's own code, by its file, its name or the word the code uses for it."""
    also = {"Visual C++ runtime": "vcruntime140", "Task Scheduler": "schtasks", "Touch keyboard": "TabTip",
            "XBOX app": "xbox", "GitHub CLI": "gh", "MSYS2": "msys64", "Rust": "cargo"}
    where = {"core": ["core"], "portal": ["portal"], "dev": ["tools", "dev/nrt", "dev/dash", "test.sh"]}
    for tool in load_tools(CATALOG):
        words = [word.removesuffix(".exe") for word in tool.executables] + [tool.name, also.get(tool.name, tool.name)]
        named = re.compile("|".join(rf"\b{re.escape(word)}\b" for word in words), re.I)
        for source in tool.sources:
            files = [path for folder in where.get(source.owner, [f"apps/{source.owner}"])
                     for path in ([CHECKOUT / folder] if (CHECKOUT / folder).is_file() else (CHECKOUT / folder).rglob("*"))
                     if path.is_file() and path.suffix in ("", ".py", ".sh", ".ps1") and "tests" not in path.parts]
            assert any(named.search(path.read_text(encoding="utf-8", errors="replace")) for path in files), \
                f"{tool.name} is not used by {source.owner}"


def test_what_each_owner_cannot_do_without():
    tools = load_tools(CATALOG)
    needed = {owner: {tool.name for tool in tools if tool_need(tool, {owner}) == "required"} for owner in load_apps(CATALOG)}
    assert needed["portal"] == {"PowerShell"} and needed["loader"] == {"Visual C++ runtime", "tar"}
    assert needed["dev"] == {"PowerShell", "Git", "GitHub CLI"}
    assert not any(names for owner, names in needed.items() if owner not in ("portal", "loader", "dev"))


def test_the_runtimes_files_are_the_ones_game_loader_looks_for():
    runtime = next(tool for tool in load_tools(CATALOG) if tool.name == "Visual C++ runtime")
    engines = "".join(path.read_text(encoding="utf-8") for path in
                      (CHECKOUT / "apps" / "loader" / "game_loader" / "engines").glob("*_install.py"))
    wanted = {name for found in re.findall(r"RUNTIME_DLLS = \(([^)]*)\)", engines) for name in re.findall(r'"([^"]+)"', found)}
    assert {location.rsplit("/", 1)[1] for location in runtime.locations} == wanted
