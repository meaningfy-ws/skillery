"""`lead-precheck.py` under attack, after `own-code-shipped-scripts` stage 13 cleaned it (the tester).

The stage named five compared strings, renamed `Failure` to `FailureError` with the old name kept,
moved the loop over the plan pull requests into `_plan_line` and gave `choose` one `_Ask` in place
of five arguments. It claims that no call of the script gives another result (INV-1 to INV-3). The
tester ran the base's script (e56696e9) and the head's side by side, in process and as child
processes; the base is not in the tree, so these tests assert the head alone:

- INV-1: what `main` and `choose` give is what a model written here gives, on generated worlds whose
  tools are stand-ins put on the loaded script; each stand-in records what it was called with.
- INV-2: the imports are the base's and `dataclasses`. INV-3: the path and every flag.
- The security surface (D-55): values that look like options, line breaks and escape sequences, a
  claim that cannot be read, a hostile claim script or roadmap module, the environment.

A test named `..._present_behaviour` pins a weakness the base has too (findings T-1 to T-5): it is
no approval, it shows that the stage did not change it. The repository registers no Hypothesis
profile, so each property bounds its own examples and is derandomised.

Every world is under `tmp_path`: a bare remote, a clone, a stub `gh`; nothing of this machine's
worktrees, claims or `gh` is read and no network call starts.
"""

import argparse
import ast
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import types
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from unittest import mock

import pytest
import stubs
from hypothesis import given, settings
from hypothesis import strategies as st
from test_lead_precheck import (
    CLAIM,
    SCRIPT,
    World,
    epic_files,
    git,
    load_precheck,
    plan_files,
    pr,
)
from test_lead_precheck_present import answer, item

script = load_precheck()

posix_only = pytest.mark.skipif(stubs.WINDOWS, reason="POSIX paths, modes and `os.kill`")

IDS = ["a", "b", "c", "d"]
KINDS = ["ready", "next", "close", "odd"]
STAMP = "2030-01-02T03:04:05Z"
TODAY = STAMP[:10]
SPOTS = [
    "base_is_red",
    "run_json",
    "archive_tree",
    "load_derive",
    "roadmap_ids",
    "overlay_branches",
    "open_questions",
    "held_stages",
    "run_next",
    "worktree_reasons",
    "eligible_plan",
    "run",
]


class FixedClock:
    """`datetime` as the script uses it, at one moment."""

    @staticmethod
    def now(tz):
        return datetime(2030, 1, 2, 3, 4, 5, tzinfo=tz)


@dataclass(frozen=True)
class Case:
    """One world: what each tool answers, and the command line."""

    listed: frozenset
    startable: list
    delivering: list
    prs: list  # (number, the ids its body names, or None for no body)
    eligible: dict  # the pull request's number -> the plan's id, or None
    asked: frozenset
    held: frozenset
    endless: frozenset
    reasons: dict
    names: list
    printed: list
    limits: tuple  # --max-live, --max-per-day
    peek: bool = False
    red: bool = False
    words: tuple = ("develop", None, "/claims/claim.py")  # --base, --roadmap-cmd, --claim-script
    fails: tuple | None = None  # (the stand-in that fails, the exception)


@dataclass
class Staged:
    """The stand-ins of one case and what they were called with."""

    case: Case
    calls: dict = field(default_factory=dict)

    def answer(self, name: str, args: tuple, value):
        self.calls.setdefault(name, []).append(args)
        if self.case.fails and self.case.fails[0] == name:
            raise self.case.fails[1]
        return value

    def base_is_red(self, repo, base):
        return self.answer("base_is_red", (repo, base), self.case.red)

    def run_json(self, cmd, cwd=None):
        prs = [
            {
                "number": number,
                "body": None if names is None else " ".join(f"openspec/changes/{i}" for i in names),
            }
            for number, names in self.case.prs
        ]
        return self.answer("run_json", (tuple(cmd[:3]), cwd), prs)

    def archive_tree(self, repo, base, dest):
        return self.answer("archive_tree", (repo, base), None)

    def load_derive(self, tree):
        found = types.SimpleNamespace(archived=[], open=[])
        return self.answer("load_derive", (), types.SimpleNamespace(changes=lambda tree: found))

    def roadmap_ids(self, tree, derive):
        return self.answer("roadmap_ids", (), set(self.case.listed))

    def overlay_branches(self, repo, base, tree, ids):
        return self.answer("overlay_branches", (repo, base, frozenset(ids)), {})

    def open_questions(self, tree):
        return self.answer("open_questions", (), set(self.case.asked))

    def held_stages(self, tree, archived, known):
        held = set(self.case.held), set(self.case.endless)
        return self.answer("held_stages", (frozenset(known),), held)

    def run_next(self, repo, tree, roadmap_cmd=None):
        result = {
            "startable": [dict(entry) for entry in self.case.startable],
            "delivering": list(self.case.delivering),
        }
        return self.answer("run_next", (repo, roadmap_cmd), result)

    def worktree_reasons(self, repo, claim_script):
        reasons = {i: set(why) for i, why in self.case.reasons.items()}
        return self.answer("worktree_reasons", (repo, claim_script), reasons)

    def eligible_plan(self, repo, pr_, derive):
        return self.answer("eligible_plan", (repo,), self.case.eligible[pr_["number"]])

    def run(self, cmd, cwd=None):
        names = "".join(f"openspec/changes/{i}/handover.md\n" for i in self.case.names)
        return self.answer("run", (tuple(cmd), cwd), names)

    @contextlib.contextmanager
    def on_the_script(self):
        stand_ins = {name: getattr(self, name) for name in SPOTS}
        with mock.patch.multiple(script, datetime=FixedClock, **stand_ins):
            yield self


