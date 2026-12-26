"""The merge commands of stage-loop.md step 6, run against skills/epic-delivery/scripts/merge-ready.sh.

A stub `gh` applies the real jq filters to a state file, so the filters are exercised, not mocked.
The two commands are read from the fenced bash blocks of stage-loop.md, not repeated here. Each case
checks the exit code and whether the stub recorded a merge.
"""

import json
import pathlib
import re
import shutil
import subprocess
import sys

import pytest
import stubs

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "epic-delivery"
STAGE_LOOP = SKILL / "references" / "stage-loop.md"

pytestmark = pytest.mark.skipif(shutil.which("jq") is None, reason="jq is not installed")

# gh applies a filter itself and prints `\n`; jq on Windows prints `\r\n`, so its output is normalised.
STUB = r"""
import json, os, subprocess, sys
a = sys.argv[1:]; S = os.environ["STATE"]; s = json.load(open(S))
def save(): json.dump(s, open(S, "w"))
def out(d):
    q = a[a.index("-q") + 1]
    done = subprocess.run(["jq", "-r", q], input=json.dumps(d), stdout=subprocess.PIPE, text=True)
    sys.stdout.write(done.stdout)
    sys.exit(done.returncode)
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
    blocks = re.findall(r"```bash\n(.*?)```", STAGE_LOOP.read_text(encoding="utf-8"), re.S)
    found = [b.strip() for b in blocks if f"merge-ready.sh {mode} " in b]
    assert len(found) == 1, f"expected one {mode} command in {STAGE_LOOP.name}, found {len(found)}"
    return found[0]


def _expand(command: str, n: str, gate: str, change: str) -> str:
    for key, value in {
        "<scripts>": (SKILL / "scripts").as_posix(),
        "<n>": n,
        "<gate-sha>": gate,
        "<id>": change,
    }.items():
        command = command.replace(key, value)
    return command


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("merge-ready")
    bin_dir = tmp / "bin"
    bin_dir.mkdir()
    stubs.install(bin_dir, "gh", STUB)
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
    note = "# Hand-over\n\n## Done\n- x\n\n## Open\n{}\n\n## Next\ntask 1.1\n"
    open_note = commit("openspec/changes/x/handover.md", note.format("Which option?"))
    closed_note = commit("openspec/changes/x/handover.md", note.format("None"))
    return {
        "tmp": tmp,
        "bin": bin_dir,
        "repo": repo,
        "gate": gate,
        "noted": noted,
        "moved": moved,
        "open_note": open_note,
        "closed_note": closed_note,
    }


def _run(world, mode, options):
    gate = world["gate"] if options.get("gate", "gate") == "gate" else options["gate"]
    command = _expand(_command(mode), "1", gate, options.get("id", "x"))
    if options.get("usage"):
        command = command.replace("merge-ready.sh ci 1", "merge-ready.sh ci", 1)
    head = world[options["head"]] if "head" in options else world["noted"]
    state = {
        "pr": {
            "headRefOid": head,
            "reviewDecision": options.get("review", ""),
            "statusCheckRollup": options.get("roll", []),
        },
        "runs": options.get("runs", []),
        "checks": options.get("checks", [{"bucket": "pass"}]),
        "steps": options.get("steps", 0),
        "gh_fails": options.get("gh_fails"),
    }
    if "now" in options:
        state["now"] = options["now"]
    state_file = world["tmp"] / "state.json"
    state_file.write_text(json.dumps(state))
    env = stubs.env(world["bin"], STATE=str(state_file), RUN_WAIT="0")
    proc = subprocess.run(
        [stubs.BASH, "-c", command],
        cwd=world["repo"] / options.get("cwd", "."),
        capture_output=True,
        text=True,
        env=env,
    )
    return proc.returncode, "merged" in json.loads(state_file.read_text()), proc.stderr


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
    (
        "ci red third-party check",
        "ci",
        dict(runs=[_run_ci("success")], checks=[{"bucket": "fail"}]),
        False,
    ),
    ("ci head moved after the script", "ci", dict(runs=[_run_ci("success")], now="zzz"), False),
    ("ci empty head", "ci", dict(runs=[_run_ci("success")], head="empty"), False),
    ("lg note only changed", "local-gates", {}, True),
    ("lg code moved", "local-gates", dict(head="moved"), False),
    ("lg code moved, from a subfolder", "local-gates", dict(head="moved", cwd="sub"), False),
    ("lg billing failure, job never started", "local-gates", dict(roll=[JOB], steps=0), True),
    ("lg real red job merges", "local-gates", dict(roll=[JOB], steps=9), True),
    (
        "lg cancelled job with steps merges",
        "local-gates",
        dict(roll=[{**JOB, "conclusion": "CANCELLED"}], steps=9),
        True,
    ),
    (
        "lg cancelled job without steps merges",
        "local-gates",
        dict(roll=[{**JOB, "conclusion": "CANCELLED"}], steps=0),
        True,
    ),
    (
        "lg red status without url merges",
        "local-gates",
        dict(roll=[{"state": "FAILURE", "targetUrl": ""}]),
        True,
    ),
    ("lg review required", "local-gates", dict(review="REVIEW_REQUIRED"), False),
    ("lg ci state unreadable merges", "local-gates", dict(gh_fails=True), True),
    ("lg unknown gate sha", "local-gates", dict(gate="dead"), False),
    ("lg gate sha absent from history", "local-gates", dict(gate="deadbeef"), False),
    ("lg gate not hex", "local-gates", dict(gate="zz12345"), False),
    ("lg gate dirty", "local-gates", dict(gate="a1b2c3d+dirty"), False),
    ("lg gate too long", "local-gates", dict(gate="a" * 41), False),
    ("lg gate empty", "local-gates", dict(gate=""), False),
    ("lg id traversal", "local-gates", dict(id="../x"), False),
    ("lg id upper case", "local-gates", dict(id="X"), False),
    ("ci missing argument", "ci", dict(usage=True), False),
]


@pytest.mark.parametrize("name,mode,options,merges", CASES, ids=[c[0] for c in CASES])
def test_merge_command(world, name, mode, options, merges):
    options = dict(options)
    if options.get("head") == "empty":
        options["head"] = "noted"
        world = {**world, "noted": ""}
    code, merged, _ = _run(world, mode, options)
    assert merged is merges
    assert (code == 0) is merges


@pytest.mark.parametrize(
    "roll,expected",
    [
        ([], "none"),
        ([{"conclusion": "SUCCESS", "status": "COMPLETED"}, {"state": "SUCCESS"}], "green"),
        ([{"conclusion": "SUCCESS", "status": "COMPLETED"}, JOB], "red"),
        ([{"conclusion": "", "status": "IN_PROGRESS"}], "pending"),
        ([{"state": "PENDING"}], "pending"),
        ([{"conclusion": "", "status": "QUEUED"}, JOB], "red"),
    ],
    ids=["none", "green", "red", "pending run", "pending status", "red wins over pending"],
)
def test_local_gates_prints_the_ci_line_and_merges(world, roll, expected):
    code, merged, err = _run(world, "local-gates", dict(roll=roll, steps=9))
    assert (code, merged) == (0, True)
    assert f"ci: {expected} (advisory)" in err.splitlines()


def test_a_note_with_an_open_question_is_refused_by_name(world):
    """INV-3: no stage PR merges while its note's `## Open` is not `none`."""
    code, merged, err = _run(world, "local-gates", dict(head="open_note", gate=world["moved"]))
    assert (code, merged) == (1, False)
    assert err.startswith("not ready to merge:")
    assert "## Open" in err
    assert "Which option?" in err


