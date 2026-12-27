"""The present behaviour of `lead-precheck.py` in the lines its cleaning changes (D-3).

Written on the unedited script, for the mutants of those lines that the two existing test files leave
alive, and by reading for the compared values that get a name and for the body of `choose`. Each test
states what the script does today: the exit code, the printed line and the lines on stderr. The world
is the one of `test_lead_precheck.py`: a bare remote, a clone and a stub `gh`. Where the roadmap's own
`next` cannot give an answer, `--roadmap-cmd` names a command that prints the answer a test sets.
"""

import json
import os
import shlex
import subprocess
import sys
import types

import pytest
import stubs
from test_lead_precheck import (
    CLAIM,
    NOTE,
    STARTED,
    TASKS,
    World,
    epic_files,
    held_note,
    load_precheck,
    note,
    plan_files,
    pr,
    push,
    tasks_at,
)

# As the stub of `test_lead_precheck.py`, and each call leaves its arguments and its folder.
RECORDING_GH = r"""
import json, os, sys
a = sys.argv[1:]; s = json.load(open(os.environ["GH_STATE"]))
with open(os.environ["GH_CALLS"], "a") as fh: fh.write(json.dumps([a, os.getcwd()]) + "\n")
if a[:2] == ["run", "list"]: print(json.dumps(s["runs"])); sys.exit(0)
if a[:2] == ["pr", "list"]: print(json.dumps(s["prs"])); sys.exit(0)
sys.exit(9)
"""
PRINTS_THE_ANSWER = (
    "import pathlib, sys\n"
    "sys.stdout.write(pathlib.Path(__file__).with_name('next.json').read_text())\n"
)
NO_OPEN_HEADING = "# Hand-over\n\n## Done\nx\n\n## Next\ntask 2.1\n\n## Prompt\np\n"


@pytest.fixture(name="world")
def a_world(tmp_path):
    return World(tmp_path)


def item(id_: str, kind: str = "ready", stage=1, task: str = "1.1") -> dict:
    return {"id": id_, "stage": stage, "task": task, "kind": kind}


def close(id_: str) -> dict:
    return item(id_, "close", "close", "-")


def answer(world, startable: list[dict], delivering: tuple[str, ...] = ()) -> tuple[str, str]:
    """The `--roadmap-cmd` whose `next --json` prints these items and these delivering EPICs."""
    command = world.tmp / "next.py"
    command.write_text(PRINTS_THE_ANSWER, encoding="utf-8")
    result = {"startable": startable, "delivering": list(delivering)}
    command.with_name("next.json").write_text(json.dumps(result), encoding="utf-8")
    return "--roadmap-cmd", f"{shlex.quote(sys.executable)} {shlex.quote(str(command))}"


def loaded_where(monkeypatch, os_name: str):
    """The script as it loads where `os.name` is `os_name`; `msvcrt` is an empty module here."""
    with monkeypatch.context() as patch:
        patch.setattr(os, "name", os_name)
        patch.setitem(sys.modules, "msvcrt", types.ModuleType("msvcrt"))
        return load_precheck()


# --- line 31: Windows is the name `nt`, exactly ---------------------------------------------------


def test_where_the_name_is_nt_the_roadmap_runs_on_this_interpreter_or_the_scripts_venv(
    monkeypatch, tmp_path
):
    script = loaded_where(monkeypatch, "nt")
    assert script.roadmap_python(tmp_path) == sys.executable
    for folder, name in (("bin", "python"), ("Scripts", "python.exe")):
        (tmp_path / ".venv" / folder).mkdir(parents=True)
        (tmp_path / ".venv" / folder / name).write_bytes(b"")
    assert script.roadmap_python(tmp_path) == str(tmp_path / ".venv" / "Scripts" / "python.exe")


@pytest.mark.skipif(stubs.WINDOWS, reason="the other branch needs fcntl")
@pytest.mark.parametrize("os_name", ["posix", "NT", "nt ", "java", ""])
def test_under_any_other_name_the_roadmap_runs_on_python3_or_the_bin_venv(
    monkeypatch, tmp_path, os_name
):
    script = loaded_where(monkeypatch, os_name)
    assert script.roadmap_python(tmp_path) == "python3"
    for folder, name in (("bin", "python"), ("Scripts", "python.exe")):
        (tmp_path / ".venv" / folder).mkdir(parents=True)
        (tmp_path / ".venv" / folder / name).write_bytes(b"")
    assert script.roadmap_python(tmp_path) == str(tmp_path / ".venv" / "bin" / "python")


