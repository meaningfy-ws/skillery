"""The merge commands of stage-loop.md step 6, run against skills/epic-delivery/scripts/merge-ready.sh.

A stub `gh` applies the real jq filters to a state file, so the filters are exercised, not mocked.
The two commands are read from the fenced bash blocks of stage-loop.md, not repeated here. Each case
checks the exit code and whether the stub recorded a merge.
"""

import json
import os
import pathlib
import re
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "epic-delivery"
STAGE_LOOP = SKILL / "references" / "stage-loop.md"

pytestmark = pytest.mark.skipif(shutil.which("jq") is None, reason="jq is not installed")

STUB = r"""#!/usr/bin/env python3
import json, os, subprocess, sys
a = sys.argv[1:]; S = os.environ["STATE"]; s = json.load(open(S))
def save(): json.dump(s, open(S, "w"))
def out(d):
    q = a[a.index("-q") + 1]
    sys.exit(subprocess.run(["jq", "-r", q], input=json.dumps(d), text=True).returncode)
if a[:2] == ["pr", "view"]:
    if s.get("gh_fails") and "statusCheckRollup" in a: sys.exit(1)
    out(s["pr"])
if a[:2] == ["run", "list"]: out(s["runs"])
if a[:2] == ["run", "watch"]:
    for r in s["runs"]:
        if str(r["databaseId"]) == a[2] and "then" in r: r["status"], r["conclusion"] = "completed", r["then"]
    save(); sys.exit(0)
if a[:2] == ["pr", "checks"]:
    if "--watch" in a: sys.exit(0 if s["checks"] else 1)
    out(s["checks"])
if a[0] == "api": out({"steps": [0] * s["steps"]})
if a[:2] == ["pr", "merge"]:
    if a[a.index("--match-head-commit") + 1] != s.get("now", s["pr"]["headRefOid"]): sys.exit(1)
    s["merged"] = a; save(); sys.exit(0)
sys.exit(9)
"""


def _git(repo, *args):
    cmd = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def _command(mode: str) -> str:
    """The one-line merge command of `mode`, from the fenced bash blocks of stage-loop.md."""
    blocks = re.findall(r"```bash\n(.*?)```", STAGE_LOOP.read_text(), re.S)
    found = [b.strip() for b in blocks if f"merge-ready.sh {mode} " in b]
    assert len(found) == 1, f"expected one {mode} command in {STAGE_LOOP.name}, found {len(found)}"
    return found[0]


def _expand(command: str, n: str, gate: str, change: str) -> str:
    for key, value in {"<scripts>": str(SKILL / "scripts"), "<n>": n, "<gate-sha>": gate, "<id>": change}.items():
        command = command.replace(key, value)
    return command


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("merge-ready")
    bin_dir = tmp / "bin"
    bin_dir.mkdir()
    (bin_dir / "gh").write_text(STUB)
    (bin_dir / "gh").chmod(0o755)
    repo = tmp / "r"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "remote", "add", "origin", str(repo))
    (repo / "openspec/changes/x").mkdir(parents=True)
    (repo / "sub").mkdir()

    def commit(path, text):
        (repo / path).write_text(text)
        _git(repo, "add", "-A")
        _git(repo, "commit", "-qm", text)
        return _git(repo, "rev-parse", "HEAD")

    commit("sub/a", "a")
    gate = commit("src.py", "1")
    noted = commit("openspec/changes/x/handover.md", "n")
    moved = commit("src.py", "2")
    return {"tmp": tmp, "bin": bin_dir, "repo": repo, "gate": gate, "noted": noted, "moved": moved}


def _run(world, mode, options):
    gate = world["gate"] if options.get("gate", "gate") == "gate" else options["gate"]
    command = _expand(_command(mode), "1", gate, "x")
    if options.get("usage"):
        command = command.replace("merge-ready.sh ci 1", "merge-ready.sh ci", 1)
    head = world[options["head"]] if "head" in options else world["noted"]
    state = {
        "pr": {"headRefOid": head, "reviewDecision": options.get("review", ""), "statusCheckRollup": options.get("roll", [])},
        "runs": options.get("runs", []),
        "checks": options.get("checks", [{"bucket": "pass"}]),
        "steps": options.get("steps", 0),
        "gh_fails": options.get("gh_fails"),
    }
    if "now" in options:
        state["now"] = options["now"]
    state_file = world["tmp"] / "state.json"
    state_file.write_text(json.dumps(state))
    env = {**os.environ, "PATH": f"{world['bin']}:{os.environ['PATH']}", "STATE": str(state_file), "RUN_WAIT": "0"}
    proc = subprocess.run(["bash", "-c", command], cwd=world["repo"] / options.get("cwd", "."), capture_output=True, text=True, env=env)
    return proc.returncode, "merged" in json.loads(state_file.read_text())


def _run_ci(r, **kw):
    return {"databaseId": 1, "status": "completed", "conclusion": r, **kw}


def _queued(then):
    return {"databaseId": 2, "status": "queued", "conclusion": "", "then": then}


JOB = {"conclusion": "FAILURE", "detailsUrl": "https://github.com/o/r/actions/runs/1/job/2"}

CASES = [
    ("ci success", "ci", dict(runs=[_run_ci("success")]), True),
    ("ci queued then success", "ci", dict(runs=[_queued("success")]), True),
    ("ci queued then failure", "ci", dict(runs=[_queued("failure")]), False),
    ("ci success and skipped", "ci", dict(runs=[_run_ci("success"), _run_ci("skipped")]), True),
    ("ci cancelled", "ci", dict(runs=[_run_ci("cancelled")]), False),
    ("ci no run", "ci", dict(runs=[]), False),
    ("ci no check", "ci", dict(runs=[_run_ci("success")], checks=[]), False),
    ("ci red third-party check", "ci", dict(runs=[_run_ci("success")], checks=[{"bucket": "fail"}]), False),
    ("ci head moved after the script", "ci", dict(runs=[_run_ci("success")], now="zzz"), False),
    ("ci empty head", "ci", dict(runs=[_run_ci("success")], head="empty"), False),
    ("lg note only changed", "local-gates", {}, True),
    ("lg code moved", "local-gates", dict(head="moved"), False),
    ("lg code moved, from a subfolder", "local-gates", dict(head="moved", cwd="sub"), False),
    ("lg billing failure, job never started", "local-gates", dict(roll=[JOB], steps=0), True),
    ("lg real red job", "local-gates", dict(roll=[JOB], steps=9), False),
    ("lg cancelled job with steps", "local-gates", dict(roll=[{**JOB, "conclusion": "CANCELLED"}], steps=9), False),
    ("lg cancelled job without steps", "local-gates", dict(roll=[{**JOB, "conclusion": "CANCELLED"}], steps=0), False),
    ("lg red status without url", "local-gates", dict(roll=[{"state": "FAILURE", "targetUrl": ""}]), False),
    ("lg review required", "local-gates", dict(review="REVIEW_REQUIRED"), False),
    ("lg gh fails", "local-gates", dict(gh_fails=True), False),
    ("lg unknown gate sha", "local-gates", dict(gate="dead"), False),
    ("ci missing argument", "ci", dict(usage=True), False),
]


@pytest.mark.parametrize("name,mode,options,merges", CASES, ids=[c[0] for c in CASES])
def test_merge_command(world, name, mode, options, merges):
    options = dict(options)
    if options.get("head") == "empty":
        options["head"] = "noted"
        world = {**world, "noted": ""}
    code, merged = _run(world, mode, options)
    assert merged is merges
    assert (code == 0) is merges