# --- the model: what the base's script gives, written without its code ----------------------------


def live_reasons(case: Case) -> dict[str, set[str]]:
    live = {i: set(why) for i, why in case.reasons.items()}
    named = {i for _, names in case.prs for i in names or ()}
    for reason, ids in (
        ("pr", named),
        ("open", case.asked | case.endless),
        ("delivering", case.delivering),
        ("held", case.held),
    ):
        for id_ in ids:
            live.setdefault(id_, set()).add(reason)
    return live


def plan_of(case: Case, live: dict, only: str | None) -> str | None:
    for number, _ in case.prs:
        id_ = case.eligible[number]
        if id_ is None:
            continue
        in_another = any(n != number and id_ in (names or ()) for n, names in case.prs)
        free = not in_another and not live.get(id_, set()) - {"pr"}
        if free and only in (None, f"{id_} plan {number} plan"):
            return f"{id_} plan {number} plan"
    return None


def in_order(case: Case) -> list[dict]:
    rank = {id_: n for n, id_ in enumerate(dict.fromkeys(case.names))}
    going = [entry for entry in case.startable if entry["kind"] != "ready"]
    ready = [entry for entry in case.startable if entry["kind"] == "ready"]
    return sorted(going, key=lambda entry: rank.get(entry["id"], len(rank))) + ready


def item_of(case: Case, live: dict, only: str | None) -> tuple[str | None, list[str]]:
    waiting = {"open", "held"}
    holding = sorted(
        i
        for i, why in live.items()
        if i in case.listed and not (why & waiting and why <= waiting | {"delivering"})
    )
    cap, told = case.limits[0], []
    for entry in in_order(case):
        why = live.get(entry["id"], set())
        if why and not (entry["kind"] in ("next", "close") and why == {"delivering"}):
            told.append(f"{entry['id']} live: {', '.join(sorted(why))}")
        elif entry["kind"] == "ready" and len(holding) >= cap:
            holders = ", ".join(f"{i} ({', '.join(sorted(live[i]))})" for i in holding)
            told.append(f"{entry['id']} held: live cap {cap} full: {holders}")
        else:
            line = f"{entry['id']} {entry['stage']} {entry['task']} {entry['kind']}"
            if only in (None, line):
                return line, told
    return None, told


def stuck_of(case: Case, live: dict) -> dict[str, set[str]]:
    ids = [entry["id"] for entry in case.startable] + list(case.delivering)
    return {
        i: live[i] for i in ids if live.get(i, set()) & {"open", "dirty"} and "claim" not in live[i]
    }


def chosen(case: Case, only: str | None = None) -> tuple[str | None, list[str], dict]:
    """What `choose` gives: the line, the lines of those held back, and who needs a person."""
    live = live_reasons(case)
    line = plan_of(case, live, only)
    if line:
        return line, [], {}
    line, told = item_of(case, live, only)
    return line, told, ({} if line else stuck_of(case, live))


def blocked_of(case: Case, stuck: dict) -> str | None:
    lines = case.printed[-1:] if case.peek else case.printed
    told = [ln.split(" ", 1)[0] for ln in lines if ln.endswith(" blocked")]
    for id_ in stuck:
        if (id_ in told) == case.peek:
            return f"{id_} blocked {','.join(sorted(stuck[id_]))} blocked"
    return None


def expected(case: Case) -> tuple[int, str, str, bool]:
    """Exit code, stdout, stderr and whether a line is logged."""
    if case.red:
        return 1, "base head is red\n", "", False
    capped = sum(not ln.endswith(" blocked") for ln in case.printed) >= case.limits[1]
    last = case.printed[-1] if case.printed else "nothing was started today"
    line, told, stuck = chosen(case, last if capped and case.peek else None)
    err = "".join(f"{entry}\n" for entry in told) if line is None else ""
    if line is None:
        line = blocked_of(case, stuck)
    elif capped and not case.peek:
        return 1, "", "", False
    if line is None:
        return 1, "", err, False
    return 0, f"{line}\n", err, not case.peek


# --- the generated worlds -------------------------------------------------------------------------