# --- line 55: a failed tool is `Failure`, one line and exit 2 -------------------------------------


def test_a_tool_that_cannot_start_raises_failure_with_its_name_first():
    script = load_precheck()
    assert issubclass(script.Failure, Exception)
    with pytest.raises(script.Failure, match=r"^/nonexistent-tool cannot run: "):
        script.run(["/nonexistent-tool", "x"])


def test_a_failed_gh_is_one_line_that_does_not_name_the_exception(world):
    world.base(["a"], epic_files("a"))
    world.set_gh(gh_fails=True)
    assert world.run() == (2, "", "lead-precheck: gh run list failed (1): failed")
    assert not world.log.exists()


# --- line 172: an `## Open` that is empty, absent or `none` in any case asks nothing --------------


@pytest.mark.parametrize("text", [note(""), note("None"), note("NONE."), NO_OPEN_HEADING])
def test_an_open_section_that_is_empty_absent_or_none_in_any_case_asks_nothing(world, text):
    world.base(["a"], epic_files("a", STARTED, note_text=text))
    assert world.run("--peek") == (0, "a 2 2.1 next", "")


@pytest.mark.parametrize("asked", ["none yet", "no", "none?"])
def test_any_other_open_text_is_a_question(world, asked):
    world.base(["a"], epic_files("a", STARTED, note_text=note(asked)))
    assert world.run("--peek") == (1, "", "a live: delivering, open")


# --- lines 543 to 556: the one `gh pr list` call ---------------------------------------------------


def test_the_open_pull_requests_are_asked_for_once_in_the_repository(world):
    stubs.install(world.tmp / "bin", "gh", RECORDING_GH)
    calls = world.tmp / "gh-calls"
    world.env["GH_CALLS"] = str(calls)
    world.base(["a"], epic_files("a"))
    assert world.run("--peek") == (0, "a 1 1.1 ready", "")
    asked = [json.loads(line) for line in calls.read_text(encoding="utf-8").splitlines()]
    fields = "number,body,headRefName,isDraft,isCrossRepository"
    assert [call for call in asked if call[0][:1] == ["pr"]] == [
        [["pr", "list", "--state", "open", "--limit", "200", "--json", fields], str(world.repo)]
    ]
    assert [call[0][:2] for call in asked] == [["run", "list"], ["pr", "list"]]


# --- line 565: a hold waits for a change the roadmap lists or an open folder names -----------------


def test_a_hold_on_a_listed_change_without_a_folder_lifts_by_itself(world):
    world.base(["a", "other"], epic_files("a", STARTED, note_text=held_note()))
    assert world.run() == (1, "", "a live: delivering, held")


def test_a_hold_on_an_open_change_the_roadmap_does_not_list_lifts_by_itself(world):
    files = {**epic_files("a", STARTED, note_text=held_note()), **epic_files("other")}
    world.base(["a"], files)
    told = answer(world, [item("a", "next", 2, "2.1")], ("a",))
    assert world.run(*told) == (1, "", "a live: delivering, held")


# --- lines 573 to 583: the plan pull requests -------------------------------------------------------


def test_a_plan_held_by_a_second_pull_request_does_not_stop_the_next_plan(world):
    world.base(["a"], epic_files("a"))
    for number, id_ in ((5, "p"), (6, "q")):
        world.pull(number, id_, plan_files(id_), ids=["a", "p", "q"])
    draft, second = pr(4, "z", draft=True), pr(7, "p", head="feature/p-stage-1")
    world.set_gh(prs=[draft, pr(5, "p"), pr(6, "q"), second])
    assert world.run("--peek") == (0, "q plan 6 plan", "")
    world.set_gh(prs=[draft, pr(5, "p"), second])
    assert world.run("--peek") == (0, "a 1 1.1 ready", "")


def test_a_plan_whose_worktree_is_dirty_is_passed_over(world):
    world.base(["a"], epic_files("a"))
    world.pull(5, "p", plan_files("p"), ids=["a", "p"])
    world.set_gh(prs=[pr(5, "p")])
    assert world.run("--peek") == (0, "p plan 5 plan", "")
    (world.worktree("p") / "scratch.txt").write_text("x", encoding="utf-8")
    assert world.run("--peek") == (0, "a 1 1.1 ready", "")