def test_a_trailing_space_or_crlf_on_the_open_heading_does_not_hide_the_question(world):
    repo = world["repo"]
    for suffix in (" ", "\r"):
        (repo / "openspec/changes/x/handover.md").write_text(
            f"## Open{suffix}\nWhich?\n\n## Next\nt\n"
        )
        _git(repo, "add", "-A")
        _git(repo, "commit", "-qm", "n")
        head = _git(repo, "rev-parse", "HEAD")
        code, merged, err = _run(
            {**world, "tail": head}, "local-gates", dict(head="tail", gate=world["moved"])
        )
        assert (code, merged) == (1, False)
        assert "Which?" in err


def test_a_hold_on_the_next_stage_does_not_refuse_the_merge_of_this_one(world):
    """#971: `## Held until` is about the stage after this one; `## Open` still refuses."""
    repo = world["repo"]
    note = "## Open\n{}\n\n## Held until\n- other archived (DEC-4)\n\n## Next\ntask 1.1\n"
    for text, expected in (("none", (0, True)), ("Which?", (1, False))):
        (repo / "openspec/changes/x/handover.md").write_text(note.format(text))
        _git(repo, "add", "-A")
        _git(repo, "commit", "-qm", "n")
        head = _git(repo, "rev-parse", "HEAD")
        code, merged, _ = _run(
            {**world, "held": head}, "local-gates", dict(head="held", gate=world["moved"])
        )
        assert (code, merged) == expected


def test_a_note_whose_open_section_is_none_merges(world):
    code, merged, _ = _run(world, "local-gates", dict(head="closed_note", gate=world["moved"]))
    assert (code, merged) == (0, True)