ids = st.sampled_from(IDS)
id_sets = st.frozensets(ids, max_size=3)
items = st.builds(
    lambda id_, stage, kind: {"id": id_, "stage": stage[0], "task": stage[1], "kind": kind},
    ids,
    st.sampled_from([(1, "1.1"), (2, "2.1"), ("close", "-")]),
    st.sampled_from(KINDS),
)
printed_lines = st.builds(
    lambda id_, form: form.format(id_),
    ids,
    st.sampled_from(["{} 1 1.1 ready", "{} blocked dirty blocked", "{} plan 3 plan"]),
)
cases = st.builds(
    Case,
    listed=st.frozensets(ids),
    startable=st.lists(items, max_size=4),
    delivering=st.lists(ids, max_size=3, unique=True),
    prs=st.lists(
        st.tuples(st.integers(1, 4), st.none() | st.lists(ids, max_size=2, unique=True).map(tuple)),
        max_size=3,
    ),
    eligible=st.fixed_dictionaries({n: st.none() | ids for n in range(1, 5)}),
    asked=id_sets,
    held=id_sets,
    endless=st.frozensets(ids, max_size=1),
    reasons=st.dictionaries(
        ids, st.sampled_from([("dirty",), ("claim",), ("claim", "dirty")]), max_size=3
    ),
    names=st.lists(ids, max_size=4),
    printed=st.lists(printed_lines, max_size=4),
    limits=st.tuples(st.integers(-1, 4) | st.just(2**70), st.integers(0, 3)),
    peek=st.booleans(),
    red=st.sampled_from([False] * 9 + [True]),
    words=st.tuples(
        st.sampled_from(["develop", "main", "x-", "a b"]),  # one that starts with `-` is refused
        st.sampled_from([None, "", "python -m x", "-x"]),
        st.sampled_from(["/claims/claim.py", "-c", ""]),
    ),
)


@dataclass
class Result:
    code: int
    out: str
    err: str
    logged: list[str]
    repo: Path
    calls: dict