def test_a_pull_request_without_a_body_holds_no_plan_back(world):
    world.base(["a"], epic_files("a"))
    world.pull(5, "p", plan_files("p"), ids=["a", "p"])
    world.set_gh(prs=[pr(5, "p"), {**pr(7, "x", head="fix/x"), "body": None}])
    assert world.run("--peek") == (0, "p plan 5 plan", "")


# --- lines 534 and 584: started EPICs first, the one whose note merged last before the others ------


def test_a_started_item_goes_before_a_ready_one_and_a_merged_note_before_none(world):
    files = {**epic_files("a"), **epic_files("b", note_text=note()), **epic_files("c")}
    world.base(["a", "b", "c"], files)
    items = [item("c"), item("a", "next", 2, "2.1"), item("b", "next", 3, "3.1")]
    told = answer(world, items, ("a", "b"))
    assert world.run("--peek", *told) == (0, "b 3 3.1 next", "")
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-3")])
    assert world.run("--peek", *told) == (0, "a 2 2.1 next", "")  # an item printed: no stderr
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-3"), pr(8, "a", head="feature/a-stage-2")])
    assert world.run("--peek", "--max-live", "3", *told) == (0, "c 1 1.1 ready", "")
    assert world.run("--peek", *told) == (
        1,
        "",
        "b live: delivering, pr\na live: delivering, pr\n"
        "c held: live cap 2 full: a (delivering, pr), b (delivering, pr)",
    )


# --- lines 585 to 589: what holds an item back ------------------------------------------------------


@pytest.mark.parametrize(
    "startable,printed",
    [
        (item("a", "next"), (0, "a 1 1.1 next", "")),
        (close("a"), (0, "a close - close", "")),
        (item("a", "ready"), (1, "", "a live: delivering")),
        (item("a", "Next"), (1, "", "a live: delivering")),
        (item("a", "odd"), (1, "", "a live: delivering")),
    ],
)
def test_only_a_next_or_a_close_item_starts_while_its_epic_is_delivering(world, startable, printed):
    world.base(["a"], epic_files("a"))
    assert world.run("--peek", *answer(world, [startable], ("a",))) == printed


@pytest.mark.parametrize("kind", ["next", "close", "ready", "odd"])
def test_an_item_of_any_kind_starts_when_nothing_is_live(world, kind):
    world.base(["a"], epic_files("a"))
    told = answer(world, [item("a", kind, 4, "4.2")])
    assert world.run("--peek", *told) == (0, f"a 4 4.2 {kind}", "")


def test_an_item_the_roadmap_does_not_list_is_printed_as_given(world):
    world.base(["a"], epic_files("a"))
    assert world.run("--peek", *answer(world, [item("zz")])) == (0, "zz 1 1.1 ready", "")
    assert world.run("--peek", *answer(world, [])) == (1, "", "")


# --- lines 590 to 597: the live cap holds `ready` items only ----------------------------------------


def test_a_cap_that_is_full_or_more_than_full_holds_each_ready_item_and_names_every_holder(world):
    ids = ["a", "b", "c", "d"]
    world.base(ids, {path: text for id_ in ids for path, text in epic_files(id_).items()})
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-1"), pr(8, "a", head="feature/a-stage-1")])
    told = answer(world, [item(id_) for id_ in ids])
    for cap in ("0", "1", "2"):
        assert world.run("--peek", "--max-live", cap, *told) == (
            1,
            "",
            "a live: pr\nb live: pr\n"
            f"c held: live cap {cap} full: a (pr), b (pr)\n"
            f"d held: live cap {cap} full: a (pr), b (pr)",
        )
    assert world.run("--peek", "--max-live", "3", *told) == (0, "c 1 1.1 ready", "")


@pytest.mark.parametrize(
    "started,printed",
    [(item("d", "next", 2, "2.1"), "d 2 2.1 next"), (close("d"), "d close - close")],
)
def test_a_full_cap_holds_no_next_and_no_close_item(world, started, printed):
    ids = ["a", "c", "d"]
    world.base(ids, {path: text for id_ in ids for path, text in epic_files(id_).items()})
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1")])
    told = answer(world, [item("c"), started], ("d",))
    assert world.run("--peek", "--max-live", "1", *told) == (0, printed, "")
    assert world.run("--peek", "--max-live", "1", *answer(world, [item("c", "odd")])) == (
        0,
        "c 1 1.1 odd",
        "",
    )


