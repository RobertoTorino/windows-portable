# SPDX-License-Identifier: GPL-3.0-or-later
"""tools/ci_local.py: the jobs it reads from the suite's workflow (a matrix job once per entry), the ${{ }}
expressions it fills in, which jobs a name selects, and the requirement files that key a job's
venv."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

pytest.importorskip("yaml")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ci_local  # noqa: E402

SUITE = Path(__file__).resolve().parents[2]
CI = SUITE / ".github" / "workflows" / "ci.yml"


@pytest.mark.skipif(sys.platform == "win32", reason="ci_local.py runs the jobs' steps in its Linux container")
def test_a_matrix_from_a_plan_job_is_read_by_running_it(tmp_path):
    """ci.yml's pytest matrix is the plan job's output (tools/ci_matrix.py, fromJSON): the plan job's steps run
    here and their $GITHUB_OUTPUT lines give the entries; the plan job itself is a job too."""
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text('''jobs:
  plan:
    runs-on: ubuntu-latest
    outputs:
      dirs: ${{ steps.plan.outputs.dirs }}
    steps:
      - uses: actions/checkout@v7
      - id: plan
        run: echo 'dirs=["a/one", "a/two"]' | tee -a "$GITHUB_OUTPUT"
      - run: echo 'word=plain' >> "$GITHUB_OUTPUT"
  pytest:
    needs: plan
    runs-on: ubuntu-latest
    strategy:
      matrix:
        dir: ${{ fromJSON(needs.plan.outputs.dirs) }}
    steps:
      - run: echo ${{ matrix.dir }}
''', encoding="utf-8")
    jobs = {j.name: j for j in ci_local.load_jobs(workflows / "ci.yml")}
    assert set(jobs) == {"plan", "pytest/a/one", "pytest/a/two"}
    assert jobs["pytest/a/two"].matrix == {"dir": "a/two"}
    assert ci_local.job_outputs(yaml.safe_load((workflows / "ci.yml").read_text())["jobs"], "plan", tmp_path) == {
        "dirs": ["a/one", "a/two"], "word": "plain"}
    assert not list(tmp_path.glob(".ci-local*"))                   # nothing written into the checkout


@pytest.mark.skipif(sys.platform == "win32", reason="ci_local.py runs the jobs' steps in its Linux container")
def test_the_jobs_of_ci_yml():
    """ci.yml's jobs: the Linux ones (core, the tools, dev/, the repository's rules) run here, the Windows ones not."""
    jobs = {j.name: j for j in ci_local.load_jobs(CI)}
    assert {"versions", "shell", "docs", "nexus-tools/core", "nexus-tools/tools", "nexus-tools/dev/nrt"} <= set(jobs)
    assert jobs["nexus-tools/core"].matrix == {"dir": "core"} and jobs["nexus-tools/core"].runs_here
    assert not jobs["nexus-release-tool-installer"].runs_here
    names = [j.name for j in ci_local.all_jobs(SUITE)]
    assert names == list(jobs) and len(set(names)) == len(names)


@pytest.mark.skipif(sys.platform == "win32", reason="ci_local.py runs the jobs' steps in its Linux container")
def test_expressions_and_selection():
    jobs = ci_local.all_jobs(SUITE)
    tools = next(j for j in jobs if j.name == "nexus-tools/tools")
    assert ci_local.expand("cd ${{ matrix.dir }}", tools, "abc") == "cd tools"
    assert ci_local.expand("${{ github.event.pull_request.base.sha || github.event.before }}", tools, "abc") == "abc"
    assert [j.name for j in ci_local.selected(jobs, ["nexus-tools/tools"])] == ["nexus-tools/tools"]
    assert [j.name for j in ci_local.selected(jobs, ["shell"])] == ["shell"]
    assert [j.name for j in ci_local.selected(jobs, ["nexus-tools"])] == [
        "nexus-tools/core", "nexus-tools/tools", "nexus-tools/dev/dash", "nexus-tools/dev/itests",
        "nexus-tools/dev/nrt", "nexus-tools/dev/sounds"]
    assert ci_local.selected(jobs, []) == jobs


def test_requirement_files_follow_includes(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "requirements.txt").write_text("PyQt6\n")
    (tmp_path / "app" / "requirements-dev.txt").write_text("-r ../requirements.txt\npytest\n")
    found = ci_local.requirement_files("python -m pip install -q -r requirements-dev.txt", tmp_path / "app")
    assert [p.resolve() for p in found] == [(tmp_path / "app" / "requirements-dev.txt").resolve(),
                                            (tmp_path / "requirements.txt").resolve()]


def test_ci_runs_for_every_branch_push_and_no_tag():
    """A push to a branch runs CI, a tag does not (tag-release.sh tags only a commit CI passed). GitHub reads a push
    filter with only tags or tags-ignore as "no branch at all", which ran CI for no push."""
    import yaml
    for workflow in (CI,):
        spec = yaml.safe_load(workflow.read_text(encoding="utf-8"))
        push = spec.get("on", spec.get(True))["push"]                     # PyYAML reads the key on as True
        assert push.get("branches") == ["**"] and not {"branches-ignore", "tags", "tags-ignore"} & set(push)
        assert all("timeout-minutes" in job for job in spec["jobs"].values()), workflow.name


def test_only_the_workflows_a_push_starts():
    """Without job names, the workflows GitHub starts for the push: ci.yml has no paths filter, so every push starts
    it."""
    names = lambda changed: [name for name, _ in ci_local.workflows(SUITE, changed)]   # noqa: E731
    assert names(None) == [name for name, _ in ci_local.WORKFLOWS] == ["ci.yml"]
    assert names(["core/bc250_core/app.py"]) == names([]) == ["ci.yml"]
    workflow = CI
    assert ci_local.runs_for(workflow, [])
    assert ci_local.glob_match("suite/**", "suite/a/b.py")
    assert not ci_local.glob_match("suite/**", "suite-x/a.py")
    assert ci_local.glob_match("test.sh", "test.sh") and not ci_local.glob_match("test.sh", "tools/test.sh")


def test_each_job_is_named_as_it_ends(monkeypatch, capsys):
    """A job's line comes when the job ends, not after the jobs before it in the list (owner, 28-11-2026: a long
    job held back the lines of the jobs after it, and they came at once)."""
    import time

    lasts = {"slow": 0.6, "quick": 0.0, "middle": 0.3}
    jobs = [ci_local.Job(name, {"runs-on": "ubuntu-latest", "steps": []}) for name in lasts]
    monkeypatch.setattr(ci_local, "prepare_copy", lambda: "")
    monkeypatch.setattr(ci_local, "all_jobs", lambda *args, **kwargs: jobs)

    def run_job(job, base, root=None):
        time.sleep(lasts[job.name])
        return ci_local.Result(job.name, True, lasts[job.name])

    monkeypatch.setattr(ci_local, "run_job", run_job)
    assert ci_local.main(["--workers", "3", *lasts]) == 0
    named = [line.split()[1] for line in capsys.readouterr().out.splitlines() if line.startswith("  ok")]
    assert named == ["quick", "middle", "slow"]