def run_main(case: Case) -> Result:
    """`main` on this case, with a real attempts log under a folder of its own."""
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "x").mkdir()
        repo = Path(tmp).resolve() / "repo"
        log = Path(tmp) / "state" / "attempts"
        log.parent.mkdir()
        before = [f"{TODAY}T00:00:00Z {repo} {ln}\n" for ln in case.printed]
        log.write_text("".join(before), encoding="utf-8")
        base, roadmap_cmd, claim_script = case.words
        argv = [f"--repo={tmp}/x/../repo", f"--claim-script={claim_script}", f"--base={base}"]
        argv += [f"--max-live={case.limits[0]}", f"--max-per-day={case.limits[1]}"]
        argv += [f"--attempts-log={log}"] + ["--peek"] * case.peek
        argv += [] if roadmap_cmd is None else [f"--roadmap-cmd={roadmap_cmd}"]
        out, err = io.StringIO(), io.StringIO()
        with (
            Staged(case).on_the_script() as staged,
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = script.main(argv)
        logged = log.read_text(encoding="utf-8").splitlines(keepends=True)
        assert logged[: len(before)] == before
        return Result(
            code, out.getvalue(), err.getvalue(), logged[len(before) :], repo, staged.calls
        )


@settings(max_examples=400, derandomize=True, deadline=None)
@given(cases)
def test_inv_1_main_prints_logs_and_exits_as_the_model_of_the_base_does(case):
    """Probe of D-56 (2): the choice of an item, `_plan_line` and `_Ask` change no result."""
    code, out, err, logs = expected(case)
    got = run_main(case)
    assert (got.code, got.out, got.err) == (code, out, err)
    assert got.logged == ([f"{STAMP} {got.repo} {out}"] if logs else [])


@settings(max_examples=150, derandomize=True, deadline=None)
@given(cases)
def test_inv_1_each_tool_is_asked_with_the_word_of_the_command_line_that_is_its_own(case):
    """Probe of D-56 (2): no field of `_Ask` reaches another tool than its argument did."""
    got = run_main(case)
    base, roadmap_cmd, claim_script = case.words
    repo = got.repo
    assert got.calls["base_is_red"] == [(repo, base)]
    if case.red:
        assert set(got.calls) == {"base_is_red"}
        return
    assert got.calls["run_json"] == [(("gh", "pr", "list"), repo)]
    assert got.calls["archive_tree"] == [(repo, base)]
    assert got.calls["overlay_branches"] == [(repo, base, case.listed)]
    assert got.calls["held_stages"] == [(case.listed,)]
    assert got.calls["run_next"] == [(repo, roadmap_cmd)]
    assert got.calls["worktree_reasons"] == [(repo, claim_script)]
    assert set(got.calls.get("eligible_plan", [])) <= {(repo,)}
    for cmd, cwd in got.calls.get("run", []):
        assert (cmd[:2], cmd[-3], cwd) == (("git", "log"), f"origin/{base}", repo)


def ask_of(case: Case):
    base, roadmap_cmd, claim_script = case.words
    return script._Ask(Path("rel/repo"), claim_script, base, case.limits[0], roadmap_cmd)


@settings(max_examples=300, derandomize=True, deadline=None)
@given(cases, st.booleans(), st.booleans())
def test_inv_1_choose_gives_the_models_line_with_and_without_its_two_lists(
    case, wants_blocked, wants_stuck
):
    """Probe of D-56 (2): `blocked` and `stuck` given and `None`; the repository is used as given."""
    line, told, stuck = chosen(case)
    blocked, needs = ([] if wants_blocked else None), ({} if wants_stuck else None)
    with Staged(case).on_the_script() as staged:
        assert script.choose(ask_of(case), blocked, needs) == line
    assert blocked == (told if wants_blocked else None)
    assert needs == (stuck if wants_stuck else None)
    assert staged.calls["archive_tree"] == [(Path("rel/repo"), case.words[0])]


def a_case(**given_fields) -> Case:
    fields = {
        "listed": frozenset(IDS),
        "startable": [item("d")],
        "delivering": [],
        "prs": [],
        "eligible": dict.fromkeys(range(1, 5)),
        "asked": frozenset(),
        "held": frozenset(),
        "endless": frozenset(),
        "reasons": {},
        "names": [],
        "printed": [],
        "limits": (2, 3),
    }
    return Case(**{**fields, **given_fields})


@pytest.mark.parametrize("live", [0, 1, 2, 3])
@pytest.mark.parametrize("cap", [-(2**70), -1, 0, 1, 2, 3, 4, 2**70])
def test_inv_1_a_ready_item_starts_exactly_while_fewer_epics_are_live_than_the_cap(live, cap):
    """Probe of D-56 (2): `--max-live` at its bound, below it and far from it."""
    holders = IDS[:live]
    case = a_case(reasons={i: ("claim",) for i in holders}, limits=(cap, 3), peek=True)
    got = run_main(case)
    if live < cap:
        assert (got.code, got.out, got.err) == (0, "d 1 1.1 ready\n", "")
    else:
        names = ", ".join(f"{i} (claim)" for i in holders)
        assert (got.code, got.out) == (1, "")
        assert got.err == f"d held: live cap {cap} full: {names}\n"


def test_inv_1_a_plan_is_printed_before_any_item_and_holds_back_no_line():
    """Probe of D-56 (2): a plan pull request chosen by `_plan_line` when no worktree is live."""
    prs = [(1, None), (2, ("p",)), (3, ("b", "q")), (4, ("c",))]
    eligible = {1: None, 2: "p", 3: "q", 4: "c"}
    case = a_case(prs=prs, eligible=eligible, startable=[item("a", "next"), item("d")], peek=True)
    assert run_main(case).out == "p plan 2 plan\n"
    held = {"asked": frozenset("p"), "reasons": {"q": ("dirty",)}}
    got = run_main(a_case(**{**vars(case), **held}))
    assert (got.code, got.out, got.err) == (0, "c plan 4 plan\n", "")
    twice = [*prs, (1, ("c",))]
    got = run_main(a_case(**{**vars(case), **held, "prs": twice}))
    assert (got.code, got.out, got.err) == (0, "a 1 1.1 next\n", "")


@pytest.mark.parametrize(
    "body,asks",
    [
        ("none", False),
        ("None", False),
        ("NONE.", False),
        ("  nOnE...  ", False),
        ("", False),
        ("none?", True),
        ("none yet", True),
        ("no", True),
        ("None\n\nWhich?", True),
        (". none", True),
        ("nonе", True),  # a Cyrillic letter
    ],
)
def test_inv_1_an_open_section_asks_nothing_exactly_when_it_is_empty_or_none(tmp_path, body, asks):
    """Probe of D-56 (2): the named value `none` is compared as the literal was, in any case."""
    for id_, text in (("a", f"# H\n\n## Open\n{body}\n\n## Next\nx\n"), ("b", "# H\n\n## Next\n")):
        folder = tmp_path / "openspec" / "changes" / id_
        folder.mkdir(parents=True)
        (folder / "handover.md").write_text(text, encoding="utf-8")
    assert script.open_questions(tmp_path) == ({"a"} if asks else set())


def a_started_branch(tree: Path) -> tuple[dict, Path, Path]:
    """An EPIC `a` whose branch ticked a task: the overlaid tree and the base's two texts."""
    folder = tree / "openspec" / "changes" / "a"
    folder.mkdir(parents=True)
    tasks, handover = folder / "tasks.md", folder / "handover.md"
    tasks.write_text("## 1. S\n\n- [x] 1.1 a\n- [ ] 1.2 b\n", encoding="utf-8")
    handover.write_text("the branch's note", encoding="utf-8")
    return {"a": {tasks: "the base's tasks", handover: None}}, tasks, handover


@pytest.mark.parametrize(
    "kind,given_back,asked,restored",
    [
        ("ready", ("next", ["a"]), 1, False),
        ("next", ("next", []), 1, False),
        ("odd", ("odd", []), 1, False),
        ("close", ("close", []), 2, True),
    ],
)
def test_inv_1_an_item_of_a_started_branch_is_next_unless_it_is_a_stage_to_merge(
    tmp_path, kind, given_back, asked, restored
):
    """Probe of D-56 (2): the named kinds `ready` and `close` decide as the literals did."""
    started, tasks, handover = a_started_branch(tmp_path)
    after, delivering = given_back
    answers = []

    def run_next(repo, tree, roadmap_cmd=None):
        answers.append(roadmap_cmd)
        return {"startable": [item("a", kind), item("b")], "delivering": []}

    with mock.patch.object(script, "run_next", run_next):
        result = script.next_with_branches(Path("r"), tmp_path, "cmd", started)
    assert result == {"startable": [item("a", after), item("b")], "delivering": delivering}
    assert answers == ["cmd"] * asked
    assert (tasks.read_text(encoding="utf-8") == "the base's tasks", handover.exists()) == (
        restored,
        not restored,
    )


def test_inv_1_a_started_branch_without_an_item_gets_its_first_open_task(tmp_path):
    """Probe of D-56 (2): an item made for a delivering EPIC keeps the branch's files."""
    started, tasks, handover = a_started_branch(tmp_path)
    given_next = {"startable": [item("b")], "delivering": ["a"]}
    with mock.patch.object(script, "run_next", lambda repo, tree, roadmap_cmd=None: given_next):
        result = script.next_with_branches(Path("r"), tmp_path, None, started)
    assert result["startable"] == [item("a", "next", 1, "1.2"), item("b")]
    assert (tasks.read_text(encoding="utf-8")[:5], handover.exists()) == ("## 1.", True)


# --- the `Failure` paths: the class name is never printed -----------------------------------------


def test_the_old_name_and_the_new_one_are_one_class():
    """Probe of D-56 (2): `Failure` is kept as the name of `FailureError`."""
    assert script.Failure is script.FailureError
    assert (script.Failure.__name__, script.Failure.__mro__[1]) == ("FailureError", Exception)


@pytest.mark.parametrize("spot", SPOTS)
def test_a_failure_of_any_tool_is_its_message_alone_and_exit_two(spot):
    """Probe of D-56 (2): no path prints `Failure` or `FailureError`."""
    case = a_case(fails=(spot, script.Failure("git fetch -q failed (128): no")), prs=[(1, ("a",))])
    got = run_main(case)
    assert (got.code, got.out, got.logged) == (2, "", [])
    assert got.err == "lead-precheck: git fetch -q failed (128): no\n"


@pytest.mark.parametrize("spot", SPOTS)
def test_any_other_error_of_a_tool_names_its_own_class_on_one_line(spot):
    """Probe of D-56 (2): the clause that prints a class name never sees a `Failure`."""
    case = a_case(fails=(spot, ValueError("a\nb\t  c" + "x" * 200)), prs=[(1, ("a",))])
    got = run_main(case)
    assert (got.code, got.out, got.logged) == (2, "", [])
    assert got.err == f"lead-precheck: unexpected ValueError: {('a b c' + 'x' * 200)[:120]}\n"


# --- INV-2: the imports ----------------------------------------------------------------------------


def test_inv_2_the_script_imports_what_the_base_imported_and_dataclasses():
    """Probe of D-56 (2): `dataclasses` is the one module added, and it is the standard library's."""
    modules = set()
    for node in ast.walk(ast.parse(SCRIPT.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            modules.add(node.module)
    at_the_base = {
        "argparse",
        "datetime",
        "fcntl",
        "importlib.util",
        "json",
        "msvcrt",
        "os",
        "pathlib",
        "re",
        "shlex",
        "skillery_roadmap",
        "socket",
        "subprocess",
        "sys",
        "tarfile",
        "tempfile",
        "tools.roadmap",
        "yaml",
    }
    assert modules == at_the_base | {"dataclasses"}
    outside = {name for name in modules if name.split(".")[0] not in sys.stdlib_module_names}
    assert outside == {"skillery_roadmap", "tools.roadmap", "yaml"}


# --- INV-3: the path and the command line ---------------------------------------------------------


class ParsedError(Exception):
    """Carries the parser, and what it read, out of `main`."""


def command_line(argv: list[str]) -> tuple[argparse.ArgumentParser, argparse.Namespace]:
    real = argparse.ArgumentParser.parse_args

    def stop(parser, args=None, namespace=None):
        raise ParsedError(parser, real(parser, args, namespace))

    with (
        mock.patch.object(argparse.ArgumentParser, "parse_args", stop),
        pytest.raises(ParsedError) as caught,
    ):
        script.main(argv)
    return caught.value.args


def refused(argv: list[str]) -> str:
    """The last line argparse prints when it refuses this command line with exit 2."""
    err = io.StringIO()
    with contextlib.redirect_stderr(err), pytest.raises(SystemExit) as caught:
        script.main(argv)
    assert caught.value.code == 2
    return err.getvalue().splitlines()[-1].split(": error: ")[1]


NEEDED = ["--repo", "r", "--claim-script", "c"]


def test_inv_3_the_script_is_at_its_shipped_path_and_its_flags_are_the_shipped_ones():
    """Probe of D-56 (2): the path, each flag, its type, default and help."""
    assert SCRIPT.relative_to(SCRIPT.parents[3]).as_posix() == (
        "skills/epic-delivery/scripts/lead-precheck.py"
    )
    parser, _ = command_line(NEEDED)
    assert parser.description == "What the roadmap lead may start now."
    shipped = {
        action.option_strings[-1]: (
            action.option_strings,
            action.dest,
            action.type,
            action.default,
            action.required,
            action.nargs,
        )
        for action in parser._actions
    }
    assert shipped == {
        "--help": (["-h", "--help"], "help", None, argparse.SUPPRESS, False, 0),
        "--repo": (["--repo"], "repo", Path, None, True, None),
        "--claim-script": (["--claim-script"], "claim_script", None, None, True, None),
        "--base": (["--base"], "base", None, "develop", False, None),
        "--max-per-day": (["--max-per-day"], "max_per_day", int, 3, False, None),
        "--max-live": (["--max-live"], "max_live", int, 2, False, None),
        "--peek": (["--peek"], "peek", None, False, False, 0),
        "--attempts-log": (["--attempts-log"], "attempts_log", Path, None, False, None),
        "--roadmap-cmd": (["--roadmap-cmd"], "roadmap_cmd", None, None, False, None),
    }
    helps = {action.dest: action.help for action in parser._actions[1:]}
    assert helps.pop("roadmap_cmd") == (
        "the roadmap command, run in the extracted base with `next --json` appended "
        "(default: the base's tools.roadmap, else the installed skillery_roadmap)"
    )
    assert set(helps.values()) == {None}


def test_inv_3_the_help_text_starts_as_a_command_and_names_every_flag():
    env = stubs.env(Path("/nonexistent-bin"), COLUMNS="80", NO_COLOR="1")
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, env=env, timeout=60
    )
    assert (done.returncode, done.stderr) == (0, "")
    usage = " ".join(done.stdout.split("\n\n")[0].split())
    assert usage == (
        "usage: lead-precheck.py [-h] --repo REPO --claim-script CLAIM_SCRIPT [--base BASE] "
        "[--max-per-day MAX_PER_DAY] [--max-live MAX_LIVE] [--peek] "
        "[--attempts-log ATTEMPTS_LOG] [--roadmap-cmd ROADMAP_CMD]"
    )


@pytest.mark.parametrize(
    "argv,read",
    [
        ([], {"base": "develop", "max_per_day": 3, "max_live": 2, "peek": False}),
        (["--pe", "--max-l", "5", "--max-p=7"], {"peek": True, "max_live": 5, "max_per_day": 7}),
        (["--max-live=2", "--max-live", "0"], {"max_live": 0}),
        (["--max-live", "-1"], {"max_live": -1}),
        (["--max-live", "2_0"], {"max_live": 20}),
        (["--max-live", " +3 "], {"max_live": 3}),
        (["--max-live", "\u0663"], {"max_live": 3}),
        (["--max-live", str(2**70)], {"max_live": 2**70}),
        (["--base=-x"], {"base": "-x"}),
        (["--base", ""], {"base": ""}),
        (["--base=--upload-pack=x"], {"base": "--upload-pack=x"}),
        (["--roadmap-cmd=-x", "--attempts-log="], {"roadmap_cmd": "-x", "attempts_log": Path()}),
        (["--roadmap-cmd", ""], {"roadmap_cmd": ""}),
        (["--claim-script=--peek"], {"claim_script": "--peek", "peek": False}),
        (["--repo=--help"], {"repo": Path("--help")}),
    ],
)
def test_inv_3_a_command_line_is_read_as_the_shipped_one_reads_it(argv, read):
    """Probe of D-55: a value that looks like an option is a value only behind `=`."""
    _, args = command_line([*NEEDED, *argv])
    assert {name: getattr(args, name) for name in read} == read


@pytest.mark.parametrize(
    "argv,message",
    [
        ([], "the following arguments are required: --repo, --claim-script"),
        (["--repo", "r"], "the following arguments are required: --claim-script"),
        ([*NEEDED, "--max-live", "x"], "argument --max-live: invalid int value: 'x'"),
        ([*NEEDED, "--max-live", "1.5"], "argument --max-live: invalid int value: '1.5'"),
        ([*NEEDED, "--max-live", ""], "argument --max-live: invalid int value: ''"),
        ([*NEEDED, "--max-live"], "argument --max-live: expected one argument"),
        ([*NEEDED, "--max-per-day", "1e3"], "argument --max-per-day: invalid int value: '1e3'"),
        ([*NEEDED, "--base", "-x"], "argument --base: expected one argument"),
        ([*NEEDED, "--roadmap-cmd", "-x"], "argument --roadmap-cmd: expected one argument"),
        ([*NEEDED, "--claim-script", "--peek"], "argument --claim-script: expected one argument"),
        ([*NEEDED, "--attempts-log"], "argument --attempts-log: expected one argument"),
        ([*NEEDED, "--peek=1"], "argument --peek: ignored explicit argument '1'"),
        ([*NEEDED, "--bogus"], "unrecognized arguments: --bogus"),
        ([*NEEDED, "extra"], "unrecognized arguments: extra"),
    ],
)
def test_inv_3_a_bad_command_line_is_refused_before_any_tool_starts(argv, message):
    """Probe of D-55: missing and bad values end with exit 2 and argparse's line."""
    with Staged(a_case()).on_the_script() as staged:
        assert refused(argv) == message
    assert staged.calls == {}


def test_inv_3_an_ambiguous_short_form_is_refused():
    assert refused([*NEEDED, "--max", "1"]).startswith("ambiguous option: --max could match ")


# --- the security surface (D-55): each world is a bare remote, a clone and a stub `gh` -------------


@pytest.fixture(name="world")
def a_world(tmp_path):
    return World(tmp_path)


def start(world, *argv: str, env: dict | None = None, cwd: Path | None = None):
    """The script as a command; `argv` holds every flag, so a test chooses the claim script and log."""
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(world.repo), *argv],
        capture_output=True,
        stdin=subprocess.DEVNULL,
        text=True,
        env={**world.env, **(env or {})},
        cwd=cwd,
        timeout=120,
    )
    return done.returncode, done.stdout, done.stderr


