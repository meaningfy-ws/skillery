"""`check-handover.py --pr <n> --repo <r>`: the pull-request mode of the one hand-over check (D-1, D-12).

A recording fake `gh` (`tests/gh_fake.py`) alone on PATH serves canned GitHub answers. The scenario
names are those of `tests/features/stage-automation.feature`: "Only a stage pull request is checked",
"The hand-over check reads a pull request" (last commit, plan PR, two changes). INV-2: the rule code is
the folder mode's; INV-3: the script runs `gh` reads only.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

import gh_fake
import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "skills/epic-delivery/scripts/check-handover.py"

_spec = importlib.util.spec_from_file_location("check_handover_pr_script", SCRIPT)
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

CHANGE = "demo-change"
BASE = f"openspec/changes/{CHANGE}"
SHA = "a1b2c3d4e5f6"
SLUG = "meaningfy-ws/skillery"
TASKS = "# Tasks\n\n- [ ] 1.1 first\n- [x] 1.2 second\n- [ ] 2.1 third\n"
DESIGN = "# Design\n\n- **D-1 one.** a\n- **D-2 two.** b\n"


def note(next_task="1.2", decided="D-1, D-2") -> str:
    return (
        f"# Hand-over: {CHANGE}, after stage 1\n\n"
        "## Done\nStage 1, PR #5.\n\n"
        f"## Decided since the PLAN\n{decided} (design.md).\n\n"
        "## Open\nnone\n\n"
        f"## Next\nStage 2, task {next_task}. Read first: design.md D-1.\n\n"
        f"## Prompt\nStart on sonnet. Deliver stage 2 of {BASE} from handover.md.\n"
    )


def stage(**kw) -> dict:
    return gh_fake.stage_scenario(CHANGE, SHA, kw.pop("note", note()), TASKS, DESIGN, **kw)


def run(tmp_path, scenario, n="540", extra=None):
    fake = gh_fake.install(tmp_path, scenario)
    args = ["--pr", n, "--repo", SLUG] if extra is None else extra
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        env=fake.env(),
        timeout=60,
    )
    return done, fake


def test_valid_stage_pr_is_clean_and_reads_only(tmp_path):
    """Scenario: A merged stage pull request (clean): exit 0, nothing printed, gh reads only (INV-3)."""
    done, fake = run(tmp_path, stage())
    assert (done.returncode, done.stdout) == (0, "")
    calls = fake.calls()
    assert calls
    assert all(c[0] in ("pr", "api") for c in calls)
    forbidden = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"}
    assert not [c for c in calls if forbidden & set(c)]
    assert not [c for c in calls if c[0] == "pr" and c[1] != "view"]


def test_note_not_last_commit(tmp_path):
    """Scenario: A note that is not the last commit: the problem names the file, exit 1."""
    done, _ = run(tmp_path, stage(last_commit_files=["skills/x/SKILL.md"]))
    assert done.returncode == 1
    assert "skills/x/SKILL.md" in done.stdout
    assert f"{BASE}/handover.md" in done.stdout


ROADMAP = "docs/development/roadmap.html"


def test_note_with_the_regenerated_roadmap_page_is_clean(tmp_path):
    """Scenario: held once / last commit is a valid hand-over and the roadmap page (#680): clean."""
    done, _ = run(tmp_path, stage(last_commit_files=[f"{BASE}/handover.md", ROADMAP]))
    assert (done.returncode, done.stdout) == (0, "")


@pytest.mark.parametrize(
    "files",
    [
        [f"{BASE}/handover.md", ROADMAP, "docs/development/roadmap.md"],
        [f"{BASE}/handover.md", ROADMAP, "skills/x/SKILL.md"],
        [ROADMAP],
    ],
    ids=["markdown page", "other file", "page only"],
)
def test_the_roadmap_page_does_not_let_other_commits_through(tmp_path, files):
    done, _ = run(tmp_path, stage(last_commit_files=files))
    assert done.returncode == 1
    assert "last non-merge commit changes" in done.stdout
    assert "and the roadmap page" in done.stdout
    assert "roadmap pages" not in done.stdout


def test_delivery_decision_in_the_log_holds_at_head(tmp_path):
    """#679: PR mode reads the delivery D-n from evidence/decisions-log.md at the head."""
    scenario = stage(note=note(decided="D-1, D-9"))
    scenario["contents"][f"{BASE}/evidence/decisions-log.md"] = (
        "## Delivery decisions\n\n- 2026-12-17 · D-9 · x · Undo: y\n"
    )
    done, _ = run(tmp_path, scenario)
    assert (done.returncode, done.stdout) == (0, "")


def merged(base_note: str | None, **kw) -> dict:
    """A merged stage PR whose note on the base branch is now `base_note`; None: the change is archived."""
    scenario = stage(**kw)
    scenario["pr"]["state"] = "MERGED"
    texts = {**scenario["contents"], f"{BASE}/handover.md": base_note}
    scenario["base_contents"] = {} if base_note is None else texts
    return scenario


@pytest.mark.parametrize(
    ("base_note", "last_commit"),
    [(note(), None), (note(), ["a.py"]), (None, None), (None, ["a.py"])],
    ids=["note fixed", "note fixed, code last", "archived", "archived, code last"],
)
def test_a_merged_pr_is_judged_on_the_base_branch(tmp_path, base_note, last_commit):
    """#1090: the head of a merged pull request is frozen, so the note is read where it can be fixed."""
    done, _ = run(
        tmp_path, merged(base_note, note=note(decided="D-7"), last_commit_files=last_commit)
    )
    assert (done.returncode, done.stdout) == (0, "")


def test_a_merged_pr_with_the_problem_still_on_the_base_branch_fails(tmp_path):
    """#1090: an unfixed note, one broken after the merge and an unchanged one behind code are named."""
    for i, (scenario, fragment) in enumerate(
        [
            (merged(note(decided="D-7"), note=note(decided="D-7")), "D-7 is in neither"),
            (merged(note(decided="D-8")), "D-8 is in neither"),
            (merged(note(), last_commit_files=["a.py"]), "last non-merge commit changes ['a.py']"),
        ]
    ):
        folder = tmp_path / str(i)
        folder.mkdir()
        done, _ = run(folder, scenario)
        assert done.returncode == 1
        assert fragment in done.stdout


@pytest.mark.parametrize("state", ["OPEN", "MERGED"])
@pytest.mark.parametrize(
    ("last_non_merge", "code"),
    [([f"{BASE}/handover.md", ROADMAP], 0), (["skills/x/SKILL.md"], 1)],
    ids=["hand-over", "other files"],
)
def test_a_merge_of_the_base_after_the_hand_over_is_skipped(tmp_path, state, last_non_merge, code):
    """#1090: the head merges the base branch; the last commit that is not a merge is judged."""
    scenario = stage()
    scenario["pr"]["state"] = state
    scenario["commits"] = {"c0de": ["a.py"], "1a57": last_non_merge, SHA: ["from-develop.py"]}
    scenario["merges"] = [SHA]
    done, _ = run(tmp_path, scenario)
    assert done.returncode == code, done.stdout
    assert ("last non-merge commit changes ['skills/x/SKILL.md']" in done.stdout) == bool(code)


def test_note_missing_at_head(tmp_path):
    """A stage PR without a note at its head fails naming the missing note."""
    scenario = stage()
    del scenario["contents"][f"{BASE}/handover.md"]
    done, _ = run(tmp_path, scenario)
    assert done.returncode == 1
    assert "missing hand-over note" in done.stdout


def test_note_rules_are_the_folder_rules(tmp_path):
    """INV-2: PR mode reports the folder mode's problems for the same three texts."""
    bad = note(decided="D-7")
    folder = tmp_path / "folder" / CHANGE
    folder.mkdir(parents=True)
    (folder / "tasks.md").write_text(TASKS)
    (folder / "design.md").write_text(DESIGN)
    (folder / "handover.md").write_text(bad)
    expected = script.check_handover(folder)
    assert expected
    assert "D-7 is in neither design.md nor evidence/decisions-log.md" in expected
    done, _ = run(tmp_path, stage(note=bad))
    assert done.returncode == 1
    assert done.stdout.splitlines() == expected


STAGE_KINDS = [
    # (files of the PR: (name, status) tuples, tasks.md at head, exit, text)
    (
        "ticks the plan's tasks of an open change",
        [("tasks.md", "modified"), ("handover.md", "added")],
        True,
        0,
        "",
    ),
    (
        "adds the plan of a change",
        [("tasks.md", "added"), ("design.md", "added")],
        True,
        0,
        "not a stage PR: #540",
    ),
    ("adds only a proposal", [("proposal.md", "added")], False, 0, "not a stage PR: #540"),
    (
        "moves a change to the archive",
        [("tasks.md", "removed"), ("design.md", "removed")],
        False,
        0,
        "not a stage PR: #540",
    ),
]


@pytest.mark.parametrize(("label", "files", "tasks_at_head", "code", "text"), STAGE_KINDS)
def test_only_a_stage_pr_is_checked(tmp_path, label, files, tasks_at_head, code, text):
    """Scenario Outline: Only a stage pull request is checked."""
    scenario = stage()
    scenario["files"] = [{"filename": f"{BASE}/{n}", "status": s} for n, s in files]
    if not tasks_at_head:
        del scenario["contents"][f"{BASE}/tasks.md"]
    if label.startswith("moves"):
        scenario["files"].append(
            {
                "filename": f"openspec/changes/archive/2026-12-16-{CHANGE}/tasks.md",
                "status": "added",
            }
        )
    done, _ = run(tmp_path, scenario)
    assert (done.returncode, done.stdout.strip()) == (code, text), label


def test_plan_pr_is_not_a_stage_in_the_api(tmp_path, monkeypatch):
    """Scenario: A plan pull request is not a stage: fetch_pr_change says so, with the head."""
    scenario = stage()
    scenario["files"] = [
        {"filename": f"{BASE}/tasks.md", "status": "added"},
        {"filename": f"{BASE}/design.md", "status": "added"},
    ]
    fake = gh_fake.install(tmp_path, scenario)
    for key, value in fake.env().items():
        monkeypatch.setenv(key, value)
    pr = script.fetch_pr_change(540, SLUG)
    assert (pr.change, pr.is_stage, pr.head) == (CHANGE, False, SHA)


def test_each_file_of_a_stage_is_read_once(tmp_path):
    """#599: the view, the file list, four texts and the head commit, one call each."""
    _, fake = run(tmp_path, stage())
    calls = [tuple(c) for c in fake.calls()]
    assert len(calls) == len(set(calls)) == 7


def test_a_file_that_is_not_utf8_cannot_be_read(monkeypatch):
    """A read error, as any other: OSError, so `--pr` ends with exit 2 and not a traceback."""

    def undecodable(*args, **kwargs):
        raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")

    monkeypatch.setattr(script.subprocess, "run", undecodable)
    with pytest.raises(OSError):
        script._raw(SLUG, "tasks.md", SHA)


def test_a_failed_read_whose_address_holds_404_is_not_a_missing_file(tmp_path, monkeypatch):
    """#599: only `HTTP 404` means not found; pull request 404 or a commit id holding 404 does not."""
    fake = gh_fake.install(
        tmp_path,
        {"fail": "gh: Bad gateway (HTTP 502) https://api.github.com/repos/x/pulls/404/files"},
    )
    for key, value in fake.env().items():
        monkeypatch.setenv(key, value)
    with pytest.raises(OSError) as error:
        script._gh("api", "repos/x/pulls/404/files")
    assert not isinstance(error.value, script.NotFound)


def _archive_renames(change: str) -> list[dict]:
    """The files of an archive move as GitHub lists them when git detects every one as a rename."""
    return [
        {
            "filename": f"openspec/changes/archive/2026-12-27-{change}/{name}",
            "previous_filename": f"openspec/changes/{change}/{name}",
            "status": "renamed",
        }
        for name in ("design.md", "handover.md", "tasks.md")
    ]


def test_an_archive_move_of_renames_only_is_not_a_stage(tmp_path):
    """Scenario Outline: Only a stage pull request is checked, "moves a change to the archive" (#1134)."""
    scenario = stage()
    scenario["files"] = _archive_renames(CHANGE)
    scenario["contents"] = {}
    done, _ = run(tmp_path, scenario)
    assert (done.returncode, done.stdout.strip()) == (0, "not a stage PR: #540"), done.stderr


def test_a_stage_that_also_archives_another_change_is_still_checked(tmp_path):
    """#1134: the old names of another change's archive move do not count as a second change folder."""
    scenario = stage(note=note(decided="D-7"))
    scenario["files"] += _archive_renames("other")
    done, _ = run(tmp_path, scenario)
    assert done.returncode == 1
    assert "D-7 is in neither" in done.stdout


@pytest.mark.parametrize(
    "files",
    [
        ["openspec/changes/one/tasks.md", "openspec/changes/two/tasks.md"],
        ["skills/x/SKILL.md"],
        ["openspec/changes/archive/2026-12-16-one/tasks.md"],
    ],
    ids=["two changes", "no change", "archive only"],
)
def test_zero_or_several_changes_cannot_be_read(tmp_path, files):
    """Scenario: Two changes in one pull request: `cannot read PR #<n>`, exit 2 (also zero)."""
    scenario = stage()
    scenario["files"] = [{"filename": f, "status": "modified"} for f in files]
    done, _ = run(tmp_path, scenario)
    assert done.returncode == 2
    assert "cannot read PR #540:" in done.stderr


def test_gh_failure_exits_2(tmp_path):
    """A failing `gh` is a read error: exit 2, `cannot read PR #<n>: ...`."""
    done, _ = run(tmp_path, {"fail": True})
    assert done.returncode == 2
    assert "cannot read PR #540:" in done.stderr


@pytest.mark.parametrize("args", [["--pr", "x1", "--repo", SLUG], ["--pr", "5"], ["--repo", SLUG]])
def test_usage_errors_exit_2(tmp_path, args):
    """A malformed number or a missing option is a usage error: exit 2, no `gh` call."""
    done, fake = run(tmp_path, stage(), extra=args)
    assert done.returncode == 2
    assert fake.calls() == []


def test_folder_mode_unchanged(tmp_path):
    """The `<change-dir>` mode still reports a missing folder with exit 2."""
    done, _ = run(tmp_path, stage(), extra=[str(tmp_path / "nope")])
    assert done.returncode == 2
    assert "not a change folder" in done.stderr


ARCHIVE = f"openspec/changes/archive/2026-12-27-{CHANGE}"
CLOSING = note().split("## Next")[0] + "## Next\nNone: the close-out.\n\n## Prompt\nnone\n"
WRONG = CLOSING.replace("D-1, D-2", "D-7")
D_7 = "D-7 is in neither design.md nor evidence/decisions-log.md"
NOT_A_STAGE = "not a stage PR: #540"
ALL_NEW = [
    {"filename": f"{ARCHIVE}/{name}", "status": "added"}
    for name in ("design.md", "handover.md", "tasks.md")
]
REWRITTEN_NOTE = [
    *[f for f in _archive_renames(CHANGE) if "handover" not in f["filename"]],
    {"filename": f"{BASE}/handover.md", "status": "removed"},
    {"filename": f"{ARCHIVE}/handover.md", "status": "added"},
]


def archive(text: str | None, files: list[dict] | None = None) -> dict:
    """A pull request that archives CHANGE, its build done, in one commit; `text` is the archived note."""
    scenario = stage()
    scenario["files"] = files or _archive_renames(CHANGE)
    scenario["contents"] = {
        f"{ARCHIVE}/tasks.md": "## 1. Build\n\n- [x] 1.1 first\n",
        f"{ARCHIVE}/design.md": DESIGN,
    }
    if text is not None:
        scenario["contents"][f"{ARCHIVE}/handover.md"] = text
    scenario["commits"] = {SHA: [f["filename"] for f in scenario["files"]]}
    return scenario


def merged_archive(at_head: str, on_base: str) -> dict:
    scenario = archive(at_head)
    scenario["pr"]["state"] = "MERGED"
    scenario["base_contents"] = archive(on_base)["contents"]
    return scenario


@pytest.mark.parametrize(
    ("scenario", "code", "text"),
    [
        (archive(note(next_task="1.1")), 0, ""),
        (archive(CLOSING), 0, ""),
        (archive(WRONG), 1, D_7),
        (archive(WRONG, REWRITTEN_NOTE), 1, D_7),
        (archive(None), 0, NOT_A_STAGE),
        (merged_archive(WRONG, CLOSING), 0, ""),
        (merged_archive(CLOSING, WRONG), 1, D_7),
        (archive(CLOSING, ALL_NEW), 0, ""),
        (archive(WRONG, ALL_NEW), 1, D_7),
    ],
    ids=[
        "valid",
        "prompt none",
        "unknown decision",
        "unknown decision, note rewritten",
        "no note",
        "corrected after the merge",
        "broken after the merge",
        "new in the pull request",
        "new and wrong",
    ],
)
def test_the_note_of_an_archived_change_is_checked(tmp_path, scenario, code, text):
    """Scenario Outline: The note of an archived change is checked (#1134)."""
    done, _ = run(tmp_path, scenario)
    assert (done.returncode, done.stdout.strip()) == (code, text), done.stderr


@pytest.mark.parametrize(
    ("name", "status"), [("proposal.md", "added"), ("proposal.md", "modified")]
)
def test_an_archived_note_is_checked_beside_another_open_change(tmp_path, name, status):
    """#1134: a file of another open change does not hide the archived note."""
    other = {"filename": f"openspec/changes/other/{name}", "status": status}
    done, _ = run(tmp_path, archive(WRONG, [*_archive_renames(CHANGE), other]))
    assert (done.returncode, done.stdout.strip()) == (1, D_7), done.stderr


def test_an_archived_folder_the_pull_request_deletes_is_not_read(tmp_path):
    """#1134: a corrected archive date removes the folder of the wrong one."""
    wrong_date = f"openspec/changes/archive/2026-12-28-{CHANGE}/tasks.md"
    files = [*ALL_NEW, {"filename": wrong_date, "status": "removed"}]
    done, _ = run(tmp_path, archive(WRONG, files))
    assert (done.returncode, done.stdout.strip()) == (1, D_7), done.stderr


def test_a_decision_of_the_archived_log_holds(tmp_path):
    """Scenario: A wrong archived note is named: a decision in the archived log is none."""
    scenario = archive(WRONG)
    scenario["contents"][f"{ARCHIVE}/evidence/decisions-log.md"] = "- 2026-12-17 · D-7 · x\n"
    done, _ = run(tmp_path, scenario)
    assert (done.returncode, done.stdout) == (0, ""), done.stderr


def test_an_archived_note_without_a_design_cannot_be_read(tmp_path):
    """#1134: a change without design.md is a read error, as for a stage."""
    scenario = archive(CLOSING)
    del scenario["contents"][f"{ARCHIVE}/design.md"]
    done, _ = run(tmp_path, scenario)
    assert done.returncode == 2
    assert "design.md" in done.stderr


def test_an_archive_pull_request_is_no_stage_for_the_hooks(tmp_path, monkeypatch):
    """Scenario: The hooks see no stage: `check_pr`, which both hooks call, names no problem."""
    fake = gh_fake.install(tmp_path, archive(WRONG))
    for key, value in fake.env().items():
        monkeypatch.setenv(key, value)
    found, problems = script.check_pr(540, SLUG)
    assert (found.is_stage, problems) == (False, [])