def test_refusals_are_named_not_usage(world):
    for options in (
        dict(gate=""),
        dict(gate="a1b2c3d+dirty"),
        dict(gate="zz"),
        dict(id="../x"),
        dict(gate="deadbeef"),
    ):
        code, merged, err = _run(world, "local-gates", options)
        assert (code, merged) == (1, False), options
        assert err.startswith("not ready to merge:"), options


def test_local_gates_missing_arguments_refuse_with_exit_1(world):
    env = stubs.env(world["bin"], STATE=str(world["tmp"] / "state.json"))
    script = str(SKILL / "scripts" / "merge-ready.sh")
    for args in (["local-gates", "1"], ["local-gates", "1", world["gate"]]):
        proc = subprocess.run(
            [stubs.BASH, script, *args], cwd=world["repo"], capture_output=True, text=True, env=env
        )
        assert proc.returncode == 1, args
        assert proc.stderr.startswith("not ready to merge:"), args


FILES = ["openspec/changes/x/handover.md", "src.py", "sub/a", "openspec/changes/y/handover.md"]


@pytest.mark.parametrize("mask", range(1, 2 ** len(FILES)), ids=lambda m: f"changed-{m:04b}")
def test_inv1_refuse_iff_a_file_other_than_the_note_differs(world, tmp_path, mask):
    """INV-1 over every non-empty set of changed files: merge only when the set is the note alone."""
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "remote", "add", "origin", str(repo))
    for f in FILES:
        (repo / f).parent.mkdir(parents=True, exist_ok=True)
        (repo / f).write_text("0")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    gate = _git(repo, "rev-parse", "HEAD")
    changed = [f for i, f in enumerate(FILES) if mask >> i & 1]
    for f in changed:
        (repo / f).write_text("1")
    _git(repo, "commit", "-qam", "after")
    head = _git(repo, "rev-parse", "HEAD")
    sandbox = {**world, "repo": repo, "gate": gate, "noted": head}
    code, merged, _ = _run(sandbox, "local-gates", {})
    only_note = changed == [FILES[0]]
    assert merged is only_note
    assert (code == 0) is only_note


def _sandbox(world, tmp_path, files_after):
    """A repo whose gate commit has the note as a file and whose head adds `files_after` (path -> text)."""
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "remote", "add", "origin", str(repo))
    (repo / "src.py").write_text("0")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    gate = _git(repo, "rev-parse", "HEAD")
    for path, text in files_after.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "after")
    head = _git(repo, "rev-parse", "HEAD")
    return {**world, "repo": repo, "gate": gate, "noted": head}


def test_inv1_a_directory_named_like_the_note_is_refused(world, tmp_path):
    sandbox = _sandbox(world, tmp_path, {"openspec/changes/x/handover.md/x.sh": "evil"})
    code, merged, err = _run(sandbox, "local-gates", {})
    assert (code, merged) == (1, False)
    assert "handover.md is not a regular file" in err


def test_inv1_a_plain_note_change_still_merges(world, tmp_path):
    sandbox = _sandbox(world, tmp_path, {"openspec/changes/x/handover.md": "note"})
    assert _run(sandbox, "local-gates", {})[:2] == (0, True)


ARCHIVED = "openspec/changes/archive/2026-12-27-{}/handover.md"


@pytest.mark.parametrize(
    ("files", "refusal"),
    [
        ({ARCHIVED.format("x"): "## Open\nnone\n"}, None),
        ({ARCHIVED.format("x"): "## Open\nWhich option?\n"}, "open question under ## Open: Which"),
        ({ARCHIVED.format("x") + "/x.sh": "evil"}, "handover.md is not a regular file"),
        ({ARCHIVED.format("x"): "## Open\nnone\n", "src.py": "1"}, "files changed since"),
        ({ARCHIVED.format("other-x"): "## Open\nnone\n"}, "files changed since"),
        (
            {ARCHIVED.format("x"): "n", "openspec/changes/x/tasks.md": "t"},
            "files changed since",
        ),
        (
            {
                ARCHIVED.format("x"): "## Open\nnone\n",
                "openspec/changes/x/handover.md": "## Open\nWhich option?\n",
            },
            "open question under ## Open: Which",
        ),
        (
            {
                ARCHIVED.format("x").replace("12-27", "01-02"): "## Open\nnone\n",
                ARCHIVED.format("x"): "## Open\nWhich option?\n",
            },
            "open question under ## Open: Which",
        ),
    ],
    ids=[
        "note only",
        "open question",
        "directory",
        "code too",
        "other change",
        "still open",
        "open folder first",
        "newest archive",
    ],
)
def test_the_note_of_an_archived_change_is_found(world, tmp_path, files, refusal):
    """#1134: the note rules (INV-1, INV-3) follow the note into the archive."""
    code, merged, err = _run(_sandbox(world, tmp_path, files), "local-gates", {})
    assert (code, merged) == ((0, True) if refusal is None else (1, False)), err
    assert refusal is None or refusal in err