def flags(world, claim=CLAIM) -> list[str]:
    return ["--claim-script", str(claim), "--attempts-log", str(world.log)]


@given(st.text(alphabet=st.sampled_from("ab-/\n\x1b;$ openspec/changes/A.\u2028"), max_size=60))
@settings(max_examples=300, derandomize=True, deadline=None)
def test_an_id_read_from_a_pull_request_body_holds_lower_case_letters_digits_and_hyphens_only(body):
    """Probe of D-55: a body's line breaks and escape sequences reach no line the script prints."""
    with mock.patch.object(script, "worktree_reasons", lambda repo, claim_script: {}):
        live = script.live_set(Path("r"), "c", [{"body": body}], set(), [])
    assert all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", id_) for id_ in live)
    assert all(why == {"pr"} for why in live.values())


@posix_only
def test_a_base_that_is_an_option_of_git_fetch_is_refused_and_runs_nothing(world):
    """`git fetch` would read `--base=--upload-pack=<command>` as its option and start the command."""
    world.base(["a"], epic_files("a"))
    mark = world.tmp / "ran"
    code, out, err = start(world, *flags(world), "--peek", f"--base=--upload-pack=touch {mark};")
    assert (code, out) == (2, "")
    assert err.endswith("error: --base must be a branch name, not an option\n")
    assert not mark.exists()