# --- lines 411 and 401: an EPIC started on its branch -----------------------------------------------


def test_a_ready_item_of_an_epic_started_on_its_branch_is_next_and_delivering(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1)}, 1)
    told = answer(world, [item("a", "ready", 1, "1.2")])
    assert world.run("--peek", *told) == (0, "a 1 1.2 next", "")
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1")])
    assert world.run("--peek", *told) == (1, "", "a live: delivering, pr")


def test_a_ready_item_of_an_epic_with_no_tick_of_its_own_branch_stays_ready(world):
    world.base(["a", "b"], {**epic_files("a", tasks_at(0)), **epic_files("b", tasks_at(0))})
    push(world, "feature/a", {TASKS: tasks_at(1)}, 1)
    told = answer(world, [item("b", "ready", 1, "1.1")])
    assert world.run("--peek", *told) == (0, "b 1 1.1 ready", "")
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-1")])
    assert world.run("--peek", *told) == (1, "", "b live: pr")


@pytest.mark.parametrize("kind", ["close", "odd"])
def test_an_item_that_is_not_ready_keeps_its_kind_on_a_started_branch(world, kind):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1)}, 1)
    told = answer(world, [item("a", kind, 1, "1.2")])
    assert world.run("--peek", *told) == (0, f"a 1 1.2 {kind}", "")
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1")])
    assert world.run("--peek", *told) == (1, "", "a live: pr")


# --- lines 502 and 601: who needs a person ----------------------------------------------------------


def test_a_ready_epic_with_an_unclaimed_dirty_worktree_is_blocked_once(world):
    world.base(["a"], epic_files("a"))
    (world.worktree("a") / "scratch.txt").write_text("x", encoding="utf-8")
    assert world.run() == (0, "a blocked dirty blocked", "a live: dirty")
    assert world.log.read_text(encoding="utf-8").split(" ", 2)[2] == "a blocked dirty blocked\n"
    assert world.run() == (1, "", "a live: dirty")
    assert world.run("--peek") == (0, "a blocked dirty blocked", "a live: dirty")


def test_a_claimed_dirty_worktree_of_a_ready_epic_needs_nobody(world):
    world.base(["a"], epic_files("a"))
    worktree = world.worktree("a")
    (worktree / "scratch.txt").write_text("x", encoding="utf-8")
    take = [sys.executable, str(CLAIM), "--worktree", str(worktree), "take", "stage"]
    subprocess.run(take, check=True, capture_output=True)
    assert world.run() == (1, "", "a live: claim, dirty")


def test_an_epic_held_only_by_a_pull_request_needs_nobody(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note()))
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-2")])
    assert world.run() == (1, "", "a live: delivering, pr")
    assert not world.log.exists()


def test_a_delivering_epic_with_a_question_and_no_item_is_blocked(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note("Which?")))
    told = answer(world, [], ("a",))
    assert world.run("--peek", *told) == (1, "", "")  # nothing told today: a peek repeats nothing
    assert world.run(*told) == (0, "a blocked delivering,open blocked", "")
    assert world.run(*answer(world, [])) == (1, "", "")


# --- line 571: who fills the live cap --------------------------------------------------------------


def test_an_epic_that_waits_for_an_answer_and_an_unlisted_change_fill_no_cap(world):
    files = {**epic_files("a", STARTED, note_text=note("Which option?")), **epic_files("b")}
    world.base(["a", "b"], files)
    world.set_gh(prs=[pr(9, "x", draft=True, body="Shaping. openspec/changes/x")])
    assert world.run("--peek", "--max-live", "1") == (0, "b 1 1.1 ready", "")


# --- line 401: a build that is finished only on its branch has a stage to merge --------------------


def test_the_note_of_a_started_branch_names_the_next_task(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1), NOTE: note(next_text="task 1.2")}, 1)
    assert world.run("--peek") == (0, "a 1 1.2 next", "")


def test_a_build_finished_only_on_its_branch_gives_the_open_task_of_the_base(world):
    world.base(["a"], epic_files("a", tasks_at(1), note_text=note(next_text="task 1.2")))
    push(world, "feature/a", {TASKS: tasks_at(3), NOTE: note(next_text="The archive follows.")}, 1)
    assert world.run("--peek") == (0, "a 1 1.2 next", "")
