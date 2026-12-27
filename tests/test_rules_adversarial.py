"""Adversarial tests of ``rules.py`` after its cleaning (``own-code-shipped-scripts`` stage 8, D-38).

The cleaning moved the write of a rule file, the findings of ``lint``, the counts of ``stats`` and
part of the parser into new functions, and claims the behaviour of the base (INV-1 to INV-3). These
tests assert that behaviour itself, on edge cases, bad input and limits: each property has its own
oracle, written here, so none needs the base's script.
"""

import ast
import contextlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/rulebook/scripts/rules.py"
RULES = "08 How to/Rules"
PROPOSED = "00 Inbox/proposed"
REPO_RULES = "docs/rules"
TODAY = "2026-10-29"
CLOCK = ["--today", TODAY]
LINT_ERROR, USAGE, ENVIRONMENT, REFUSED = 1, 2, 3, 4
SUBCOMMANDS = (
    *("load", "check", "lint", "where", "search", "cite", "override", "add", "update"),
    *("confirm", "approve", "retire", "renumber", "stats", "reported"),
)
BOUNDED = settings(max_examples=40, deadline=None, derandomize=True)
STRENGTH = {"soft": 1, "default": 2, "hard": 3}
# the order lint reports in: the notes one by one, shared ids, links, cycles, then the warnings
STAGE = {
    **dict.fromkeys(("parse", "missing", "invalid", "regex"), 0),
    "duplicate-id": 1,
    **dict.fromkeys(("dangling", "narrow-exception"), 2),
    "cycle": 3,
    "duplicate": 4,
    **dict.fromkeys(("dead", "redundant"), 5),
    "conflict": 6,
    "weak-exception": 7,
    "vocabulary": 8,
    "oversized": 9,
}
STATS_HEAD = [
    "rules written: 0",
    "memory writes denied: 0",
    "id      loaded cited overridden violated",
]
NO_USAGE = (
    "WARNING no usage data in the window: no session was traced; usage flags are not computed"
)
END = "-- end --"


@pytest.fixture(scope="module")
def rules():
    """The script as a module, loaded the way ``tests/test_rulebook.py`` loads it."""
    if "rulebook_rules" not in sys.modules:
        spec = importlib.util.spec_from_file_location("rulebook_rules", SCRIPT)
        sys.modules[spec.name] = importlib.util.module_from_spec(spec)  # dataclasses look it up
        spec.loader.exec_module(sys.modules[spec.name])
    return sys.modules["rulebook_rules"]


def rule(n, prefix="R", **changes):
    """The properties of the active rule ``<prefix>-000n`` of the activity ``x``; None drops a key."""
    meta = {
        "kind": "rule",
        "id": f"{prefix}-{n:04d}",
        "type": "parameter",
        "strength": "default",
        "status": "active",
        "scope": ["activity:x"],
        "when": f"case {n}",
        "do": f"do thing {n}",
        "because": "test",
        "source": "generated",
        "added": TODAY,
        "last_confirmed": TODAY,
        "private": "true",
    }
    return {k: v for k, v in (meta | changes).items() if v is not None}


def add(n, *extra, **changes):
    """The arguments that add rule number ``n``; a keyword changes or (with None) drops a field."""
    fields = {
        "type": "parameter",
        "strength": "default",
        "scope": "activity:x",
        "when": f"case {n}",
        "do": f"do thing {n}",
        "because": "test",
        "source": "generated",
    } | changes
    named = [x for k, v in fields.items() if v is not None for x in (f"--{k.replace('_', '-')}", v)]
    return ["add", *CLOCK, *named, *extra]