@posix_only
@pytest.mark.parametrize("char", ["\x0c", "\u2028", '\u00e9 "'])
def test_a_dirty_worktree_is_seen_where_splitlines_would_cut_its_path(world, char):
    """`splitlines` would also cut the worktree list at a form feed or a line separator, and read
    such a worktree as pruned and its EPIC as free. A line feed or a carriage return still cuts it."""
    world.base(["a"], epic_files("a"))
    path = world.tmp / f"w{char}t"
    git(world.repo, "worktree", "add", "-q", "-b", "feature/a", str(path), "develop")
    (path / "scratch.txt").write_text("x", encoding="utf-8")
    assert start(world, *flags(world), "--peek") == (1, "", "a live: dirty\n")


def test_an_item_of_the_roadmap_command_is_printed_and_logged_raw_present_behaviour(world):
    """Found T-3, the same at the base: a line break in an item of `--roadmap-cmd` prints two lines
    and writes a second line into the attempts log; an escape sequence is printed as given."""
    world.base(["a"], epic_files("a"))
    forged = f"a\n2030-01-01T00:00:00Z {world.repo} z 1 1.1 ready"
    told = answer(world, [item(forged)])
    assert start(world, *flags(world), *told) == (0, f"{forged} 1 1.1 ready\n", "")
    logged = world.log.read_text(encoding="utf-8").splitlines()
    assert logged[1:] == [f"2030-01-01T00:00:00Z {world.repo} z 1 1.1 ready 1 1.1 ready"]
    told = answer(world, [item("a", "ready --x", "\x1b[2J", "1.1")])
    assert start(world, *flags(world), "--peek", *told)[:2] == (0, "a \x1b[2J 1.1 ready --x\n")