def test_local_gates_unfetchable_head_is_a_named_refusal(world):
    sandbox = {**world, "noted": "0" * 40}
    code, merged, err = _run(sandbox, "local-gates", {})
    assert (code, merged) == (1, False)
    assert err.startswith("not ready to merge: cannot fetch ")


class TestInv2WritePaths:
    """INV-2: a merge needs a verdict that names the head, or a commit differing from it only in the note."""

    def test_create_verdict_names_the_head(self, world):
        assert _run(world, "local-gates", dict(gate=world["noted"]))[:2] == (0, True)

    def test_update_verdict_names_the_commit_before_the_note(self, world):
        assert _run(world, "local-gates", dict(gate=world["gate"], head="noted"))[:2] == (0, True)

    def test_replace_force_push_after_the_verdict_refuses(self, world):
        assert _run(world, "local-gates", dict(head="moved"))[:2] == (1, False)

    def test_replace_head_moved_after_the_check_refuses(self, world):
        assert _run(world, "local-gates", dict(now="zzz"))[:2] == (1, False)

    def test_delete_verdict_removed_refuses(self, world):
        assert _run(world, "local-gates", dict(gate=""))[:2] == (1, False)


FAKE_GENERATOR = "import pathlib\npathlib.Path('docs/development/roadmap.html').write_text(pathlib.Path('openspec/changes/x/handover.md').read_text())\n"


def _roadmap_sandbox(world, tmp_path, note, page):
    """A repo with a roadmap generator whose page copies the note; the head commits `note` and `page`."""
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "remote", "add", "origin", str(repo))
    files = {
        "tools/roadmap/__init__.py": "",
        "tools/roadmap/__main__.py": FAKE_GENERATOR,
        "openspec/changes/x/handover.md": "old",
        "docs/development/roadmap.html": "old",
    }
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    gate = _git(repo, "rev-parse", "HEAD")
    (repo / "openspec/changes/x/handover.md").write_text(note)
    (repo / "docs/development/roadmap.html").write_text(page)
    _git(repo, "commit", "-qam", "note")
    return {**world, "repo": repo, "gate": gate, "noted": _git(repo, "rev-parse", "HEAD")}


def test_a_note_with_a_stale_roadmap_page_is_refused(world, tmp_path):
    sandbox = _roadmap_sandbox(world, tmp_path, "new", "old")
    code, merged, err = _run(sandbox, "local-gates", {})
    assert (code, merged) == (1, False)
    assert "roadmap page is stale" in err
    assert "make roadmap" in err


def test_a_markdown_page_changed_after_the_gates_is_refused(world, tmp_path):
    sandbox = _roadmap_sandbox(world, tmp_path, "new", "new")
    repo = sandbox["repo"]
    (repo / "docs/development/roadmap.md").write_text("typed")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "markdown")
    sandbox["noted"] = _git(repo, "rev-parse", "HEAD")
    code, merged, err = _run(sandbox, "local-gates", {})
    assert (code, merged) == (1, False)
    assert "files changed since the gates ran" in err


def test_the_repo_venv_python_is_the_default_interpreter(world, tmp_path):
    sandbox = _roadmap_sandbox(world, tmp_path, "new", "new")
    venv = sandbox["repo"] / ".venv" / "bin"
    venv.mkdir(parents=True)
    (venv / "python").write_text(f'#!/bin/sh\ntouch "{venv}/ran"\nexec "{sys.executable}" "$@"\n')
    (venv / "python").chmod(0o755)
    assert _run(sandbox, "local-gates", {})[:2] == (0, True)
    assert (venv / "ran").exists()


def test_a_windows_venv_python_is_the_default_interpreter(world, tmp_path):
    """A venv made on Windows keeps its interpreter in Scripts/python.exe, not bin/python."""
    sandbox = _roadmap_sandbox(world, tmp_path, "new", "new")
    venv = sandbox["repo"] / ".venv" / "Scripts"
    venv.mkdir(parents=True)
    (venv / "python.exe").write_text(
        f'#!/bin/sh\ntouch "{venv}/ran"\nexec "{sys.executable}" "$@"\n'
    )
    (venv / "python.exe").chmod(0o755)
    assert _run(sandbox, "local-gates", {})[:2] == (0, True)
    assert (venv / "ran").exists()


def test_a_note_with_a_regenerated_roadmap_page_merges(world, tmp_path):
    sandbox = _roadmap_sandbox(world, tmp_path, "new", "new")
    assert _run(sandbox, "local-gates", {})[:2] == (0, True)