class World:
    """A vault and a repository in a folder of their own; every command runs from the repository."""

    def __init__(self, rules, base):
        self.rules = rules
        self.root = Path(tempfile.mkdtemp(dir=base))
        self.vault = self.root / "vault"
        self.repo = self.root / "repo"
        (self.vault / RULES).mkdir(parents=True)
        (self.repo / ".git").mkdir(parents=True)

    def put(self, meta, name=None, folder=None):
        """Write a rule note into its store (or ``folder`` of the vault) and return its path."""
        home = self.repo / REPO_RULES if meta["id"].startswith("P-") else self.vault / RULES
        path = (self.vault / folder if folder else home) / (name or f"{meta['id']} {meta['do']}.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.rules.dump_note(meta), encoding="utf-8")
        return path

    def environment(self, extra=None):
        return {"MEANINGFY_VAULT": str(self.vault), "HOME": str(self.root)} | (extra or {})

    def run(self, *argv, env=None):
        """Run ``main`` in this process: (exit code, stdout, stderr). An exception passes through."""
        out, err = io.StringIO(), io.StringIO()
        with pytest.MonkeyPatch.context() as patch:
            for name in (*self.rules.LANGFUSE_VARS, "CLAUDE_CONFIG_DIR"):
                patch.delenv(name, raising=False)
            for name, value in self.environment(env).items():
                patch.setenv(name, value)
            patch.chdir(self.repo)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = self.rules.main([str(a) for a in argv])
                except SystemExit as stop:  # argparse
                    code = stop.code
        return code, out.getvalue(), err.getvalue()

    def child(self, *argv, flags=()):
        """Run the script at its shipped path as a child process: (exit code, stdout, stderr)."""
        done = subprocess.run(
            [sys.executable, *flags, str(SCRIPT), *(str(a) for a in argv)],
            cwd=self.repo,
            env=self.environment(),
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        return done.returncode, done.stdout, done.stderr

    def tree(self):
        """Every file under the world, by its path, with its bytes; a folder holds None."""
        return {
            p.relative_to(self.root).as_posix(): p.read_bytes() if p.is_file() else None
            for p in self.root.rglob("*")
        }

    def names(self, folder=RULES):
        return sorted(p.name for p in (self.vault / folder).glob("*.md"))

    def observations(self, spans):
        saved = self.root / "observations.json"
        saved.write_text(json.dumps({"data": spans}), encoding="utf-8")
        return saved


@pytest.fixture(scope="module")
def world(rules, tmp_path_factory):
    """A maker of fresh worlds; module-scoped so that a property can make one per example."""
    base = tmp_path_factory.mktemp("adversarial")
    return lambda: World(rules, base)


@pytest.fixture
def stocked(world):
    """Two vault rules (R-0002 an exception of R-0001), a candidate R-0003, a note elsewhere in
    the vault, and three repository rules of which two share P-0001."""
    w = world()
    w.put(rule(1))
    w.put(rule(2, exception_of="R-0001"))
    w.put(rule(3, status="idea"), folder=PROPOSED)
    w.put(rule(1), name="R-0001 taken name.md", folder="elsewhere")
    w.put(rule(1, "P", added="2026-01-01"))
    w.put(rule(1, "P", do="do thing 1 again"))
    w.put(rule(2, "P"))
    return w


# ---------------------------------------------------------------- the write of a rule file


TEXT = st.text(
    st.characters(exclude_categories=("Cs",), exclude_characters="\n\r"), min_size=1, max_size=40
)


@BOUNDED
@given(do=TEXT, because=TEXT)
def test_an_added_rule_reads_back_as_it_was_given(world, do, because):
    """INV-1 on ``_commit`` and ``_write_note``: an ``add`` is refused by the parser with nothing
    written, or it writes exactly one file, named by the id and the title, that reads back."""
    w = world()
    w.put(rule(1))
    before = w.tree()

    code, out, _ = w.run(*add(2, do=do, because=because))

    if code == USAGE:  # a value that starts with a dash is an option to argparse
        assert w.tree() == before
        return
    title = " ".join(re.sub(r"[^A-Za-z0-9 -]", "", do).split()[:6])
    name = f"vault/{RULES}/R-0002 {title}.md"
    assert (code, out) == (0, f"wrote {RULES}/R-0002 {title}.md\n")
    assert set(w.tree()) - set(before) == {name}
    assert {k: v for k, v in w.tree().items() if k != name} == before
    meta, body = w.rules.parse_note((w.root / name).read_text(encoding="utf-8"))
    assert (meta["id"], meta["do"], meta["because"], body) == ("R-0002", do, because, "")
    assert w.run("lint")[0] == 0


DRY_RUNS = [
    pytest.param(add(4, "--dry-run", slot="s", value="b"), id="add to the vault"),
    pytest.param(add(4, "--dry-run", "--store", "repo"), id="add to the repository"),
    pytest.param(add(4, "--dry-run", "--candidate"), id="add a candidate"),
    pytest.param(add(4, "--dry-run", supersedes="R-0001"), id="add that supersedes"),
    pytest.param(["update", "R-0001", "--do", "new words", "--dry-run"], id="update that renames"),
    pytest.param(["update", "R-0003", "--when", "later", "--dry-run"], id="update of a candidate"),
    pytest.param(["update", "P-0002", "--when", "later", "--dry-run"], id="update in the repo"),
    pytest.param(["renumber", "P-0001", "--dry-run"], id="renumber by id"),
    pytest.param(
        ["renumber", "P-0001 do thing 1.md", "--to", "P-0009", "--dry-run"], id="renumber a file"
    ),
]


@pytest.mark.parametrize("argv", DRY_RUNS)
def test_a_dry_run_changes_no_byte_in_either_store(stocked, argv):
    before = stocked.tree()

    code, out, err = stocked.run(*argv)

    assert (code, err) == (0, "")
    assert out.endswith("dry run: nothing written\n")
    assert "wrote" not in out
    assert stocked.tree() == before


REFUSALS = [
    pytest.param(add(4, exception_of="R-0099"), id="a link to no rule"),
    pytest.param(add(4, strength="HARD"), id="a strength that does not exist"),
    pytest.param(add(4, do=None), id="no do"),
    pytest.param(add(4, "--store", "repo", check_absent="["), id="a pattern that cannot compile"),
    pytest.param(add(1), id="the same rule again"),
    pytest.param(add(4, when="CASE   1", do=" Do  Thing 1 "), id="the same rule in other case"),
    pytest.param(["update", "R-0001", "--exception-of", "R-0002"], id="a cycle"),
    pytest.param(["update", "R-0099", "--when", "later"], id="update of no rule"),
    pytest.param(["update", "R-0001", "--do", "taken name"], id="a name another note has"),
    pytest.param(["confirm", "R-0099", *CLOCK], id="confirm of no rule"),
    pytest.param(["confirm", "R-0003", *CLOCK], id="confirm of a candidate"),
    pytest.param(["retire", "R-0099", "--reason", "old", *CLOCK], id="retire of no rule"),
    pytest.param(["approve", "R-0099", *CLOCK], id="approve of no candidate"),
    pytest.param(["approve", "P-0001", *CLOCK], id="approve in the repository"),
    pytest.param(["renumber", "P-0001", "--to", "P-0002"], id="renumber to a taken id"),
    pytest.param(["renumber", "P-0002"], id="renumber of an id held once"),
    pytest.param(["renumber", "P-0099"], id="renumber of no rule"),
]


@pytest.mark.parametrize("argv", REFUSALS)
def test_a_refused_write_exits_4_and_changes_no_byte(stocked, argv):
    before = stocked.tree()

    code, out, err = stocked.run(*argv)

    assert (code, out) == (REFUSED, "")
    assert err.startswith("refused: ")
    assert stocked.tree() == before


BAD_ARGUMENTS = [
    pytest.param(add(4, "--store", "both"), id="add to a store that does not exist"),
    pytest.param(add(4, exception_of="R-12"), id="add with a link that is no id"),
    pytest.param(add(4, "--candidate", "--store", "repo"), id="a candidate in the repository"),
    pytest.param(["add", "--today", "2026-13-01"], id="add on a day that does not exist"),
    pytest.param(["update", "R-0001"], id="update without a field"),
    pytest.param(["update", "r-0001", "--when", "later"], id="update of an id in lower case"),
    pytest.param(["confirm", "R-00001"], id="confirm of an id of five digits"),
    pytest.param(["approve"], id="approve without an id"),
    pytest.param(["retire", "R-0001"], id="retire without a reason"),
    pytest.param(["renumber", "P-0001", "--to", "P-1"], id="renumber to what is no id"),
    pytest.param(["renumber"], id="renumber without a rule"),
]


@pytest.mark.parametrize("argv", BAD_ARGUMENTS)
def test_a_bad_argument_of_a_write_command_exits_2_and_changes_no_byte(stocked, argv):
    before = stocked.tree()

    code, out, err = stocked.run(*argv)

    assert (code, out) == (USAGE, "")
    assert "rules.py" in err.splitlines()[0]
    assert stocked.tree() == before


def test_an_update_of_do_moves_the_note_to_its_new_name_and_keeps_its_body(world):
    w = world()
    old = w.put(rule(1))
    old.write_text(old.read_text(encoding="utf-8") + "the body\n", encoding="utf-8")

    code, out, _ = w.run("update", "R-0001", "--do", "Say: it plainly!")

    assert (code, out) == (0, f"wrote {RULES}/R-0001 Say it plainly.md\n")
    assert w.names() == ["R-0001 Say it plainly.md"]
    meta, body = w.rules.parse_note(
        (w.vault / RULES / "R-0001 Say it plainly.md").read_text(encoding="utf-8")
    )
    assert (meta, body) == (rule(1, do="Say: it plainly!"), "the body\n")


def test_a_first_candidate_makes_its_folder_and_takes_the_next_id_of_both_folders(world):
    w = world()
    w.put(rule(1))

    code, out, _ = w.run(*add(2, "--candidate"))

    assert (code, out) == (0, f"wrote {PROPOSED}/R-0002 do thing 2.md\n")
    assert (w.names(), w.names(PROPOSED)) == (["R-0001 do thing 1.md"], ["R-0002 do thing 2.md"])
    meta = w.rules.parse_note((w.vault / PROPOSED / "R-0002 do thing 2.md").read_text("utf-8"))[0]
    assert (meta["status"], "approved" in meta) == ("idea", False)


def test_an_update_of_another_field_writes_the_same_file(world):
    w = world()
    path = w.put(rule(1))

    code, out, _ = w.run("update", "R-0001", "--when", "later")

    assert (code, out) == (0, f"wrote {RULES}/R-0001 do thing 1.md\n")
    assert w.names() == ["R-0001 do thing 1.md"]
    assert path.read_text(encoding="utf-8") == w.rules.dump_note(rule(1, when="later"))


def test_an_approval_moves_the_candidate_and_drops_the_rule_it_supersedes(world):
    w = world()
    w.put(rule(1))
    w.put(rule(3, status="idea", supersedes="R-0001"), folder=PROPOSED)

    code, out, _ = w.run("approve", "R-0003", *CLOCK)

    assert code == 0
    assert out.splitlines() == [
        f"wrote {RULES}/R-0003 do thing 3.md",
        f"wrote {RULES}/R-0001 do thing 1.md",
    ]
    assert (w.names(PROPOSED), w.names()) == ([], ["R-0001 do thing 1.md", "R-0003 do thing 3.md"])
    kept = w.rules.parse_note((w.vault / RULES / "R-0001 do thing 1.md").read_text("utf-8"))[0]
    assert (kept["status"], kept["retired_reason"]) == ("dropped", "superseded by R-0003")


def test_a_repository_write_that_changes_nothing_writes_no_file_and_no_pointer(world):
    w = world()
    w.put(rule(1, "P"))
    before = w.tree()

    unchanged = w.run("update", "P-0001", "--when", "case 1")
    changed = w.run("update", "P-0001", "--when", "later")

    assert unchanged == (0, "", "")
    assert changed[0] == 0
    assert changed[1].splitlines()[0] == f"wrote {REPO_RULES}/P-0001 do thing 1.md"
    assert changed[1].splitlines()[1].startswith("wrote AGENTS.md (new")
    assert set(w.tree()) - set(before) == {"repo/AGENTS.md"}


@pytest.fixture
def other_writer(rules, monkeypatch):
    """Another writer that makes a note for the same id between the lint and the write, at the
    first ``times`` writes; returns the list of the files it made."""

    def arrange(w, name_of, times):
        real, made = rules.dump_note, []

        def dump(meta, body=""):
            if len(made) < times:
                theirs = w.vault / RULES / name_of(meta)
                theirs.write_text(real(rule(int(meta["id"][2:]), when="theirs")), encoding="utf-8")
                made.append(theirs)
            return real(meta, body)

        monkeypatch.setattr(rules, "dump_note", dump)
        return made

    return arrange


def test_a_note_another_writer_made_under_the_same_name_is_not_overwritten(world, other_writer):
    """The exclusive create of ``_write_note``: the other writer keeps the id and its bytes."""
    w = world()
    w.put(rule(1))
    made = other_writer(w, lambda meta: f"{meta['id']} do thing 2.md", times=1)

    code, out, err = w.run(*add(2))

    assert (code, out, err) == (0, f"wrote {RULES}/R-0003 do thing 2.md\n", "")
    assert [p.name for p in made] == ["R-0002 do thing 2.md"]
    assert w.rules.parse_note(made[0].read_text(encoding="utf-8"))[0]["when"] == "theirs"
    assert w.names() == ["R-0001 do thing 1.md", "R-0002 do thing 2.md", "R-0003 do thing 2.md"]


def test_an_id_taken_under_another_title_is_given_up_for_the_next_one(world, other_writer):
    w = world()
    w.put(rule(1))
    other_writer(w, lambda meta: f"{meta['id']} their title.md", times=1)

    code, out, err = w.run(*add(2))

    assert (code, out, err) == (0, f"wrote {RULES}/R-0003 do thing 2.md\n", "")
    assert w.names() == ["R-0001 do thing 1.md", "R-0002 their title.md", "R-0003 do thing 2.md"]


@pytest.mark.parametrize("title", ["their title", "do thing 2"])
def test_an_id_taken_twice_exits_4_and_leaves_no_file_of_the_loser(world, other_writer, title):
    w = world()
    w.put(rule(1))
    other_writer(w, lambda meta: f"{meta['id']} {title}.md", times=2)

    code, out, err = w.run(*add(2))

    assert (code, out) == (REFUSED, "")
    assert err == "refused: id R-0003 was taken twice while writing; try again\n"
    assert w.names() == ["R-0001 do thing 1.md", f"R-0002 {title}.md", f"R-0003 {title}.md"]
    assert all(
        w.rules.parse_note(p.read_text(encoding="utf-8"))[0]["when"] == "theirs"
        for p in (w.vault / RULES).glob("R-000[23] *.md")
    )


def test_one_of_three_rules_that_share_an_id_can_be_renumbered(world):
    """The duplicate-id error that stays, now naming two files, is no new error of the write."""
    w = world()
    for n in (1, 2, 3):
        w.put(rule(1, "P", do=f"do thing {n}", when=f"case {n}"))

    code, out, err = w.run("renumber", "P-0001 do thing 3.md")

    assert (code, err) == (0, "")
    assert out.splitlines()[0] == f"wrote {REPO_RULES}/P-0002 do thing 3.md"
    assert sorted(p.name for p in (w.repo / REPO_RULES).iterdir()) == [
        "P-0001 do thing 1.md",
        "P-0001 do thing 2.md",
        "P-0002 do thing 3.md",
    ]


# ---------------------------------------------------------------- the named values of the readers


@pytest.mark.parametrize(
    ("written", "read"),
    [('""', ""), ("''", ""), ('"a"', "a"), ("'it''s'", "it's"), ('"a \\"b\\""', 'a "b"')],
)
def test_a_quoted_value_reads_as_its_text_from_two_quotes_on(rules, written, read):
    assert rules.parse_note(f"---\ndo: {written}\n---\n")[0] == {"do": read}


@pytest.mark.parametrize("written", ['"', "'", '"a', "'a"])
def test_a_quote_that_is_not_closed_cannot_be_read(rules, written):
    with pytest.raises(ValueError, match="unterminated quote"):
        rules.parse_note(f"---\ndo: {written}\n---\n")


@pytest.mark.parametrize(
    ("argv", "loaded"),
    [
        (["--activity", "x"], ["R-0001", "R-0004"]),
        (["--activity", "x", "--context", "audience=a"], ["R-0001", "R-0002", "R-0004"]),
        (["--activity", "x", "--context", "audience=b"], ["R-0001", "R-0004"]),
        (["--activity", "x", "--context", "key=a=b"], ["R-0001", "R-0003", "R-0004"]),
        (["--activity", "y"], ["R-0004"]),
    ],
)
def test_load_gives_the_rules_of_the_activity_and_of_each_key_value_context(world, argv, loaded):
    w = world()
    w.put(rule(1))
    w.put(rule(2, scope=["activity:x", "audience:a"]))
    w.put(rule(3, scope=["activity:x", "key:a=b"]))
    w.put(rule(4, scope=["activity:*"]))

    code, out, _ = w.run("load", *argv)

    assert code == 0
    assert out.splitlines()[-1] == END
    assert [line.split()[0] for line in out.splitlines()[:-1]] == loaded


def test_check_runs_a_rule_that_holds_one_pattern_only(world):
    w = world()
    w.put(rule(1, check_absent="TODO"))
    w.put(rule(2, check_present="Regards"))
    w.put(rule(3))
    draft = w.root / "draft.md"
    draft.write_text("TODO write\n", encoding="utf-8")

    code, out, _ = w.run("check", "--activity", "x", draft)

    assert code == 1
    assert out.splitlines() == [
        "VIOLATION R-0001 line 1: TODO write",
        "VIOLATION R-0002: required pattern 'Regards' not found",
        END,
    ]


# ---------------------------------------------------------------- lint


SCOPES = [["activity:x"], ["activity:x", "audience:a"], ["activity:x", "audience:b"], ["lang:en"]]
LINK = st.one_of(st.none(), st.integers(1, 5).map(lambda n: f"R-{n:04d}"))


@st.composite
def rule_sets(draw):
    """One to seven rule notes over four ids, with shared ids, links, slots and three strengths."""
    return [
        rule(
            draw(st.integers(1, 4)),
            strength=draw(st.sampled_from(list(STRENGTH))),
            status=draw(st.sampled_from(["active", "active", "active", "idea", "dropped"])),
            scope=draw(st.sampled_from(SCOPES)),
            slot=draw(st.sampled_from([None, "s", "s", "t"])),
            value=draw(st.sampled_from(["a", "b"])),
            exception_of=draw(LINK),
            supersedes=draw(LINK),
        )
        for _ in range(draw(st.integers(1, 7)))
    ]


def expected_lint(metas):
    """The oracle: the duplicate-id, dangling and weak-exception lines of notes ``R-000n copy i``."""
    first, files = {}, {}
    for i, meta in sorted(enumerate(metas), key=lambda pair: (pair[1]["id"], pair[0])):
        first.setdefault(meta["id"], meta)
        files.setdefault(meta["id"], []).append(f"{meta['id']} copy {i}.md")
    shared = [
        f"ERROR duplicate-id: {rid}: {', '.join(names)}"
        for rid, names in files.items()
        if len(names) > 1
    ]
    dangling = [
        f"ERROR dangling: {rid}: {link} {meta[link]} does not exist"
        for rid, meta in first.items()
        for link in ("exception_of", "supersedes")
        if link in meta and meta[link] not in first
    ]
    weak = [
        f"WARNING weak-exception: {rid} is weaker than its base {meta['exception_of']}: "
        "draft it at the base's strength"
        for rid, meta in first.items()
        if meta["status"] == "active"
        and meta.get("exception_of") in first
        and STRENGTH[meta["strength"]] < STRENGTH[first[meta["exception_of"]]["strength"]]
    ]
    return shared, dangling, weak


@BOUNDED
@given(metas=rule_sets())
def test_lint_counts_what_it_prints_in_the_order_of_its_stages(world, metas):
    """INV-1 on the six functions of ``lint`` and on ``_dead_lint``: the lines come in the order of
    the stages, three kinds of line are the oracle's, a cycle is named once, and the last line and
    the exit code count the lines."""
    w = world()
    for i, meta in enumerate(metas):
        w.put(meta, name=f"{meta['id']} copy {i}.md")

    code, out, err = w.run("lint", "--store", "vault")

    *lines, total = out.splitlines()
    found = [re.fullmatch(r"(ERROR|WARNING) ([a-z-]+): .+", line) for line in lines]
    assert all(found), lines
    errors = sum(m.group(1) == "ERROR" for m in found)
    assert total == f"{errors} error(s), {len(lines) - errors} warning(s)"
    assert (code, err) == (LINT_ERROR if errors else 0, "")
    stages = [STAGE[m.group(2)] for m in found]
    assert stages == sorted(stages), lines
    assert all((STAGE[m.group(2)] <= STAGE["cycle"]) == (m.group(1) == "ERROR") for m in found)
    shared, dangling, weak = expected_lint(metas)
    assert [ln for ln in lines if ln.startswith("ERROR duplicate-id:")] == shared
    assert [ln for ln in lines if ln.startswith("ERROR dangling:")] == dangling
    assert [ln for ln in lines if ln.startswith("WARNING weak-exception:")] == weak
    cycles = [ln for ln in lines if ln.startswith("ERROR cycle:")]
    assert len(cycles) == len(set(cycles))


@pytest.mark.parametrize(("active", "warned"), [(29, False), (30, False), (31, True), (32, True)])
def test_lint_warns_of_an_activity_from_its_thirty_first_active_rule(world, active, warned):
    w = world()
    for n in range(1, active + 1):
        w.put(rule(n, scope=["activity:bulk"]))
    w.put(rule(99, scope=["activity:bulk"], status="dropped"))

    code, out, _ = w.run("lint")

    line = f"WARNING oversized: activity bulk has {active} active rules (more than 30): split or retire"
    assert code == 0
    assert out.splitlines() == ([line] if warned else []) + [
        f"0 error(s), {int(warned)} warning(s)"
    ]


@pytest.mark.parametrize("link", ["exception_of", "supersedes"])
def test_lint_names_a_cycle_of_three_once(world, link):
    w = world()
    for n, target in ((1, 2), (2, 3), (3, 1), (4, 1)):
        w.put(rule(n, **{link: f"R-{target:04d}"}))

    code, out, _ = w.run("lint")

    assert code == LINT_ERROR
    assert [ln for ln in out.splitlines() if ln.startswith("ERROR cycle")] == [
        f"ERROR cycle: {link}: R-0001 R-0002 R-0003"
    ]


# ---------------------------------------------------------------- stats


def span(command, stdout="", start="2026-10-20T00:00:00Z", kind="SPAN"):
    return {
        "type": kind,
        "startTime": start,
        "input": {"command": f"python3 rules.py {command}"},
        "output": {"stdout": stdout},
    }


LOADED = "R-0001 [default] do thing 1 (because: test)"
SPANS = {
    "load": span("load --activity x", f"{LOADED}\n{END}"),
    "cut": span("load --activity x", LOADED),
    "cite": span("cite R-0001"),
    "violation": span("check --activity x draft.md", f"VIOLATION R-0001 line 1: x\n{END}"),
    "plain": span("override R-0001"),
    "why": span("override R-0001 --reason why"),
    "client asked": span("override R-0001 --reason 'client asked'"),
}


def expected_stats(kinds):
    """The oracle: the lines of ``stats`` for these spans and one rule added long ago."""
    n = {kind: kinds.count(kind) for kind in SPANS}
    overridden = n["plain"] + n["why"] + n["client asked"]
    row = (n["load"], n["cite"], overridden, n["violation"])
    reasons = "; ".join(f'"{k}"' for k in kinds if k in ("why", "client asked"))
    flags = [
        (not n["load"], "FLAG R-0001 never-loaded: propose retire"),
        (
            n["load"] >= 5 and not n["cite"],
            f"FLAG R-0001 loaded-never-cited ({n['load']}): propose revise or narrow its scope",
        ),
        (
            overridden >= 2,
            f"FLAG R-0001 overridden {overridden}: propose revise, supersede or retire; "
            f"reasons: {reasons}",
        ),
        (
            n["violation"] >= 3,
            f"FLAG R-0001 violated {n['violation']}: propose strengthening the procedure, "
            "or ask if it still holds",
        ),
    ]
    return [
        f"window 2026-09-29..{TODAY}: {len(kinds)} observations, {len(kinds)} rules.py events",
        *STATS_HEAD,
        *(["R-0001  {} {} {} {}".format(*row)] if any(row) else []),
        *([f"TRUNCATED {n['cut']} output(s) counted without ids"] if n["cut"] else []),
        *([] if kinds else [NO_USAGE]),
        *(line for holds, line in flags if holds and kinds),
        END,
    ]


@BOUNDED
@given(
    counts=st.fixed_dictionaries(
        {
            "load": st.integers(0, 7),
            "cut": st.integers(0, 3),
            "cite": st.integers(0, 1),
            "violation": st.integers(0, 4),
            "plain": st.integers(0, 2),
            "why": st.integers(0, 2),
            "client asked": st.integers(0, 1),
        }
    ),
    order=st.randoms(use_true_random=False),
)
def test_stats_counts_every_call_and_flags_a_rule_from_its_limit_on(world, counts, order):
    """INV-1 on ``_count_calls``, ``_usage`` and ``_usage_flags``: the row, the truncated outputs,
    the four flags at and around the limits 5, 2 and 3, and the reasons in the order given."""
    kinds = [kind for kind, times in counts.items() for _ in range(times)]
    order.shuffle(kinds)
    w = world()
    w.put(rule(1, added="2026-01-01"))
    saved = w.observations([SPANS[kind] for kind in kinds])

    code, out, err = w.run("stats", "--from-file", saved, *CLOCK)

    assert (code, err) == (0, "")
    assert out.splitlines() == expected_stats(kinds)


def test_stats_reads_every_call_of_one_command_text(world):
    """Two outputs cut short in one span count as two; a ``--reason`` after ``cite`` is no reason."""
    command = (
        "load --activity x && python3 rules.py check --activity x f.md; "
        "python3 rules.py cite R-0001 --reason ignored | cat\n"
        "python3 rules.py override R-0001 --reason 'a b' && python3 rules.py override R-0001"
    )
    w = world()
    w.put(rule(1, added="2026-01-01"))
    saved = w.observations([span(command, "no end marker"), span("load --activity x", LOADED)])

    code, out, _ = w.run("stats", "--from-file", saved, *CLOCK)

    assert code == 0
    assert out.splitlines() == [
        f"window 2026-09-29..{TODAY}: 2 observations, 2 rules.py events",
        *STATS_HEAD,
        "R-0001  0 1 2 0",
        "TRUNCATED 3 output(s) counted without ids",
        "FLAG R-0001 never-loaded: propose retire",
        'FLAG R-0001 overridden 2: propose revise, supersede or retire; reasons: "a b"',
        END,
    ]


def test_stats_counts_the_spans_of_the_window_and_no_generation(world):
    edges = ["2026-09-29T00:00:00Z", "2026-10-29T23:59:59Z"]
    outside = ["2026-09-28T23:59:59Z", "2026-10-30T00:00:00Z", ""]
    spans = [span("cite R-0001", start=day) for day in edges + outside]
    spans.append(span("cite R-0001", kind="GENERATION"))
    spans.append({k: v for k, v in span("cite R-0001").items() if k != "startTime"})
    w = world()
    w.put(rule(1))
    saved = w.observations(spans)

    code, out, _ = w.run("stats", "--from-file", saved, *CLOCK)

    assert code == 0
    assert out.splitlines() == [
        f"window 2026-09-29..{TODAY}: 2 observations, 2 rules.py events",
        *STATS_HEAD,
        "R-0001  0 2 0 0",
        END,
    ]


def test_stats_opens_json_text_and_counts_writes_and_denied_memory_writes(world):
    wrapped = {
        "type": "TOOL",
        "startTime": "2026-10-20T00:00:00Z",
        "input": json.dumps({"command": "python3 rules.py load --activity x"}),
        "output": json.dumps([{"text": f"{LOADED}\n{END}"}]),
    }
    not_json = {**wrapped, "input": "{ not json: rules.py cite R-0001", "output": "[cited"}
    denied = {
        **wrapped,
        "input": {"file": "MEMORY.md"},
        "output": "[rules-first: memory write denied]",
    }
    writes = [
        span("add --do 'x --dry-run y' --when w"),
        span("add --do x --dry-run"),
        span("add --do x --candidate"),
        span("confirm R-0001 ; python3 rules.py update R-0001 --do y | cat"),
        span("retire R-0001 --reason old"),
    ]
    w = world()
    w.put(rule(1))
    saved = w.observations([wrapped, not_json, denied, *writes])

    code, out, _ = w.run("stats", "--from-file", saved, *CLOCK)

    assert code == 0
    assert out.splitlines() == [
        f"window 2026-09-29..{TODAY}: 8 observations, 7 rules.py events",
        "rules written: 3",
        "memory writes denied: 1",
        "id      loaded cited overridden violated",
        "R-0001  1 1 0 0",
        END,
    ]


@pytest.mark.parametrize("since", ["30", "d", "-1d", "30D", "1.5d", "", " 30d"])
def test_stats_refuses_a_since_that_is_not_whole_days(world, since):
    w = world()
    saved = w.observations([])

    code, out, err = w.run("stats", "--from-file", saved, f"--since={since}", *CLOCK)

    assert (code, out) == (USAGE, "")
    assert err == "rules.py: error: --since takes a number of days, such as 30d\n"


@pytest.mark.parametrize(
    "text", ['{"data": [', "", "\ufffe"], ids=["cut short", "empty", "not text"]
)
def test_stats_from_a_file_it_cannot_read_exits_3_with_one_line(world, text):
    w = world()
    saved = w.root / "saved.json"
    saved.write_bytes(text.encode("utf-16") if text == "\ufffe" else text.encode())

    code, out, err = w.run("stats", "--from-file", saved, *CLOCK)

    assert (code, out) == (ENVIRONMENT, "")
    assert err.startswith(f"error: cannot read {saved}: ")
    assert len(err.splitlines()) == 1


def test_stats_with_a_langfuse_no_program_can_reach_exits_3_with_one_line(world):
    """The unreachable case of ``_fetch`` without the network: a scheme nothing can open."""
    w = world()
    langfuse = dict.fromkeys(w.rules.LANGFUSE_VARS, "k") | {"LANGFUSE_BASE_URL": "nothing://host/"}

    code, out, err = w.run("stats", *CLOCK, env=langfuse)

    assert (code, out) == (ENVIRONMENT, "")
    assert err.startswith("error: Langfuse unreachable at nothing://host: ")
    assert len(err.splitlines()) == 1


# ---------------------------------------------------------------- the command line and the imports


@pytest.mark.parametrize("sub", [None, *SUBCOMMANDS])
def test_every_subcommand_answers_help_at_the_shipped_path(world, sub):
    """INV-3: the script is where it was and takes the same subcommands, as a child process."""
    code, out, err = world().child(*([sub] if sub else []), "--help")

    assert (code, err) == (0, "")
    assert out.startswith(f"usage: rules.py {sub} " if sub else "usage: rules.py [-h]")
    if not sub:
        assert f"{{{','.join(SUBCOMMANDS)}}}" in out


def test_the_script_imports_the_standard_library_only(world):
    """INV-2: every import is of the standard library, and the script runs without site packages."""
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    imported = {
        (node.module if isinstance(node, ast.ImportFrom) else alias.name).split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }

    code, out, err = world().child("cite", "R-0001", flags=("-I", "-S"))

    assert imported <= sys.stdlib_module_names
    assert (code, out, err) == (0, "cited R-0001\n", "")


AS_A_CHILD = [
    pytest.param(["lint"], LINT_ERROR, id="lint with errors"),
    pytest.param(["load", "--activity", "x"], 0, id="load"),
    pytest.param(["search", "thing"], 0, id="search"),
    pytest.param(["where"], 0, id="where"),
    pytest.param(["load", "--activity", "x", "--context", "audience"], USAGE, id="a bad context"),
    pytest.param(["cite", "X-0001"], USAGE, id="a bad id"),
    pytest.param(["stats", "--from-file", "none.json", *CLOCK], ENVIRONMENT, id="no saved file"),
    pytest.param(add(1), REFUSED, id="the same rule again"),
    pytest.param(["renumber", "P-0001", "--to", "P-0002"], REFUSED, id="a taken id"),
    pytest.param(add(4, "--dry-run", slot="s", value="b"), 0, id="a dry run"),
]


@pytest.mark.parametrize(("argv", "exit_code"), AS_A_CHILD)
def test_a_child_process_exits_and_prints_as_main_does(stocked, argv, exit_code):
    """INV-1 for a sample as a child process: the exit code a session acts on, and no traceback."""
    here = stocked.run(*argv)

    child = stocked.child(*argv)

    assert child == here
    assert child[0] == exit_code
    assert "Traceback" not in child[2]


def test_reported_stamps_the_local_date_and_leaves_no_temporary_file(world):
    w = world()
    before = datetime.now().astimezone().date().isoformat()

    code, out, err = w.run("reported")

    after = datetime.now().astimezone().date().isoformat()
    assert (code, out, err) == (0, "", "")
    assert w.tree()[f"vault/{RULES}/.steward-last"].decode() in (f"{before}\n", f"{after}\n")
    assert f"vault/{RULES}/.steward-last.tmp" not in w.tree()


def test_the_old_exception_names_are_the_new_classes(rules):
    assert (rules.Usage, rules.Refused) == (rules.UsageError, rules.RefusedError)
    assert not issubclass(rules.RefusedError, (rules.UsageError, rules.EnvError))
    assert not issubclass(rules.UsageError, (rules.RefusedError, rules.EnvError))