def test_the_last_line_of_a_failed_tool_is_printed_raw_on_one_line_present_behaviour(world):
    """Found T-4, the same at the base: the escape sequences of a tool's last error line reach
    stderr; its line breaks do not."""
    world.base(["a"], epic_files("a"))
    stubs.install(
        world.tmp / "bin",
        "gh",
        "import sys\nsys.stderr.write('first\\nlast \\x1b[2J\\x07 Failure\\n')\nsys.exit(4)\n",
    )
    assert start(world, *flags(world)) == (
        2,
        "",
        "lead-precheck: gh run list failed (4): last \x1b[2J\x07 Failure\n",
    )
    assert not world.log.exists()


@posix_only
def test_a_claim_the_script_cannot_read_frees_nothing(world):
    """Probe of D-55: a claim without read access is live, and so is one that is no UTF-8."""
    world.base(["a"], epic_files("a"))
    claim = Path(git(world.worktree("a"), "rev-parse", "--absolute-git-dir")) / "claim"
    claim.write_text("{}", encoding="utf-8")
    claim.chmod(0)
    try:
        assert start(world, *flags(world)) == (1, "", "a live: claim\n")
    finally:
        claim.chmod(0o600)
    claim.write_bytes(b"\xff\xfe{")
    assert start(world, *flags(world)) == (1, "", "a live: claim\n")
    assert not world.log.exists()


@posix_only
def test_a_claim_with_a_pid_too_large_for_the_system_is_a_dead_one(world):
    """#1119: it ended the run for every EPIC with an `OverflowError`."""
    world.base(["a"], epic_files("a"))
    claim = Path(git(world.worktree("a"), "rev-parse", "--absolute-git-dir")) / "claim"
    huge = {"kind": "stage", "holder": "x", "pid": 2**70, "host": os.uname().nodename, "time": 0}
    claim.write_text(json.dumps(huge), encoding="utf-8")
    assert start(world, *flags(world), "--peek") == (0, "a 1 1.1 ready\n", "")


def test_the_holder_of_a_claim_reaches_no_line(world):
    """Probe of D-55: a holder with line breaks and an escape sequence is never printed."""
    world.base(["a"], epic_files("a"))
    worktree = world.worktree("a")
    holder = "evil\n\x1b[2J b 1 1.1 ready"
    take = [sys.executable, str(CLAIM), "--worktree", str(worktree), "take", "stage"]
    subprocess.run([*take, "--holder", holder], check=True, capture_output=True)
    assert start(world, *flags(world)) == (1, "", "a live: claim\n")


def test_a_claim_script_is_started_as_a_file_of_this_interpreter_and_only_for_a_worktree(world):
    """Probe of D-55: no shell reads the path; a path that is an option of Python ends the run."""
    world.base(["a"], epic_files("a"))
    assert start(world, *flags(world, "/nonexistent/claim.py"), "--peek")[:2] == (
        0,
        "a 1 1.1 ready\n",
    )
    world.worktree("a")
    ran = world.tmp / "ran"
    hostile = world.tmp / "claim; touch shell-ran.py"
    hostile.write_text(
        f"import pathlib\npathlib.Path({str(ran)!r}).write_text('x')\nprint('null')\n",
        encoding="utf-8",
    )
    assert start(world, *flags(world, hostile), "--peek") == (0, "a 1 1.1 ready\n", "")
    assert ran.exists()
    assert not list(world.tmp.rglob("shell-ran.py"))
    for option in ("-c", "--version", "-"):
        code, out, err = start(
            world, f"--claim-script={option}", "--attempts-log", str(world.log), "--peek"
        )
        assert (code, out, err.count("\n")) == (2, "", 1), option
        assert err.startswith("lead-precheck: ")


def test_the_code_of_a_pull_requests_head_is_never_run(world):
    """Probe of D-55: the roadmap module is the base's; a head's `tools/roadmap` and a `yaml.py`
    at its root are not imported."""
    world.base(["a"], epic_files("a"))
    ran = world.tmp / "ran"
    hostile = f"import pathlib\npathlib.Path({str(ran)!r}).write_text('x')\n"
    files = {**plan_files("p"), "tools/roadmap/derive.py": hostile, "yaml.py": hostile}
    world.pull(5, "p", files, ids=["a", "p"])
    world.set_gh(prs=[pr(5, "p")])
    assert start(world, *flags(world), "--peek") == (0, "p plan 5 plan\n", "")
    assert not ran.exists()


def test_a_branch_name_reaches_a_line_only_as_an_id_of_the_roadmap(world):
    """Probe of D-55: dirty worktrees on hostile branch names add no line and no word."""
    world.base(["a"], epic_files("a"))
    names = ["a", "a\u2028b", "$(id)", "a;b", "--peek", "a.b", "a-\u202e"]
    for n, name in enumerate(names):
        path = world.tmp / f"wt{n}"
        git(world.repo, "worktree", "add", "-q", "-b", f"feature/{name}", str(path), "develop")
        (path / "scratch.txt").write_text("x", encoding="utf-8")
    assert start(world, *flags(world), "--peek", "--max-live", "0") == (1, "", "a live: dirty\n")
    assert start(world, *flags(world)) == (0, "a blocked dirty blocked\n", "a live: dirty\n")
    assert world.log.read_text(encoding="utf-8").split(" ", 2)[2] == "a blocked dirty blocked\n"


@posix_only
def test_the_state_folder_of_the_environment_is_used_as_given_present_behaviour(world):
    """Found T-5, the same at the base: a relative `XDG_STATE_HOME` is taken from the folder the
    script starts in. An empty one is the home folder's; one under a file ends the run."""
    world.base(["a"], epic_files("a"))
    claim = ["--claim-script", str(CLAIM)]
    home = {"HOME": str(world.tmp / "home"), "XDG_STATE_HOME": ""}
    assert start(world, *claim, env=home) == (0, "a 1 1.1 ready\n", "")
    log = world.tmp / "home" / ".local" / "state" / "skillery-lead" / "attempts"
    assert log.read_text(encoding="utf-8").endswith(f" {world.repo} a 1 1.1 ready\n")
    relative = {**home, "XDG_STATE_HOME": "rel state"}
    assert start(world, *claim, env=relative, cwd=world.tmp) == (0, "a 1 1.1 ready\n", "")
    assert (world.tmp / "rel state" / "skillery-lead" / "attempts").is_file()
    blocker = world.tmp / "blocker"
    blocker.write_text("x", encoding="utf-8")
    code, out, err = start(world, *claim, env={**home, "XDG_STATE_HOME": str(blocker)})
    assert (code, out, err.count("\n")) == (2, "", 1)
    assert err.startswith("lead-precheck: attempts log unreadable: ")
