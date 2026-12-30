"""Tests of the integrity guard template (integrity-guard tasks 1.1 and 1.2): fixture git
repositories in tmp_path, the script run as `python3 S`, as TC-07."""

import ast
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.test_skillery_conf import NEW as CONF
from tests.test_skillery_conf import OLD_PROFILE, OLD_STYLE, STATES, STYLES

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "skills/project-setup/assets/templates/quality/check_test_integrity.py"
)
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def load():
    spec = importlib.util.spec_from_file_location("check_test_integrity", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(cwd, *args):
    subprocess.run([*GIT, *args], cwd=cwd, check=True, capture_output=True)


def commit(cwd, message, files=None, remove=()):
    for name, text in (files or {}).items():
        target = Path(cwd, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
    for name in remove:
        Path(cwd, name).unlink()
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "--allow-empty", "-m", message)


def make_repo(tmp_path, files=None):
    git(tmp_path, "init", "-q", "-b", "develop")
    commit(tmp_path, "base", files or {"README.md": "x\n"})
    git(tmp_path, "checkout", "-q", "-b", "feature")
    return tmp_path


def run(cwd, *args):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True
    )
    return done.returncode, done.stdout.splitlines(), done.stderr


# --- 1.1 reader, lift and exits -----------------------------------------------------------------


def test_not_a_git_repository_exits_2(tmp_path):
    code, out, err = run(tmp_path)
    assert (code, out) == (2, [])
    assert "cannot read: not a git repository" in err


def test_unknown_base_exits_2_naming_it(tmp_path):
    make_repo(tmp_path)
    code, out, err = run(tmp_path, "nosuchbase")
    assert (code, out) == (2, [])
    assert "nosuchbase" in err


def test_no_merge_base_exits_2_naming_base(tmp_path):
    make_repo(tmp_path)
    git(tmp_path, "checkout", "-q", "--orphan", "other")
    commit(tmp_path, "unrelated", {"b.txt": "b\n"})
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert "develop" in err


def test_default_base_is_origin_develop_when_the_local_one_is_behind(tmp_path):  # 1094
    make_repo(tmp_path, {"tests/test_x.py": "def test_a():\n    assert 1\n"})
    commit(tmp_path, "merged by others", remove=["tests/test_x.py"])
    git(tmp_path, "update-ref", "refs/remotes/origin/develop", "HEAD")
    commit(tmp_path, "docs", {"README.md": "y\n"})
    assert run(tmp_path, "develop")[0] == 1
    assert run(tmp_path) == (0, [], "")


def test_default_base_is_the_local_develop_without_a_remote_one(tmp_path):  # 1094
    make_repo(tmp_path, {"tests/test_x.py": "def test_a():\n    assert 1\n"})
    commit(tmp_path, "drop", remove=["tests/test_x.py"])
    assert run(tmp_path)[0] == 1


def test_clean_tree_prints_nothing(tmp_path):
    make_repo(tmp_path)
    commit(
        tmp_path,
        "docs",
        {"README.md": "y\n", "tests/unit/test_a.py": "def test_a():\n    assert 1\n"},
    )
    assert run(tmp_path, "develop") == (0, [], "")


def test_binary_file_on_an_unwatched_path_is_clean(tmp_path):
    make_repo(tmp_path)
    Path(tmp_path, "blob.bin").write_bytes(b"\xff\xfe\x00")
    assert run(tmp_path, "develop") == (0, [], "")


def test_all_commits_since_merge_base_count(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "first", {"features/a.feature": "Feature: b\n"})
    commit(tmp_path, "second", {"features/c.feature": "Feature: c\n"})
    code, out, _ = run(tmp_path, "develop")
    assert code == 1
    assert [line.split(": ")[0] for line in out] == ["features/a.feature:1", "features/c.feature:1"]


def test_decision_line_in_a_commit_message_lifts(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "chore: D-3 features/a.feature merged", {"features/a.feature": "Feature: b\n"})
    assert run(tmp_path, "develop") == (
        0,
        ["features/a.feature:1: scenario or spec changed: lifted by D-3"],
        "",
    )


def test_decision_in_change_archived_before_base_does_not_lift(tmp_path):
    make_repo(
        tmp_path,
        {
            "features/a.feature": "Feature: a\n",
            "openspec/changes/archive/old/design.md": "D-9 features/a.feature\n",
        },
    )
    commit(tmp_path, "edit", {"features/a.feature": "Feature: b\n"})
    assert run(tmp_path, "develop")[0] == 1
    Path(tmp_path, "openspec/changes/x/evidence").mkdir(parents=True)
    Path(tmp_path, "openspec/changes/x/evidence/decisions-log.md").write_text(
        "D-3 · features/a.feature: merged\n", encoding="utf-8"
    )
    code, out, _ = run(tmp_path, "develop")
    assert (code, out[0]) == (0, "features/a.feature:1: scenario or spec changed: lifted by D-3")


FIXTURE = Path(__file__).resolve().parent / "fixtures/sample-project"


def sample_repo(tmp_path, files=None):
    """A git copy of the fixture project (D-9) plus files, committed on develop; on branch feature."""
    shutil.copytree(FIXTURE, tmp_path, dirs_exist_ok=True)
    return make_repo(tmp_path, {"README.md": "x\n", **(files or {})})


@pytest.mark.parametrize("name", ["design.md", "evidence/decisions-log.md"])
@pytest.mark.parametrize("path", [".importlinter", "openspec/specs/a/spec.md"])
def test_archived_on_branch_lifts(tmp_path, name, path):
    sample_repo(tmp_path, {path: "a\n"})
    commit(
        tmp_path,
        "archive",
        {path: "b\n", f"openspec/changes/archive/2026-12-22-x/{name}": f"D-1 {path}\n"},
    )
    code, out, _ = run(tmp_path, "develop")
    assert code == 0
    assert out[0].startswith(f"{path}:1: ")
    assert out[0].endswith(": lifted by D-1")


T = "architecture/modules/architecture/examples"
DRIVERS = f"{T}/drivers.csv"
ADD_CACHE = "openspec/changes/add-cache/design.md"


def fixture_text(path):
    return (FIXTURE / path).read_text(encoding="utf-8")


DRAFT_ROW = "DR-9,A new driver,draft,,,,checked,make test-new,Team,\n"


def test_source_changed(tmp_path):
    sample_repo(
        tmp_path,
        {
            "architecture/model/schema.yaml": "a: 1\n",
            "model/schema.yaml": "a: 1\n",
            "architecture/a.feature": "Feature: a\n",
        },
    )
    commit(
        tmp_path,
        "edit",
        {
            DRIVERS: fixture_text(DRIVERS) + DRAFT_ROW,
            "model/schema.yaml": "a: 2\n",
            "architecture/use-cases/a/spec.md": "# A\n",
            "architecture/a.feature": "Feature: b\n",
        },
        remove=["architecture/model/schema.yaml"],
    )
    assert run(tmp_path, "develop")[1] == [
        f"architecture/a.feature:1: source changed: {NO}",
        f"architecture/model/schema.yaml:1: source changed: {NO}",
        f"{DRIVERS}:10: source changed: {NO}",
        f"architecture/use-cases/a/spec.md:1: source changed: {NO}",
    ]


@pytest.mark.parametrize(
    "base_design, message, design, lifted",
    [
        (None, f"D-2 {DRIVERS}", None, True),
        (None, "edit", f"D-2 {DRIVERS}\n", True),
        (f"D-2 {DRIVERS}\n", "edit", None, False),
        (f"D-2 {DRIVERS}\n", "edit", f"D-2 {DRIVERS}\nunrelated\n", False),
    ],
    ids=["commit-message", "added-line", "base-line", "base-line-and-unrelated"],
)
def test_source_lifts_from_own_lines(tmp_path, base_design, message, design, lifted):
    sample_repo(tmp_path, {ADD_CACHE: base_design} if base_design else {})
    files = {DRIVERS: fixture_text(DRIVERS) + DRAFT_ROW}
    if design:
        files[ADD_CACHE] = design
    commit(tmp_path, message, files)
    tail = "lifted by D-2" if lifted else NO
    assert run(tmp_path, "develop")[:2] == (
        0 if lifted else 1,
        [f"{DRIVERS}:10: source changed: {tail}"],
    )


@pytest.mark.parametrize("name", ["design.md", "evidence/decisions-log.md"])
def test_source_and_record_lift_from_a_change_archived_on_the_branch(tmp_path, name):
    sample_repo(tmp_path, {DRIVERS: TWO_ROWS})
    line = f"D-1 {DRIVERS}: DR-3 and DR-4 wording only\n"
    commit(
        tmp_path,
        "archive",
        {DRIVERS: TWO_REWRITTEN, f"openspec/changes/archive/2026-12-22-x/{name}": line},
    )
    code, out, _ = run(tmp_path, "develop")
    assert (code, len(out)) == (0, 3)
    assert all(found.endswith(": lifted by D-1") for found in out)


def test_a_replaced_decision_reports_only_source_changed(tmp_path):
    sample_repo(tmp_path)
    row = "ADR-0002,Record them in a table,planned,add-cache,Maria Ionescu,2026-12-22,reviewed,Why,,,ADR-0001\n"
    commit(tmp_path, f"D-4 {DECISIONS_CSV}", {DECISIONS_CSV: fixture_text(DECISIONS_CSV) + row})
    assert run(tmp_path, "develop")[:2] == (
        0,
        [f"{DECISIONS_CSV}:3: source changed: lifted by D-4"],
    )


def test_realised_by_lifts_nothing(tmp_path):
    sample_repo(tmp_path, {ADD_CACHE: f"D-2 {DRIVERS}\n"})
    row = DRAFT_ROW.replace("draft,,", "planned,add-cache,")
    commit(tmp_path, "edit", {DRIVERS: fixture_text(DRIVERS) + row})
    assert run(tmp_path, "develop")[0] == 1


API = "contracts/request-api.yaml"
CONTRACTS_CSV = f"{T}/contracts.csv"


@pytest.mark.parametrize("cell", [API, f"./{API}"])
def test_named_contract_is_watched(tmp_path, cell):
    table = fixture_text(CONTRACTS_CSV).replace(API, cell) + (
        "CT-2,Elsewhere,present,,Maria Ionescu,2026-12-21,checked,x,https://example.org/api.yaml\n"
        "CT-3,Next,planned,add-rate-limit,Maria Ionescu,2026-12-21,checked,x,contracts/new-api.yaml\n"
    )
    sample_repo(
        tmp_path,
        {
            CONTRACTS_CSV: table,
            API: "a: 1\n",
            "contracts/new-api.yaml": "a: 1\n",
            "api.yaml": "a: 1\n",
            "infra/nodes.yaml": "a: 1\n",
            f"{T}/nodes.csv": "id,title,status,file\nDN-1,Node,present,infra/nodes.yaml\n",
        },
    )
    commit(
        tmp_path,
        "edit",
        {
            API: "a: 2\n",
            "contracts/new-api.yaml": "a: 2\n",
            "api.yaml": "a: 2\n",
            "infra/nodes.yaml": "a: 2\n",
        },
    )
    nodes = f"infra/nodes.yaml:1: source changed: {NO}"
    assert run(tmp_path, "develop")[1] == [f"{API}:1: source changed: {NO}", nodes]
    commit(tmp_path, "delete", remove=[API])
    assert run(tmp_path, "develop")[1] == [f"{API}:1: source changed: {NO}", nodes]
    commit(tmp_path, f"D-3 {API} and infra/nodes.yaml\n")
    assert run(tmp_path, "develop")[0] == 0


# The outline "A row in the base and in the tree": base | tree | add-cache | findings.
ROW_CASES = """
present old d1 | present old d1 | open | none
present old d1 | present old d2 | open | none
present old d1 | present other d1 | open | rewritten, void
present old d1 | present other d2 | open | rewritten
present old d1 | draft old d1 | open | rewritten
present old d1 | planned other d1 | open | rewritten, void
present old d1 | draft other - | open | rewritten
present old d1 | none | open | none
present old d1 | present old d1 + planned new d1 | open | none
present old d1 | present new d1 | archived | rewritten, void
present old d1 + planned new d1 | present old d1 + planned new d1 | archived | none
present old d1 + planned new d1 | present new d1 | archived | none
present old d1 + planned new d1 | present new d1 | open | rewritten
present old d1 + planned new d1 | present other d1 | archived | rewritten, void
present old d1 + planned new d1 | planned new d1 | open | rewritten
present old d1 + planned new d1 | present old d1 + planned other d1 | open | void
present old d1 + planned new d1 | present old d1 | open | none
none | planned new d1 | open | none
none | present new d1 | open | none
planned new d1 | planned other d1 | open | void
planned new d1 | planned other bad | open | void
planned new d1 | planned other d2 | open | none
planned new d1 | draft other d1 | open | void
planned new d1 | draft other - | open | none
planned new d1 | present new d1 | archived | none
planned new d1 | present new d1 | open | none
planned new d1 | present other d1 | open | void
planned new d1 | present other d2 | open | none
planned new d1 | none | open | none
draft old - | draft other - | open | none
draft old - | planned new d1 | open | none
draft old d1 | planned new d1 | open | void
draft old d1 | planned old d1 | open | none
""".strip().splitlines()
DATES = {"d1": "2026-12-21", "d2": "2026-12-30", "bad": "2026-13-40", "-": ""}
HEADER = "id,title,status,realised_by,read_by,read_on\n"
REWRITE_REASON = (
    'plan a row beside it, or name this path, {} and "wording only" in one decision line'
)


def drivers(cell):
    """A drivers.csv holding an untouched DR-1 and the DR-3 rows of one outline cell."""
    text = HEADER + "DR-1,Kept,present,,Maria Ionescu,2026-12-21\n"
    for row in [] if cell == "none" else cell.split(" + "):
        status, title, date = row.split()
        change = "add-cache" if status == "planned" else ""
        text += f"DR-3,{title},{status},{change},Maria Ionescu,{DATES[date]}\n"
    return text


def row_case(tmp_path, case):
    """Run the guard on one outline row; return the findings of DR-3 it reports, and expects."""
    base, tree, cache, expected = [part.strip() for part in case.split("|")]
    folder = "openspec/changes/" + (
        "archive/2026-12-22-add-cache" if cache == "archived" else "add-cache"
    )
    sample_repo(tmp_path, {DRIVERS: drivers(base), f"{folder}/proposal.md": "p\n"})
    commit(tmp_path, "edit", {DRIVERS: drivers(tree)})
    code, out, err = run(tmp_path, "develop")
    assert not err
    kinds = {
        "present record rewritten: DR-3": "rewritten",
        "read-back void: DR-3": "void",
        "source changed": None,
    }
    return {kinds[": ".join(line.split(": ")[1:-1])] for line in out} - {None}, set(
        expected.split(", ")
    )


@pytest.mark.parametrize("case", ROW_CASES)
def test_row_cases_rewritten(tmp_path, case):
    found, expected = row_case(tmp_path, case)
    assert ("rewritten" in found) == ("rewritten" in expected)


def records(out):
    return [line for line in out if ": source changed: " not in line]


@pytest.mark.parametrize("case", ROW_CASES)
def test_row_cases_void(tmp_path, case):
    found, expected = row_case(tmp_path, case)
    assert ("void" in found) == ("void" in expected)


VOID_REASON = "read it again and set a later read_on; a draft may empty it"


@pytest.mark.parametrize("words", ["", ": DR-3", ": DR-3 wording only"])
def test_no_line_lifts_a_void_reading(tmp_path, words):
    sample_repo(tmp_path, {DRIVERS: drivers("planned old d1")})
    commit(tmp_path, f"D-4 {DRIVERS}{words}", {DRIVERS: drivers("planned other d1")})
    assert run(tmp_path, "develop")[:2] == (
        1,
        [
            f"{DRIVERS}:3: source changed: lifted by D-4",
            f"{DRIVERS}:3: read-back void: DR-3: {VOID_REASON}",
        ],
    )


DECISIONS_CSV = f"{T}/decisions.csv"


def test_rewrite_edges_removed_adr_row(tmp_path):
    sample_repo(tmp_path)
    commit(tmp_path, "edit", {DECISIONS_CSV: fixture_text(DECISIONS_CSV).split("ADR-0001")[0]})
    assert records(run(tmp_path, "develop")[1]) == [
        f"{DECISIONS_CSV}:2: present record rewritten: ADR-0001: {REWRITE_REASON.format('ADR-0001')}"
    ]


def test_rewrite_edges_new_column(tmp_path):
    sample_repo(tmp_path)
    text = "".join(
        line + (",note\n" if n == 0 else ",x\n")
        for n, line in enumerate(fixture_text(DRIVERS).splitlines())
    )
    commit(tmp_path, f"D-4 {DRIVERS}", {DRIVERS: text})
    assert run(tmp_path, "develop")[:2] == (0, [f"{DRIVERS}:1: source changed: lifted by D-4"])


def test_rewrite_edges_unrelated_edit_beside_an_unflipped_row(tmp_path):
    base = drivers("present old d1 + planned new d1")
    sample_repo(
        tmp_path,
        {DRIVERS: base, "openspec/changes/archive/2026-12-22-add-cache/proposal.md": "p\n"},
    )
    commit(tmp_path, f"D-4 {DRIVERS}", {DRIVERS: base + "DR-9,More,draft,,,\n"})
    assert run(tmp_path, "develop")[:2] == (0, [f"{DRIVERS}:5: source changed: lifted by D-4"])


TWO_ROWS = HEADER + "DR-3,Three,present,,M,2026-12-21\nDR-4,Four,present,,M,2026-12-21\n"
TWO_REWRITTEN = HEADER + "DR-3,Three!,present,,M,2026-12-30\nDR-4,Four!,present,,M,2026-12-30\n"


def rewrite_two(tmp_path, message):
    sample_repo(tmp_path, {DRIVERS: TWO_ROWS})
    commit(tmp_path, message, {DRIVERS: TWO_REWRITTEN})
    return run(tmp_path, "develop")


def unlifted(ident, line):
    return f"{DRIVERS}:{line}: present record rewritten: {ident}: {REWRITE_REASON.format(ident)}"


def test_wording_only_lifts_its_row(tmp_path):
    code, out, _ = rewrite_two(tmp_path, f"D-4 {DRIVERS}: DR-3 wording only")
    assert code == 1
    assert records(out) == [
        f"{DRIVERS}:2: present record rewritten: DR-3: lifted by D-4",
        unlifted("DR-4", 3),
    ]


@pytest.mark.parametrize(
    "message",
    [
        f"D-4 {DRIVERS}: DR-30 wording only",
        f"D-4 {DRIVERS}: DR-3",
        "D-4 DR-3 wording only",
    ],
)
def test_wording_only_needs_path_id_and_words(tmp_path, message):
    assert records(rewrite_two(tmp_path, message)[1]) == [unlifted("DR-3", 2), unlifted("DR-4", 3)]


def test_wording_only_needs_a_decision_id_other_than_its_own(tmp_path):
    sample_repo(tmp_path)
    text = (
        fixture_text(DECISIONS_CSV)
        .replace("Record architecture", "Note architecture")
        .replace("2026-12-21", "2026-12-30")
    )
    commit(tmp_path, f"ADR-0001 {DECISIONS_CSV} wording only", {DECISIONS_CSV: text})
    assert records(run(tmp_path, "develop")[1]) == [
        f"{DECISIONS_CSV}:2: present record rewritten: ADR-0001: {REWRITE_REASON.format('ADR-0001')}"
    ]


READERS = "architecture/readers.txt"


@pytest.mark.parametrize(
    "message, lifted",
    [(f"D-4 {READERS}", False), (f"D-4 {READERS}: readers", True)],
    ids=["path-alone", "with-readers"],
)
def test_readers_changed(tmp_path, message, lifted):
    sample_repo(tmp_path)
    commit(tmp_path, message, {READERS: fixture_text(READERS) + "Ana Pop\n"})
    tail = "lifted by D-4" if lifted else 'no decision line names this path and "readers"'
    assert run(tmp_path, "develop")[:2] == (
        0 if lifted else 1,
        [f"{READERS}:2: source changed: lifted by D-4", f"{READERS}:2: readers changed: {tail}"],
    )


PAGE = (
    "architecture/modules/architecture/pages/decisions/adr-0001-record-architecture-decisions.adoc"
)
PLANNED_PAGE = PAGE.replace("adr-0001-record-architecture-decisions", "adr-0002-next")


@pytest.mark.parametrize("delete", [False, True], ids=["edited", "deleted"])
def test_adr_prose_rewritten(tmp_path, delete):
    table = fixture_text(DECISIONS_CSV) + (
        "ADR-0002,Next,planned,add-rate-limit,M,2026-12-21,reviewed,x,,decisions/adr-0002-next.adoc,\n"
    )
    other = PAGE.replace("adr-0001-record-architecture-decisions", "index")
    sample_repo(
        tmp_path, {DECISIONS_CSV: table, PAGE: "= One\n", PLANNED_PAGE: "= Two\n", other: "= I\n"}
    )
    commit(
        tmp_path,
        "edit",
        {PLANNED_PAGE: "= Two!\n", other: "= I!\n", **({} if delete else {PAGE: "= One!\n"})},
        remove=[PAGE] if delete else [],
    )
    assert records(run(tmp_path, "develop")[1]) == [
        f"{PAGE}:1: present record rewritten: ADR-0001: {REWRITE_REASON.format('ADR-0001')}"
    ]
    commit(tmp_path, f"D-4 {PAGE}: ADR-0001 wording only")
    assert records(run(tmp_path, "develop")[1]) == [
        f"{PAGE}:1: present record rewritten: ADR-0001: lifted by D-4"
    ]


NO_STATUS = "id,title\nDR-3,Three\n"


@pytest.mark.parametrize("base", [None, NO_STATUS], ids=["absent", "no-status"])
def test_unreadable_tables_in_the_base_give_no_record_finding(tmp_path, base):
    path = f"{T}/gadgets.csv"  # a name the sample project has no table for
    sample_repo(tmp_path, {path: base} if base else {})
    commit(tmp_path, "edit", {path: "id,title\nDR-3,Other\n"})
    code, out, err = run(tmp_path, "develop")
    assert (code, records(out), err) == (1, [], "")


@pytest.mark.parametrize(
    "tree", [NO_STATUS, 'id,status\n"DR-3\n', ""], ids=["no-status", "bad-quote", "empty"]
)
def test_unreadable_tables_in_the_tree_exit_2(tmp_path, tree):
    sample_repo(tmp_path)
    commit(tmp_path, "edit", {DRIVERS: tree})
    assert run(tmp_path, "develop") == (2, [], f"{DRIVERS}: cannot parse\n")


def test_unlifted_finding_says_no_decision_line(tmp_path):
    make_repo(tmp_path, {"features/a.feature": "Feature: a\n"})
    commit(tmp_path, "edit", {"features/a.feature": "Feature: b\n"})
    assert run(tmp_path, "develop")[1] == [
        "features/a.feature:1: scenario or spec changed: no decision line names this path"
    ]


PATHS = st.sampled_from(["tests/a.py", "tests/b.py", "x/c.feature"])


@settings(max_examples=60, deadline=None)
@given(
    paths=st.lists(PATHS, min_size=1, max_size=3, unique=True),
    lines=st.lists(
        st.tuples(
            st.sampled_from(["D-1", "DEC-2", "ADR-3", "none"]),
            PATHS | st.sampled_from(["zzz", "mytests/a.py", "tests/a.py.bak", "docs/x/c.feature"]),
        ),
        max_size=4,
    ),
)
def test_lift_is_per_path(paths, lines):
    """INV-4: a finding is lifted only by a line that holds a decision id and its own path."""
    module = load()
    texts = [f"{ident} {path}" for ident, path in lines]
    found = [(path, 1, "w") for path in paths]
    for (path, _line, _what), lifted in zip(found, module.lift(found, texts), strict=False):
        expected = next((ident for ident, p in lines if ident != "none" and p == path), None)
        assert lifted == expected


# --- 1.2 scenarios and gate configs (K4, K6 files) ------------------------------------------------


def test_untracked_feature_is_found(tmp_path):
    make_repo(tmp_path)
    Path(tmp_path, "new.feature").write_text("Feature: n\n", encoding="utf-8")
    assert run(tmp_path, "develop")[1] == [
        "new.feature:1: scenario or spec changed: no decision line names this path"
    ]


@pytest.mark.parametrize(
    "path",
    [
        "openspec/specs/x/spec.md",
        "openspec/changes/c/specs/x/spec.md",
        "tests/features/a.feature",
        "openspec/changes/archive/x/specs/cap/a.feature",
    ],
)
def test_k4_paths_are_watched(tmp_path, path):
    make_repo(tmp_path, {path: "a\n"})
    commit(tmp_path, "edit", {path: "b\n"})
    assert run(tmp_path, "develop")[1][0].startswith(f"{path}:1: scenario or spec changed")


ARCHIVED = "openspec/changes/archive/2026-12-20-x/specs/cap/spec.md"


@pytest.mark.parametrize("action", ["added", "modified", "deleted"])
@pytest.mark.parametrize("path", [ARCHIVED, "openspec/changes/a/b/specs/cap/spec.md"])
def test_archived_or_nested_change_specs_are_not_k4(tmp_path, path, action):
    """History is not a weakened check: archive/<id>/specs and a folder deeper than one level are out."""
    make_repo(tmp_path, {} if action == "added" else {path: "a\n"})
    if action == "deleted":
        commit(tmp_path, "move", remove=[path])
    else:
        commit(tmp_path, "edit", {path: "b\n"})
    assert run(tmp_path, "develop") == (0, [], "")


@pytest.mark.parametrize("action", ["added", "deleted"])
def test_open_change_spec_is_still_k4(tmp_path, action):
    path = "openspec/changes/open-one/specs/cap/spec.md"
    make_repo(tmp_path, {} if action == "added" else {path: "a\n"})
    if action == "deleted":
        commit(tmp_path, "rm", remove=[path])
    else:
        commit(tmp_path, "add", {path: "b\n"})
    assert run(tmp_path, "develop")[1][0].startswith(f"{path}:1: scenario or spec changed")


K6_FILES = [
    "mypy.ini",
    "ruff.toml",
    ".coveragerc",
    ".importlinter",
    "pytest.ini",
    ".semgrepignore",
    "conftest.py",
    "tests/unit/conftest.py",
    "scripts/quality/check_test_integrity.py",
    "scripts/quality/assurance-tiers.tsv",
]


@pytest.mark.parametrize("path", K6_FILES)
@pytest.mark.parametrize("delete", [False, True])
@pytest.mark.parametrize("lifted", [False, True])
def test_k6_file_changed_or_deleted(tmp_path, path, delete, lifted):
    make_repo(tmp_path, {path: "a = 1\n"})
    message = f"edit D-4 {path}" if lifted else "edit"
    if delete:
        commit(tmp_path, message, remove=[path])
    else:
        commit(tmp_path, message, {path: "a = 2\n"})
    code, out, _ = run(tmp_path, "develop")
    tail = "lifted by D-4" if lifted else "no decision line names this path"
    assert (code, out) == (0 if lifted else 1, [f"{path}:1: gate config changed: {tail}"])


def test_unchanged_k6_file_is_clean(tmp_path):
    make_repo(tmp_path, {"ruff.toml": "a = 1\n"})
    commit(tmp_path, "other", {"README.md": "z\n"})
    assert run(tmp_path, "develop") == (0, [], "")


PYPROJECT = '[project]\nname = "p"\ndependencies = ["a>=1"]\n\n'
TOOL_TABLES = [
    (
        "pyproject.toml",
        PYPROJECT + "[tool.pytest.ini_options]\nxfail_strict = true\n",
        "true",
        "false",
        5,
        "pytest",
    ),
    (
        "pyproject.toml",
        PYPROJECT + "[tool.coverage.report]\nfail_under = 80\n",
        "80",
        "10",
        5,
        "coverage",
    ),
    (
        "pyproject.toml",
        PYPROJECT + "[[tool.mypy.overrides]]\nmodule = 'p.*'\nstrict = true\n",
        "true",
        "false",
        5,
        "mypy",
    ),
    (
        "pyproject.toml",
        PYPROJECT + "[tool]\nruff.lint.select = [\n  'E',\n  'F',\n]\n",
        "  'F',\n",
        "",
        1,
        "ruff",
    ),
    (
        "setup.cfg",
        "[metadata]\nname = p\n\n[tool:pytest]\naddopts = --strict-markers\n",
        "--strict-markers",
        "",
        4,
        "pytest",
    ),
    (
        "setup.cfg",
        "[metadata]\nname = p\n\n[mypy-p.*]\nignore_errors = False\n",
        "False",
        "True",
        4,
        "mypy",
    ),
    (
        "tox.ini",
        "[tox]\nenvlist = py\n\n[pytest]\naddopts = -q %d\n",
        "-q",
        "-q -k no",
        4,
        "pytest",
    ),
    (
        "tox.ini",
        "[tox]\nenvlist = py\n\n[coverage:report]\nfail_under = 80\n",
        "80",
        "10",
        4,
        "coverage",
    ),
]


@pytest.mark.parametrize("path, text, old, new, line, tool", TOOL_TABLES)
@pytest.mark.parametrize("lifted", [False, True])
def test_a_changed_tool_table_is_found(tmp_path, path, text, old, new, line, tool, lifted):
    make_repo(tmp_path, {path: text})
    commit(tmp_path, f"edit D-4 {path}" if lifted else "edit", {path: text.replace(old, new)})
    code, out, _ = run(tmp_path, "develop")
    tail = "lifted by D-4" if lifted else "no decision line names this path"
    assert (code, out) == (
        0 if lifted else 1,
        [f"{path}:{line}: gate config changed: {tool}: {tail}"],
    )


@pytest.mark.parametrize("path, text, old, new, line, tool", TOOL_TABLES)
def test_a_deleted_file_or_an_added_tool_table_is_found(tmp_path, path, text, old, new, line, tool):
    make_repo(tmp_path, {path: text})
    commit(tmp_path, "delete", remove=[path])
    assert run(tmp_path, "develop")[1] == [
        f"{path}:1: gate config changed: {tool}: no decision line names this path"
    ]
    git(tmp_path, "checkout", "-q", "-b", "add")
    commit(tmp_path, "add", {path: text})
    assert run(tmp_path, "HEAD~1")[1] == [
        f"{path}:{line}: gate config changed: {tool}: no decision line names this path"
    ]


@pytest.mark.parametrize(
    "path, before, after",
    [
        (
            "pyproject.toml",
            PYPROJECT + "[tool.ruff]\nline-length = 9\n",
            PYPROJECT.replace("a>=1", "a>=2")
            + "[tool.uv]\npackage = true\n\n# why\n[tool.ruff]\nline-length = 9\n",
        ),
        (
            "setup.cfg",
            "[metadata]\nname = p\n\n[mypy]\nstrict = True\n",
            "[metadata]\nname = q\n\n[mypy]\nstrict = True\n",
        ),
        (
            "tox.ini",
            "[tox]\nenvlist = py\n\n[testenv]\ncommands = a\n",
            "[tox]\nenvlist = q\n\n[testenv]\ncommands = b\n",
        ),
    ],
)
def test_a_change_outside_the_tool_tables_is_clean(tmp_path, path, before, after):
    """The owner's decision on #757: a dependency or a version is no gate."""
    make_repo(tmp_path, {path: before})
    commit(tmp_path, "edit", {path: after})
    assert run(tmp_path, "develop") == (0, [], "")


@pytest.mark.parametrize("path", ["pyproject.toml", "setup.cfg", "tox.ini"])
@pytest.mark.parametrize("texts", [("[a]\nb = 1\n", "[a\nb\n"), ("[a\nb\n", "[a]\nb = 1\n")])
@pytest.mark.parametrize("lifted", [False, True])
def test_a_tool_config_that_cannot_be_parsed_is_found(tmp_path, path, texts, lifted):
    """Broken or repaired: what changed cannot be told, so a decision line has to say it."""
    make_repo(tmp_path, {path: texts[0]})
    commit(tmp_path, f"edit D-4 {path}" if lifted else "edit", {path: texts[1]})
    code, out, _ = run(tmp_path, "develop")
    tail = "lifted by D-4" if lifted else "no decision line names this path"
    assert (code, out) == (
        0 if lifted else 1,
        [f"{path}:1: gate config changed: cannot parse: {tail}"],
    )


# --- 1.3 tests removed and fewer assertions (K1, K2) ---------------------------------------------

NO = "no decision line names this path"
TWO = "def test_a():\n    assert 1\n    assert 2\n\n\ndef test_b():\n    assert 1\n"


def test_removed_assertion_is_found(tmp_path):
    make_repo(tmp_path, {"tests/unit/test_o.py": TWO})
    commit(tmp_path, "weaken", {"tests/unit/test_o.py": TWO.replace("    assert 2\n", "")})
    assert run(tmp_path, "develop")[1] == [
        f"tests/unit/test_o.py:1: assertions 2 -> 1: test_a: {NO}"
    ]


def test_removed_test_is_found_with_its_base_line(tmp_path):
    make_repo(tmp_path, {"tests/unit/test_o.py": TWO})
    commit(
        tmp_path, "drop", {"tests/unit/test_o.py": "def test_a():\n    assert 1\n    assert 2\n"}
    )
    assert run(tmp_path, "develop")[1] == [f"tests/unit/test_o.py:6: test removed: test_b: {NO}"]


def test_renamed_file_removes_its_tests(tmp_path):
    make_repo(tmp_path, {"tests/unit/test_o.py": TWO})
    git(tmp_path, "mv", "tests/unit/test_o.py", "tests/unit/test_p.py")
    commit(tmp_path, "rename")
    assert run(tmp_path, "develop")[1] == [
        f"tests/unit/test_o.py:1: test removed: test_a: {NO}",
        f"tests/unit/test_o.py:6: test removed: test_b: {NO}",
    ]


def test_deleted_file_lists_each_test(tmp_path):
    make_repo(
        tmp_path,
        {
            "tests/a_test.py": "class TestX:\n    def test_m(self):\n        assert 1\n\n"
            "    def helper(self):\n        pass\n\n\ndef test_f():\n    assert 1\n"
        },
    )
    commit(tmp_path, "delete", remove=["tests/a_test.py"])
    assert run(tmp_path, "develop")[1] == [
        f"tests/a_test.py:2: test removed: TestX.test_m: {NO}",
        f"tests/a_test.py:9: test removed: test_f: {NO}",
    ]


def test_assertion_forms_are_counted_by_ast_not_text(tmp_path):
    base = (
        "def test_a(self):\n    with pytest.raises(ValueError):\n        pass\n    self.assertEqual(1, 1)\n"
        "    assert 1\n"
    )
    tree = 'def test_a(self):\n    s = "assert assert assert"\n    self.assertEqual(1, 1)\n    assert 1\n'
    make_repo(tmp_path, {"tests/test_o.py": base})
    commit(tmp_path, "swap", {"tests/test_o.py": tree})
    assert run(tmp_path, "develop")[1] == [f"tests/test_o.py:1: assertions 3 -> 2: test_a: {NO}"]


def test_unparsable_test_file_exits_2(tmp_path):
    make_repo(tmp_path, {"tests/test_o.py": TWO})
    commit(tmp_path, "break", {"tests/test_o.py": "def test_a(:\n"})
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert "tests/test_o.py:1: cannot parse" in err


def test_non_utf8_test_file_cannot_hide_removed_assertions(tmp_path):
    latin = b"# -*- coding: latin-1 -*-\n# caf\xe9\ndef test_a():\n    assert 1 == 1\n    assert 2 == 2\n"
    make_repo(tmp_path, {"README.md": "x\n", "tests/test_a.py": latin})
    commit(
        tmp_path,
        "weaken",
        {"tests/test_a.py": b"# -*- coding: latin-1 -*-\n# caf\xe9\ndef test_a():\n    pass\n"},
    )
    code, out, _ = run(tmp_path, "develop")
    assert (code, out[0].split(": ", 1)[1].startswith("assertions 2 -> 0: test_a")) == (1, True)


def test_adding_a_latin1_byte_hides_no_removed_assertions(tmp_path):
    make_repo(
        tmp_path, {"tests/test_a.py": "def test_a():\n    assert 1 == 1\n    assert 2 == 2\n"}
    )
    commit(tmp_path, "weaken", {"tests/test_a.py": b"# \xe9\ndef test_a():\n    pass\n"})
    assert run(tmp_path, "develop")[0] == 1


def test_deleting_a_non_utf8_test_file_is_found(tmp_path):
    make_repo(
        tmp_path,
        {"README.md": "x\n", "tests/test_a.py": b"# \xe9\ndef test_a():\n    assert 1 == 1\n"},
    )
    commit(tmp_path, "delete", remove=["tests/test_a.py"])
    assert run(tmp_path, "develop")[1] == [f"tests/test_a.py:2: test removed: test_a: {NO}"]


def test_non_utf8_source_cannot_hide_a_removed_contract(tmp_path):
    src = b"# -*- coding: latin-1 -*-\n# caf\xe9\n@require('x')\ndef f(x):\n    return x\n"
    make_repo(tmp_path, {"README.md": "x\n", "src/m.py": src})
    commit(
        tmp_path,
        "drop",
        {"src/m.py": b"# -*- coding: latin-1 -*-\n# caf\xe9\ndef f(x):\n    return x\n"},
    )
    assert run(tmp_path, "develop")[1] == [f"src/m.py:3: contract removed or changed: f: {NO}"]


@pytest.mark.parametrize(
    "line",
    [
        "D-1 mytests/test_a.py merged",
        "D-1 tests/test_a.py.bak merged",
        "D-1 other/tests/test_a.py merged",
        "D-1 tests/test_a.pyc",
        "D-1 tests/ merged",
    ],
)
def test_lift_naming_a_longer_path_containing_the_finding_path_does_not_lift(tmp_path, line):
    make_repo(tmp_path, {"tests/test_a.py": "def test_a():\n    assert 1\n"})
    commit(tmp_path, "weaken", {"tests/test_a.py": "def test_a():\n    pass\n"})
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", line)
    assert run(tmp_path, "develop")[0] == 1


def test_makefile_finding_is_not_lifted_by_a_longer_filename(tmp_path):
    make_repo(tmp_path, {"Makefile": "CHECKS = lint test\n"})
    commit(tmp_path, "gate", {"Makefile": "CHECKS = test\n"})
    git(tmp_path, "commit", "-q", "--allow-empty", "-m", "D-2 docs/Makefile.md updated")
    assert run(tmp_path, "develop")[0] == 1


def test_non_test_python_file_is_ignored(tmp_path):
    make_repo(tmp_path, {"src/a.py": TWO})
    commit(tmp_path, "gone", remove=["src/a.py"])
    assert run(tmp_path, "develop") == (0, [], "")


@settings(max_examples=60, deadline=None)
@given(
    bodies=st.lists(st.tuples(st.integers(0, 3), st.integers(0, 2)), min_size=1, max_size=4),
    added=st.integers(0, 2),
)
def test_strengthening_is_clean(bodies, added):
    """INV-2: more tests, or more assertions in a test, is never a finding."""

    def source(extra_tests, extra):
        tests = [
            f"def test_{i}():\n" + "    assert 1\n" * (n + (extra and more)) + "    pass\n"
            for i, (n, more) in enumerate(bodies)
        ]
        tests += [f"def test_new{i}():\n    pass\n" for i in range(extra_tests)]
        return "\n\n".join(tests)

    assert load().findings("tests/test_x.py", source(0, False), source(added, True)) == []


@pytest.mark.parametrize(
    "path, text",
    [
        ("tests/test_a.py", "D-1 mytests/test_a.py"),
        ("tests/test_a.py", "D-1 tests/test_a.py.bak"),
        ("Makefile", "D-2 docs/Makefile.md"),
        ("tests/test_a.py", "D-1 tests/test_a.py, then more"),
    ],
)
def test_lift_needs_a_token_boundary(path, text):
    assert load().lift([(path, 1, "w")], [text]) == [None if "more" not in text else "D-1"]


# --- 1.4 skip markers and suppressions (K3) -------------------------------------------------------

BASE_TEST = "def test_a():\n    assert 1\n"


def add_line(tmp_path, line, path="tests/test_s.py"):
    make_repo(tmp_path, {path: BASE_TEST})
    commit(tmp_path, "edit", {path: BASE_TEST + line + "\ndef test_b():\n    assert 1\n"})
    return run(tmp_path, "develop")


@pytest.mark.parametrize(
    "marker",
    [
        "@pytest.mark.skip",
        "@pytest.mark.skipif(sys.platform == 'win32')",
        "@pytest.mark.xfail",
        "@pytest.mark.quarantine",
        "pytest.skip('later')",
    ],
)
def test_skip_marker_without_link_is_found(tmp_path, marker):
    code, out, _ = add_line(tmp_path, marker)
    assert (code, out) == (1, [f"tests/test_s.py:3: skip without issue link: {NO}"])


@pytest.mark.parametrize("link", ["# https://github.com/o/r/issues/12", "# see #12"])
def test_skip_marker_with_link_is_clean(tmp_path, link):
    assert add_line(tmp_path, f"@pytest.mark.skip  {link}") == (0, [], "")


@pytest.mark.parametrize(
    "line", ["m = pytest.importorskip('numpy')", "@pytest.mark.skipif(shutil.which('git') is None)"]
)
def test_exempt_skips_are_clean(tmp_path, line):
    assert add_line(tmp_path, line) == (0, [], "")


def test_skip_outside_test_files_is_ignored(tmp_path):
    assert add_line(tmp_path, "skip = 1", "src/a.py") == (0, [], "")


def test_suppressions_are_counted_last_with_exit_unchanged(tmp_path):
    make_repo(tmp_path, {"src/a.py": "x = 1\n"})
    commit(
        tmp_path,
        "edit",
        {
            "src/a.py": "x = 1  # noqa\ny = f()  # type: ignore  # nosemgrep\n",
            "features/a.feature": "Feature: a\n",
        },
    )
    code, out, _ = run(tmp_path, "develop")
    assert code == 1
    assert out[-1] == "suppressions added: 3"
    assert len(out) == 2
    commit(tmp_path, "D-1 features/a.feature")
    assert run(tmp_path, "develop")[0] == 0


def test_the_mutation_marker_is_a_suppression(tmp_path):
    make_repo(tmp_path, {"src/a.py": "x = 1\n"})
    commit(tmp_path, "edit", {"src/a.py": "x = 1  # fermut: ignore\n"})
    assert run(tmp_path, "develop")[1] == ["suppressions added: 1"]


def test_no_suppressions_prints_no_line(tmp_path):
    make_repo(tmp_path, {"src/a.py": "x = 1  # noqa\n"})
    commit(tmp_path, "edit", {"src/a.py": "y = 2\nx = 1  # noqa\n"})
    assert run(tmp_path, "develop") == (0, [], "")


# --- 1.5 contracts (K5) ---------------------------------------------------------------------------

CONTRACT = (
    "class Order:\n    @icontract.require(lambda x: x > 0)\n    def add(self, x):\n        return x\n\n"
    "    @model_validator(mode='after')\n    def check(self):\n        return self\n"
)


def test_removed_require_is_found_with_its_base_line(tmp_path):
    make_repo(tmp_path, {"src/o.py": CONTRACT})
    commit(
        tmp_path,
        "weaken",
        {"src/o.py": CONTRACT.replace("    @icontract.require(lambda x: x > 0)\n", "")},
    )
    assert run(tmp_path, "develop")[1] == [
        f"src/o.py:2: contract removed or changed: Order.add: {NO}"
    ]


def test_changed_validator_argument_is_found(tmp_path):
    make_repo(tmp_path, {"src/o.py": CONTRACT})
    commit(tmp_path, "loosen", {"src/o.py": CONTRACT.replace("mode='after'", "mode='before'")})
    assert run(tmp_path, "develop")[1] == [
        f"src/o.py:6: contract removed or changed: Order.check: {NO}"
    ]


def test_moved_function_keeping_its_decorators_is_clean(tmp_path):
    make_repo(tmp_path, {"src/o.py": CONTRACT})
    moved = "def helper():\n    pass\n\n\n" + CONTRACT.replace(
        "lambda x: x > 0", "lambda x:  x > 0"
    )
    commit(tmp_path, "move", {"src/o.py": moved})
    assert run(tmp_path, "develop") == (0, [], "")


def test_deleted_source_file_lists_its_contracts(tmp_path):
    make_repo(tmp_path, {"src/o.py": CONTRACT})
    commit(tmp_path, "delete", remove=["src/o.py"])
    assert [line.split(": ")[1:3] for line in run(tmp_path, "develop")[1]] == [
        ["contract removed or changed", "Order.add"],
        ["contract removed or changed", "Order.check"],
    ]


PORT = (
    "class OrderRepositoryABC(icontract.DBC):\n    @icontract.ensure(lambda id, result: result is None or result.id == id)\n"
    "    @abc.abstractmethod\n    def get(self, id):\n        ...\n"
)


def test_removed_ensure_on_a_port_is_found_and_lifted_by_a_decision(tmp_path):  # S5
    make_repo(tmp_path, {"adapters/repository.py": PORT})
    weakened = PORT.replace(
        "    @icontract.ensure(lambda id, result: result is None or result.id == id)\n", ""
    )
    commit(tmp_path, "weaken", {"adapters/repository.py": weakened})
    assert run(tmp_path, "develop") == (
        1,
        [f"adapters/repository.py:2: contract removed or changed: OrderRepositoryABC.get: {NO}"],
        "",
    )
    commit(tmp_path, "docs: accept the weaker port\n\nDecision: D-9 adapters/repository.py")
    code, out, _ = run(tmp_path, "develop")
    assert (code, out) == (
        0,
        [
            "adapters/repository.py:2: contract removed or changed: OrderRepositoryABC.get: lifted by D-9"
        ],
    )


def test_added_contract_is_clean(tmp_path):
    make_repo(tmp_path, {"src/o.py": "def f():\n    pass\n"})
    commit(tmp_path, "add", {"src/o.py": "@require(lambda: True)\ndef f():\n    pass\n"})
    assert run(tmp_path, "develop") == (0, [], "")


def test_decorator_in_a_test_file_is_ignored(tmp_path):
    make_repo(tmp_path, {"tests/test_o.py": "@require(1)\ndef test_a():\n    assert 1\n"})
    commit(tmp_path, "edit", {"tests/test_o.py": "def test_a():\n    assert 1\n"})
    assert run(tmp_path, "develop") == (0, [], "")


def test_unparsable_source_file_exits_2(tmp_path):
    make_repo(tmp_path, {"src/o.py": CONTRACT})
    commit(tmp_path, "break", {"src/o.py": "def f(:\n"})
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert "src/o.py:1: cannot parse" in err


# --- 1.6 Makefile (K6) and profile (K7) -----------------------------------------------------------

MAKE = (
    "CHECKS = lint test \\\n    check-layers\nADVISORY = check-semgrep\n\n"
    "test:\n\tpytest --cov-fail-under=80\n"
)
RANK = {"off": 0, "advisory": 1, "enforced": 2}
REGISTRY = "# header\nruff\tmake\tlint\tenforced\tenforced\tenforced\tRuff\nlayers\tmake\tcheck-layers\toff\tenforced\tenforced\tL\n"
REGISTRY_PATH = "scripts/quality/assurance-tiers.tsv"


def profile(tier, *overrides):
    text = f'archetype = "product"\ntier = "{tier}"\n'
    for check, level, *decision in overrides:
        text += f'[[override]]\ncheck = "{check}"\nlevel = "{level}"\nreason = "r"\n'
        text += f'decision = "{decision[0]}"\n' if decision else ""
    return text


@pytest.mark.parametrize("what", ["check-layers", "lint", "check-semgrep"])
def test_makefile_target_lowered(tmp_path, what):
    """check-layers moves CHECKS to ADVISORY; lint is dropped; check-semgrep is dropped."""
    make_repo(tmp_path, {"Makefile": MAKE})
    text = {
        "check-layers": MAKE.replace(
            "CHECKS = lint test \\\n    check-layers\nADVISORY = check-semgrep",
            "CHECKS = lint test\nADVISORY = check-semgrep check-layers",
        ),
        "lint": MAKE.replace("lint test", "test"),
        "check-semgrep": MAKE.replace("ADVISORY = check-semgrep", "ADVISORY ="),
    }[what]
    commit(tmp_path, "lower", {"Makefile": text})
    code, out, _ = run(tmp_path, "develop")
    assert code == 1
    assert len(out) == 1
    assert out[0].startswith("Makefile:")
    assert out[0].endswith(f"gate lowered: {what}: {NO}")


def test_cov_fail_under_lowered(tmp_path):
    make_repo(tmp_path, {"Makefile": MAKE})
    commit(tmp_path, "lower", {"Makefile": MAKE.replace("=80", "=70")})
    assert run(tmp_path, "develop")[1] == [
        f"Makefile:6: gate lowered: --cov-fail-under 80 -> 70: {NO}"
    ]


def test_makefile_target_added_or_raised_is_clean(tmp_path):
    make_repo(tmp_path, {"Makefile": MAKE})
    commit(
        tmp_path,
        "raise",
        {
            "Makefile": MAKE.replace("ADVISORY = check-semgrep", "ADVISORY =")
            .replace("CHECKS = lint", "CHECKS = check-semgrep new lint")
            .replace("=80", "=90")
        },
    )
    assert run(tmp_path, "develop") == (0, [], "")


def test_deleted_makefile_lowers_each_gate(tmp_path):
    make_repo(tmp_path, {"Makefile": MAKE})
    commit(tmp_path, "gone", remove=["Makefile"])
    assert len(run(tmp_path, "develop")[1]) == 5


def test_makefile_target_lowering_is_lifted_by_decision(tmp_path):
    make_repo(tmp_path, {"Makefile": MAKE})
    commit(tmp_path, "D-5 Makefile", {"Makefile": MAKE.replace("lint test", "test")})
    assert run(tmp_path, "develop") == (0, ["Makefile:1: gate lowered: lint: lifted by D-5"], "")


def profile_repo(tmp_path, text, registry=REGISTRY):
    files = {"quality-profile.toml": text}
    if registry is not None:
        files[REGISTRY_PATH] = registry
    make_repo(tmp_path, files)


def test_profile_tier_changes(tmp_path):
    profile_repo(tmp_path, profile("critical"), "r1\tmake\tt\toff\tadvisory\tenforced\tc\n")
    commit(tmp_path, "lower", {"quality-profile.toml": profile("standard")})
    assert run(tmp_path, "develop")[1] == [
        f"quality-profile.toml:2: level lowered: r1 enforced -> advisory: {NO}"
    ]
    commit(tmp_path, "raise", {"quality-profile.toml": profile("critical")})
    assert run(tmp_path, "develop") == (0, [], "")


def test_reason_only_edit_is_clean(tmp_path):
    profile_repo(tmp_path, profile("standard", ("layers", "off")))
    commit(
        tmp_path,
        "reason",
        {"quality-profile.toml": profile("standard", ("layers", "off")).replace('"r"', '"other"')},
    )
    assert run(tmp_path, "develop") == (0, [], "")


def test_deleted_profile_is_a_finding(tmp_path):
    make_repo(tmp_path, {**TIERED, OLD_PROFILE: profile("critical")})
    commit(tmp_path, "gone", remove=[OLD_PROFILE])
    assert run(tmp_path, "develop") == (
        1,
        [
            f"{OLD_PROFILE}:1: level lowered: r1 enforced -> advisory: {NO}",
            f"{OLD_PROFILE}:1: level lowered: r2 enforced -> off: {NO}",
        ],
        "",
    )


def test_added_profile_is_clean(tmp_path):
    make_repo(tmp_path)
    commit(tmp_path, "add", {"quality-profile.toml": profile("standard")})
    assert run(tmp_path, "develop") == (0, [], "")


def test_override_decision_lifts_its_row(tmp_path):
    profile_repo(tmp_path, profile("standard"))
    commit(
        tmp_path,
        "override",
        {"quality-profile.toml": profile("standard", ("layers", "off", "DEC-4"))},
    )
    assert run(tmp_path, "develop") == (
        0,
        ["quality-profile.toml:4: level lowered: layers enforced -> off: lifted by DEC-4"],
        "",
    )
    commit(
        tmp_path,
        "second",
        {"quality-profile.toml": profile("standard", ("layers", "off", "DEC-4"), ("ruff", "off"))},
    )
    out = run(tmp_path, "develop")
    assert out[0] == 1
    assert out[1][0].endswith(f"level lowered: ruff enforced -> off: {NO}")
    assert out[1][1].endswith("layers enforced -> off: lifted by DEC-4")


def test_unparsable_profile_exits_2(tmp_path):
    profile_repo(tmp_path, profile("standard"))
    commit(tmp_path, "break", {"quality-profile.toml": "tier = = \n"})
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert "quality-profile.toml: cannot parse" in err


def test_profile_without_registry_copy_exits_2(tmp_path):
    profile_repo(tmp_path, profile("critical"), registry=None)
    commit(tmp_path, "lower", {"quality-profile.toml": profile("standard")})
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert "MISSING: scripts/quality/assurance-tiers.tsv" in err


LEVELS = st.sampled_from(["off", "advisory", "enforced"])
TIERS = st.sampled_from(["script", "standard", "critical"])
SIDE = st.tuples(TIERS, st.one_of(st.none(), LEVELS))


@settings(max_examples=80, deadline=None)
@given(rows=st.lists(st.tuples(LEVELS, LEVELS, LEVELS), min_size=1, max_size=3), old=SIDE, new=SIDE)
def test_profile_finding_iff_a_level_falls(rows, old, new):
    """INV-3: a finding exists exactly when some row's effective level falls."""
    registry = "".join(f"r{i}\tmake\tt\t{a}\t{b}\t{c}\tx\n" for i, (a, b, c) in enumerate(rows))

    def level(side, i):
        tier, override = side
        return (
            override
            if override and i == 0
            else rows[i][["script", "standard", "critical"].index(tier)]
        )

    def text(side):
        tier, override = side
        return profile(tier, *([("r0", override)] if override else []))

    expected = any(RANK[level(new, i)] < RANK[level(old, i)] for i in range(len(rows)))
    found = load().findings("quality-profile.toml", text(old), text(new), registry)
    assert bool(found) == expected


# --- one-config-file 1.8: the settings of both sides (D-6) ----------------------------------------

STYLES_PATH = "scripts/quality/development-styles.tsv"
TIERED = {
    REGISTRY_PATH: "r1\tmake\tt\toff\tadvisory\tenforced\tc\nr2\tmake\tt\toff\toff\tenforced\tc\n",
    STYLES_PATH: STYLES,
}
LOW_CODE = 'style = "low-code"\n[[gate]]\noutcome = "setup"\nto = "low-code"\n'
ENGINEERED = LOW_CODE.replace("low-code", "engineered")
R1_OFF = profile("standard", ("r1", "off"))
TO_SCRIPT = f"1: level lowered: r1 advisory -> off: {NO}"


@pytest.mark.parametrize(
    ("texts", "tier"),
    [(texts, tier) for texts, _style, tier, error in STATES.values() if not error],
    ids=[name for name, row in STATES.items() if not row[3]],
)
def test_the_guards_copy_reads_each_state_as_the_reader(texts, tier):
    assert load().settings_of(*texts, STYLES) == (tier, [])


THE_MOVE = None  # the branch runs `skillery_conf.py move`, which writes and deletes by itself
# (files at the base, files the branch writes, files it deletes, the finding lines)
SETTINGS_CASES = {
    "new-file-added": ({}, {CONF: 'tier = "script"\n'}, [], [f"{CONF}:{TO_SCRIPT}"]),
    "new-file-with-a-lighter-style": ({}, {CONF: LOW_CODE}, [], [f"{CONF}:{TO_SCRIPT}"]),
    "new-file-edited": (
        {CONF: 'tier = "standard"\n'},
        {CONF: LOW_CODE},
        [],
        [f"{CONF}:{TO_SCRIPT}"],
    ),
    "new-file-raised": ({CONF: LOW_CODE}, {CONF: 'tier = "critical"\n'}, [], []),
    "new-file-deleted": (
        {CONF: 'tier = "critical"\n'},
        {},
        [CONF],
        [
            f"{CONF}:1: level lowered: r1 enforced -> advisory: {NO}",
            f"{CONF}:1: level lowered: r2 enforced -> off: {NO}",
        ],
    ),
    "old-profile-added": (
        {},
        {OLD_PROFILE: 'tier = "script"\n'},
        [],
        [f"{OLD_PROFILE}:{TO_SCRIPT}"],
    ),
    "old-profile-loses-its-default-tier": (
        {OLD_PROFILE: 'archetype = "product"\ntier = "standard"\n'},
        {OLD_PROFILE: 'archetype = "product"\n'},
        [],
        [],
    ),
    "old-profile-loses-a-critical-tier": (
        {OLD_PROFILE: 'archetype = "product"\ntier = "critical"\n'},
        {OLD_PROFILE: 'archetype = "product"\n'},
        [],
        [
            f"{OLD_PROFILE}:1: level lowered: r1 enforced -> advisory: {NO}",
            f"{OLD_PROFILE}:1: level lowered: r2 enforced -> off: {NO}",
        ],
    ),
    "old-profile-gains-a-lower-tier": (
        {OLD_PROFILE: 'archetype = "product"\n'},
        {OLD_PROFILE: 'tier = "script"\n'},
        [],
        [f"{OLD_PROFILE}:{TO_SCRIPT}"],
    ),
    "old-profile-with-no-tier-gains-an-override": (
        {OLD_PROFILE: 'archetype = "product"\n'},
        {OLD_PROFILE: '# no tier\n[[override]]\ncheck = "r1"\nlevel = "off"\n'},
        [],
        [f"{OLD_PROFILE}:2: level lowered: r1 advisory -> off: {NO}"],
    ),
    "old-profile-deleted-beside-a-lighter-style": (
        {OLD_STYLE: LOW_CODE, OLD_PROFILE: profile("standard")},
        {},
        [OLD_PROFILE],
        [f"{OLD_PROFILE}:{TO_SCRIPT}"],
    ),
    "move": (
        {OLD_STYLE: LOW_CODE, OLD_PROFILE: R1_OFF},
        THE_MOVE,
        [],
        [],
    ),
    "move-of-a-default-repository": (
        {OLD_STYLE: ENGINEERED, OLD_PROFILE: profile("standard")},
        THE_MOVE,
        [],
        [],
    ),
    "move-that-lowers-is-reported-once": (
        {OLD_STYLE: ENGINEERED, OLD_PROFILE: profile("standard")},
        {CONF: 'tier = "script"\n'},
        [OLD_STYLE, OLD_PROFILE],
        [f"{CONF}:{TO_SCRIPT}"],
    ),
    "back-to-the-old-file-is-reported-once": (
        {CONF: 'tier = "standard"\n'},
        {OLD_PROFILE: 'tier = "script"\n'},
        [CONF],
        [f"{CONF}:{TO_SCRIPT}"],
    ),
    "both-at-the-base": (
        {CONF: 'tier = "standard"\n', OLD_PROFILE: 'tier = "critical"\n'},
        {CONF: "# the default\n"},
        [OLD_PROFILE],
        [],
    ),
    "old-style-added": ({}, {OLD_STYLE: LOW_CODE}, [], [f"{OLD_STYLE}:{TO_SCRIPT}"]),
    "old-style-edited": (
        {OLD_STYLE: ENGINEERED},
        {OLD_STYLE: LOW_CODE},
        [],
        [f"{OLD_STYLE}:{TO_SCRIPT}"],
    ),
    "old-style-edited-beside-a-written-tier": (
        {OLD_STYLE: ENGINEERED, OLD_PROFILE: profile("standard")},
        {OLD_STYLE: LOW_CODE},
        [],
        [],
    ),
    "both-old-files-edited-is-reported-once": (
        {OLD_STYLE: ENGINEERED, OLD_PROFILE: 'tier = "standard"\n'},
        {OLD_STYLE: LOW_CODE, OLD_PROFILE: 'tier = "script"\n'},
        [],
        [f"{OLD_PROFILE}:{TO_SCRIPT}"],
    ),
    "a-new-file-git-ignores-hides-nothing": (
        {OLD_PROFILE: profile("standard"), ".gitignore": f"{CONF}\n"},
        {CONF: 'tier = "script"\n'},
        [OLD_PROFILE],
        [f"{OLD_PROFILE}:{TO_SCRIPT}"],
    ),
}


@pytest.mark.parametrize(
    ("base", "edits", "remove", "lines"), SETTINGS_CASES.values(), ids=SETTINGS_CASES
)
def test_settings_of_both_sides_are_compared(tmp_path, base, edits, remove, lines):
    make_repo(tmp_path, {**TIERED, **base})
    if edits is THE_MOVE:
        reader = SCRIPT.with_name("skillery_conf.py")
        subprocess.run([sys.executable, str(reader), "move", str(tmp_path)], check=True)
        assert not (tmp_path / OLD_PROFILE).exists()
    commit(tmp_path, "edit", edits, remove)
    assert run(tmp_path, "develop") == (1 if lines else 0, lines, "")


def test_an_old_profile_that_loses_its_tier_beside_a_lighter_style_is_a_finding(tmp_path):
    make_repo(tmp_path, {**TIERED, OLD_STYLE: ENGINEERED, OLD_PROFILE: profile("standard")})
    commit(tmp_path, "no tier", {OLD_STYLE: LOW_CODE, OLD_PROFILE: 'archetype = "product"\n'})
    assert run(tmp_path, "develop") == (1, [f"{OLD_PROFILE}:{TO_SCRIPT}"], "")


def test_an_old_profile_that_loses_its_tier_as_the_registry_arrives_is_a_finding(tmp_path):
    make_repo(tmp_path, {STYLES_PATH: STYLES, OLD_PROFILE: profile("critical")})
    edits = {REGISTRY_PATH: TIERED[REGISTRY_PATH], OLD_PROFILE: 'archetype = "product"\n'}
    commit(tmp_path, "no tier", edits)
    code, out, _err = run(tmp_path, "develop")
    assert code == 1
    assert f"{OLD_PROFILE}:1: level lowered: r1 enforced -> advisory: {NO}" in out


def test_a_first_scaffold_lowers_nothing(tmp_path):
    make_repo(tmp_path)
    commit(tmp_path, "scaffold", {**TIERED, CONF: LOW_CODE})
    out = run(tmp_path, "develop")[1]
    assert [line for line in out if "level lowered" in line or CONF in line] == []


def test_an_override_of_the_new_file_is_found_at_its_header_and_lifted_by_its_decision(tmp_path):
    make_repo(tmp_path, {**TIERED, CONF: 'tier = "critical"\n'})
    text = profile("critical", ("r2", "off"), ("r1", "off", "DEC-4"))
    commit(tmp_path, "override", {CONF: text})
    assert run(tmp_path, "develop") == (
        1,
        [
            f"{CONF}:3: level lowered: r2 enforced -> off: {NO}",
            f"{CONF}:7: level lowered: r1 enforced -> off: lifted by DEC-4",
        ],
        "",
    )


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("tier = = \n", f"{CONF}: cannot parse\n"),
        ('tier = "gold"\n', f"{CONF}: cannot parse\n"),
        ('style = "waterfall"\n', f"{CONF}: cannot parse\n"),
        ('tier = "standard"\noverride = 3\n', f"{CONF}: cannot parse\n"),
    ],
    ids=["malformed", "unknown-tier", "unknown-style", "odd-override"],
)
def test_a_new_file_that_cannot_be_compared_exits_2(tmp_path, text, message):
    make_repo(tmp_path, TIERED)
    commit(tmp_path, "odd", {CONF: text})
    assert run(tmp_path, "develop") == (2, [], message)


def test_no_tier_and_no_style_table_exits_2(tmp_path):
    make_repo(tmp_path, {REGISTRY_PATH: TIERED[REGISTRY_PATH], OLD_PROFILE: profile("standard")})
    commit(tmp_path, "gone", remove=[OLD_PROFILE])
    code, out, err = run(tmp_path, "develop")
    assert (code, out) == (2, [])
    assert STYLES_PATH in err
    assert "copy assets/styles.tsv of the skill development-style there" in err


@pytest.mark.parametrize("name", [CONF, OLD_PROFILE])
def test_a_settings_file_replaced_by_a_link_exits_2(tmp_path, name):
    """The link's target could change later on a path no rule watches."""
    text = 'tier = "critical"\n'
    make_repo(tmp_path, {**TIERED, name: text, "other.toml": text})
    (tmp_path / name).unlink()
    (tmp_path / name).symlink_to("other.toml")
    assert run(tmp_path, "develop") == (2, [], f"{name}: cannot parse\n")


def test_settings_deleted_with_their_registry_leave_the_registrys_finding(tmp_path):
    make_repo(tmp_path, {**TIERED, CONF: 'tier = "critical"\n'})
    commit(tmp_path, "no tiers any more", remove=[CONF, REGISTRY_PATH])
    assert run(tmp_path, "develop")[:2] == (1, [f"{REGISTRY_PATH}:1: gate config changed: {NO}"])


# --- the bypasses of issue 757 --------------------------------------------------------------------

T_A = "tests/test_a.py"
ONE = "import pytest\n\n\ndef test_a():\n    assert 1\n"


def edit(tmp_path, path, old, new):
    """What the guard finds, without line and reason, when one file changes from old to new."""
    make_repo(tmp_path, {path: old})
    commit(tmp_path, "edit", {path: new})
    code, out, err = run(tmp_path, "develop")
    assert (code, err) == (1 if out else 0, "")
    return [line.split(": ", 1)[1].removesuffix(f": {NO}") for line in out]


@pytest.mark.parametrize("base", ["--independent", "--octopus", "--fork-point", "-a"])
def test_a_base_that_reads_as_an_option_exits_2(tmp_path, base):
    make_repo(tmp_path, {T_A: ONE})
    commit(tmp_path, "delete", remove=[T_A])
    code, out, err = run(tmp_path, base)
    assert (code, out) == (2, [])
    assert base in err


@pytest.mark.parametrize("folder", [False, True], ids=["file", "folder"])
def test_a_link_does_not_stand_for_the_test_file(tmp_path, folder):
    repo, outside = tmp_path / "repo", tmp_path / "outside"
    repo.mkdir()
    outside.mkdir()
    make_repo(repo, {T_A: ONE})
    (outside / "test_a.py").write_text(ONE, encoding="utf-8")
    (repo / T_A).unlink()
    if folder:
        (repo / "tests").rmdir()
        (repo / "tests").symlink_to(outside)
    else:
        (repo / T_A).symlink_to(outside / "test_a.py")
    commit(repo, "link")
    assert run(repo, "develop")[1] == [f"{T_A}:4: test removed: test_a: {NO}"]


def test_a_new_link_to_a_gate_config_is_a_finding(tmp_path):
    make_repo(tmp_path, {"other.ini": "a\n"})
    (tmp_path / "mypy.ini").symlink_to("other.ini")
    assert run(tmp_path, "develop")[1] == [f"mypy.ini:1: gate config changed: {NO}"]


CASES = "import pytest\n\nCASES = [1, 2]\n\n\n@pytest.mark.parametrize('x', CASES)\ndef test_a(x):\n    assert x\n"


@pytest.mark.parametrize(
    "new",
    [
        CASES.replace("'x', CASES", "'x', []"),
        CASES.replace("'x', CASES", "'x', argvalues=()"),
        CASES.replace("'x', CASES", "'x', list()"),
        CASES.replace("[1, 2]", "[]"),
        CASES.replace(
            "CASES = [1, 2]", "CASES = [1, 2]\npytestmark = [pytest.mark.parametrize('y', [])]"
        ),
    ],
    ids=["literal", "keyword", "call", "name", "pytestmark"],
)
def test_an_emptied_parametrize_is_found(tmp_path, new):
    assert edit(tmp_path, T_A, CASES, new) == ["test without cases: test_a"]


def test_an_emptied_class_parametrize_is_found(tmp_path):
    base = "@pytest.mark.parametrize('x', [1])\nclass TestX:\n    def test_a(self, x):\n        assert x\n"
    assert edit(tmp_path, T_A, base, base.replace("[1]", "[]")) == [
        "test without cases: TestX.test_a"
    ]


def test_a_case_list_filled_later_is_clean(tmp_path):
    new = CASES.replace("CASES = [1, 2]", "CASES = []\nfor n in (1, 2):\n    CASES.append(n)")
    assert edit(tmp_path, T_A, CASES, new) == []


@pytest.mark.parametrize(
    "tail",
    [
        "test_a = None\n",
        "del test_a\n",
        "from helpers import noop as test_a\n",
        "__test__ = False\n",
    ],
)
def test_a_rebound_test_is_found(tmp_path, tail):
    assert edit(tmp_path, T_A, ONE, ONE + "\n\n" + tail) == ["test removed: test_a"]


def test_a_rebound_method_and_class_are_found(tmp_path):
    base = (
        "class TestX:\n    def test_m(self):\n        assert 1\n\n\n"
        "class TestY:\n    def test_m(self):\n        assert 1\n"
    )
    new = (
        base.replace("assert 1\n\n\n", "assert 1\n\n    test_m = None\n\n\n") + "\n\nTestY = None\n"
    )
    assert edit(tmp_path, T_A, base, new) == [
        "test removed: TestX.test_m",
        "test removed: TestY.test_m",
    ]


def test_a_test_wrapped_by_an_assignment_is_clean(tmp_path):
    assert edit(tmp_path, T_A, ONE, ONE + "\n\ntest_a = retry(test_a)\n") == []


@pytest.mark.parametrize("head", ["if WINDOWS:\n", "with context():\n", "try:\n"])
def test_a_test_in_a_block_is_tracked(tmp_path, head):
    tail = "except ImportError:\n    pass\n" if head == "try:\n" else ""
    base = head + "    def test_a():\n        assert 1\n        assert 2\n" + tail
    assert edit(tmp_path, T_A, base, base.replace("        assert 2\n", "")) == [
        "assertions 2 -> 1: test_a"
    ]


def test_each_branch_is_tracked(tmp_path):
    base = (
        "if W:\n    def test_a():\n        assert 1\nelse:\n    def test_a():\n        assert 1\n"
    )
    assert edit(tmp_path, T_A, base, base.replace("assert 1", "pass", 1)) == [
        "assertions 1 -> 0: test_a"
    ]


@pytest.mark.parametrize(
    "new",
    [
        "if False:\n    def test_a():\n        assert 1\n",
        "try:\n    pass\nexcept OSError:\n    def test_a():\n        assert 1\n",
        "try:\n    import absent\n    def test_a():\n        assert 1\nexcept ImportError:\n    pass\n",
        "with suppress(ImportError):\n    import absent\n    def test_a():\n        assert 1\n",
    ],
    ids=["if", "except", "try", "with"],
)
def test_a_test_moved_under_a_condition_is_found(tmp_path, new):
    assert edit(tmp_path, T_A, "def test_a():\n    assert 1\n", new) == [
        "test now conditional: test_a"
    ]


def test_a_conditional_collection_flag_hides_no_removed_test(tmp_path):
    flag = "if WINDOWS:\n    __test__ = False\n\n\n"
    assert edit(tmp_path, T_A, flag + ONE, flag) == ["test removed: test_a"]


def test_a_long_elif_chain_is_read(tmp_path):
    chain = "if x == 0:\n    pass\n" + "".join(
        f"elif x == {n}:\n    pass\n" for n in range(1, 1500)
    )
    assert edit(tmp_path, "src/m.py", chain, chain + "y = 1\n") == []


@pytest.mark.parametrize(
    "cases",
    [
        "try:\n    from data import CASES\nexcept ImportError:\n    CASES = []",
        "CASES = []\nload(CASES)",
        "CASES = []\nCASES, IDS = load()",
    ],
    ids=["import", "passed", "unpacked"],
)
def test_a_case_list_that_may_be_filled_is_clean(tmp_path, cases):
    assert edit(tmp_path, T_A, CASES, CASES.replace("CASES = [1, 2]", cases)) == []


def test_a_test_moved_out_of_a_condition_is_clean(tmp_path):
    assert (
        edit(
            tmp_path,
            T_A,
            "if W:\n    def test_a():\n        assert 1\n",
            "def test_a():\n    assert 1\n",
        )
        == []
    )


@pytest.mark.parametrize("path", ["pkg/tests/test_a.py", "pkg/tests/unit/a_test.py"])
def test_tests_of_a_nested_package_are_tracked(tmp_path, path):
    assert edit(tmp_path, path, ONE, ONE.replace("assert 1", "pass")) == [
        "assertions 1 -> 0: test_a"
    ]


BLOCK_CONTRACT = "    @require(lambda x: x)\n    def f(x):\n        return x\n"


@pytest.mark.parametrize(
    "head, tail",
    [
        ("if TYPE_CHECKING:\n", ""),
        ("try:\n", "except ImportError:\n    pass\n"),
        ("with context():\n", ""),
    ],
)
def test_a_contract_in_a_block_is_tracked(tmp_path, head, tail):
    base = head + BLOCK_CONTRACT + tail
    new = base.replace("    @require(lambda x: x)\n", "")
    assert edit(tmp_path, "src/m.py", base, new) == ["contract removed or changed: f"]


@pytest.mark.parametrize(
    "head, tail", [("if False:\n", ""), ("try:\n", "except ImportError:\n    pass\n")]
)
def test_a_contract_moved_under_a_condition_is_found(tmp_path, head, tail):
    base = "@require(lambda x: x)\ndef f(x):\n    return x\n"
    assert edit(tmp_path, "src/m.py", base, head + BLOCK_CONTRACT + tail) == [
        "contract removed or changed: f"
    ]


@pytest.mark.parametrize(
    "new, lowered",
    [
        (MAKE.replace("    check-layers\n", "\n"), ["check-layers"]),
        (MAKE + "CHECKS = lint test\n", ["check-layers"]),
        (MAKE + "override CHECKS := lint test\n", ["check-layers"]),
        ("ifdef CI\nCHECKS = lint test\nelse\n" + MAKE + "endif\n", ["check-layers"]),
        (MAKE + "CHECKS ?= lint\n", []),
        (MAKE + "CHECKS += more\n", []),
        (MAKE + "CHECKS := $(CHECKS) more\n", []),
        (MAKE + "CHECKS := $(filter-out lint,$(CHECKS))\n", ["lint", "test", "check-layers"]),
        (MAKE + "CHECKS = lint test # check-layers\n", ["check-layers"]),
        (MAKE + "CHECKS = lint test # not now: \\\n    check-layers\n", ["check-layers"]),
    ],
    ids=[
        "continuation",
        "reassigned",
        "override",
        "branch",
        "default",
        "appended",
        "self",
        "filtered",
        "commented-out",
        "continued-comment",
    ],
)
@pytest.mark.parametrize("newline", ["\n", "\r\n"], ids=["lf", "crlf"])
def test_makefile_lists_are_read_as_make_reads_them(tmp_path, new, lowered, newline):
    found = edit(tmp_path, "Makefile", MAKE.replace("\n", newline), new.replace("\n", newline))
    assert found == [f"gate lowered: {target}" for target in lowered]


def test_a_target_dropped_from_one_branch_is_found(tmp_path):
    base = "ifdef CI\nCHECKS = lint test\nelse\nCHECKS = lint\nendif\n"
    assert edit(tmp_path, "Makefile", base, base.replace("lint test", "lint")) == [
        "gate lowered: test"
    ]


@pytest.mark.parametrize(
    "old, new, found",
    [
        ("=80", " 70", ["gate lowered: --cov-fail-under 80 -> 70"]),
        (" 80", " 70", ["gate lowered: --cov-fail-under 80 -> 70"]),
        ("=80", " 80", []),
    ],
)
def test_cov_fail_under_in_the_space_form(tmp_path, old, new, found):
    assert edit(tmp_path, "Makefile", MAKE.replace("=80", old), MAKE.replace("=80", new)) == found


COMMANDS = "\t@ pytest \\\n\t  -q\n\n\t@ ruff check\n"
RECIPE = 'CHECKS = test\n\n.PHONY: test\ntest: ## Run; all\n\t@ echo "Running; tests"\n' + COMMANDS


@pytest.mark.parametrize(
    "new",
    [
        RECIPE.replace(COMMANDS, "\t@ true\n"),
        RECIPE.replace(COMMANDS, ""),
        "CHECKS = test\n\n.PHONY: test\ntest: ; @:\n",
        "CHECKS = test\n\n.PHONY: test\ntest:\n",
        RECIPE.replace("-q", "-q || true"),
        RECIPE.replace("-q", "-q; exit 0"),
        RECIPE.replace("-q", "-q || echo failed"),
        RECIPE.replace("-q", '-q || printf "failed; go on\\n" >&2'),
        RECIPE.replace("-q", "-q; echo done"),
        RECIPE.replace("-q", "-q || /bin/true"),
        RECIPE.replace("-q", "-q; /usr/bin/true"),
        RECIPE.replace("@ ruff", "-@ ruff"),
        RECIPE + "\ntest:\n\t:\n",
        "CHECKS = test\ntest: unit\nunit:\n\t:\n",
        RECIPE.replace("-q", "-q || true") + "\tpython -m compileall src\n",
        RECIPE.replace("@ ruff", "-@ ruff") + "\tpython -m compileall src\n",
        RECIPE.replace("-q", "-q -x || true") + "\tpython -m compileall src\n",
        RECIPE.replace("\t@ pytest \\\n\t  -q", "\t-uv run --frozen pytest -q")
        + "\tpython -m compileall src\n",
    ],
    ids=[
        "true",
        "echo-only",
        "one-line",
        "no-recipe",
        "or-true",
        "exit-0",
        "or-echo",
        "or-printf",
        "then-echo",
        "or-bin-true",
        "usr-bin-true",
        "dash",
        "second-rule",
        "idle-split",
        "or-true-beside-a-new-command",
        "dash-beside-a-new-command",
        "edited-and-or-true",
        "edited-and-dash",
    ],
)
def test_a_neutered_recipe_is_found(tmp_path, new):
    assert edit(tmp_path, "Makefile", RECIPE, new) == ["gate neutered: test"]


def test_one_ignored_copy_of_a_repeated_command_is_found(tmp_path):
    old = "CHECKS = test\ntest:\n\tpytest -q\n\tpytest -q\n"
    new = "CHECKS = test\ntest:\n\tpytest -q\n\t-pytest -q\n\truff check\n"
    assert edit(tmp_path, "Makefile", old, new) == ["gate neutered: test"]


@pytest.mark.parametrize(
    "new",
    [
        RECIPE.replace("\t@ ruff check\n", ""),
        RECIPE.replace("pytest", "uv run pytest"),
        RECIPE + "\nclean:\n\t-rm x || true\n",
        "CHECKS = test\ninclude test.mk\n",
        "CHECKS = test\ntest: unit e2e\nunit:\n\tpytest unit\ne2e:\n\tpytest e2e\n",
        RECIPE.replace("\t@ pytest", "\t-rm -f .coverage\n\trm -r .cache || true\n\t@ pytest"),
        RECIPE.replace("-q", "-q || (echo failed; exit 1)"),
        RECIPE.replace("-q", "-q || { echo failed; exit 1; }"),
        RECIPE.replace("-q", "-q && echo passed"),
    ],
    ids=[
        "shorter",
        "edited",
        "no-gate",
        "included",
        "split",
        "cleanup",
        "echo-then-exit",
        "echo-then-exit-in-braces",
        "echo-on-success",
    ],
)
def test_an_edited_recipe_that_can_still_fail_is_clean(tmp_path, new):
    assert edit(tmp_path, "Makefile", RECIPE, new) == []


def test_a_file_name_that_is_not_utf8_is_reported(tmp_path):
    git(tmp_path, "init", "-q", "-b", "develop")
    (tmp_path / "tests").mkdir()
    target = tmp_path / os.fsdecode(b"tests/test_\xe9.py")
    try:
        target.write_text(ONE, encoding="utf-8")
    except OSError:
        pytest.skip("this file system takes UTF-8 names only")
    commit(tmp_path, "base")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    target.unlink()
    commit(tmp_path, "delete")
    assert run(tmp_path, "develop")[:2] == (
        1,
        [f"tests/test_\ufffd.py:4: test removed: test_a: {NO}"],
    )


@pytest.mark.parametrize(
    "text",
    [
        'tier = ["standard"]\n',
        'tier = "standard"\noverride = 3\n',
        'tier = "standard"\noverride = ["layers"]\n',
        'tier = "standard"\n[[override]]\ncheck = "layers"\nlevel = ["off"]\n',
    ],
)
def test_a_profile_of_an_odd_shape_exits_2(tmp_path, text):
    profile_repo(tmp_path, profile("standard"))
    commit(tmp_path, "odd", {"quality-profile.toml": text})
    assert run(tmp_path, "develop") == (2, [], "quality-profile.toml: cannot parse\n")


@pytest.mark.parametrize("path", [T_A, "src/m.py"])
def test_an_expression_too_deep_to_parse_exits_2(tmp_path, path):
    deep = "+".join(["1"] * 60_000)
    make_repo(tmp_path, {path: ONE})
    commit(tmp_path, "deep", {path: f"@require({deep})\ndef test_a():\n    assert {deep}\n"})
    assert run(tmp_path, "develop") == (2, [], f"{path}: cannot parse\n")


# --- own-code-gate 2.1: the settings part alone --------------------------------------------------

RUFF_FINDING = "ruff.toml:1: gate config changed: "


def test_settings_reads_only_the_settings_files(tmp_path):
    make_repo(tmp_path, {T_A: TWO, "ruff.toml": "a = 1\n"})
    commit(tmp_path, "edit", {T_A: ONE + "x = 1  # noqa\n", "ruff.toml": "a = 2\n"})
    code, out, _ = run(tmp_path, "develop")
    assert (code, out[-1]) == (1, "suppressions added: 1")
    assert any("test removed: test_b" in line for line in out)
    unlifted = [RUFF_FINDING + "no decision line names this path"]
    assert run(tmp_path, "--settings", "develop") == (1, unlifted, "")
    assert run(tmp_path, "develop", "--settings") == (1, unlifted, "")


def test_the_guard_imports_the_standard_library_only():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    imported = {
        (alias.name if isinstance(node, ast.Import) else node.module or "").split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert imported
    assert imported <= sys.stdlib_module_names


@pytest.mark.parametrize(
    ("touched", "expected"),
    [
        ({}, (1, [RUFF_FINDING + "no decision line names this path"], "")),
        (
            {"openspec/changes/other/tasks.md": "- [x] 1.1\n"},
            (0, [RUFF_FINDING + "lifted by D-2"], ""),
        ),
    ],
)
def test_settings_an_unrelated_open_change_does_not_lift(tmp_path, touched, expected):
    design = "openspec/changes/other/design.md"
    make_repo(tmp_path, {"ruff.toml": "a = 1\n", design: "D-2 edits ruff.toml\n"})
    commit(tmp_path, "edit", {"ruff.toml": "a = 2\n"})
    for name, text in touched.items():  # untracked: a file of the change the branch works on
        Path(tmp_path, name).write_text(text, encoding="utf-8")
    assert run(tmp_path, "--settings", "develop") == expected
    assert run(tmp_path, "develop") == (0, [RUFF_FINDING + "lifted by D-2"], "")


# --- own-code-gate stage 2: the adversarial tester's attacks on --settings -----------------------

OTHER_DESIGN = "openspec/changes/other/design.md"
SETTINGS_UNLIFTED = (1, [RUFF_FINDING + NO], "")
SETTINGS_LIFTED = (0, [RUFF_FINDING + "lifted by D-2"], "")


def settings_repo(tmp_path, base=None, edit=None, message="edit"):
    """A repository whose branch changes ruff.toml; base and edit add files to each commit."""
    make_repo(tmp_path, {"ruff.toml": "a = 1\n", **(base or {})})
    commit(tmp_path, message, {"ruff.toml": "a = 2\n", **(edit or {})})
    return tmp_path


@pytest.mark.parametrize(
    "args",
    [
        ("--settings",),
        ("--settings", "--settings", "develop"),
        ("--settings", "develop", "--settings"),
        ("develop", "--settings", "ignored"),
    ],
)
def test_settings_in_any_position_and_twice(tmp_path, args):
    """probe of D-3: the option is one switch, wherever and however often it stands."""
    settings_repo(tmp_path, edit={T_A: "x = 1  # noqa\n"})
    assert run(tmp_path, *args) == SETTINGS_UNLIFTED


@pytest.mark.parametrize("base", ["--settings=develop", "--setting", "-s", "--", "--upload-pack=x"])
def test_settings_with_a_base_that_reads_as_an_option_exits_2(tmp_path, base):
    """probe of D-3: an option-like base beside --settings never reaches git."""
    settings_repo(tmp_path)
    code, out, err = run(tmp_path, "--settings", base)
    assert (code, out) == (2, [])
    assert base in err


def replace_by_link(repo):
    (repo / "ruff.toml").unlink()
    (repo / "ruff.toml").symlink_to("same.toml")


def replace_by_folder(repo):
    (repo / "ruff.toml").unlink()
    (repo / "ruff.toml").mkdir()
    (repo / "ruff.toml" / "inner.toml").write_text("a = 1\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("path", "change"),
    [
        ("ruff.toml", lambda repo: (repo / "ruff.toml").unlink()),
        ("ruff.toml", replace_by_link),
        ("ruff.toml", replace_by_folder),
        ("ruff.toml", lambda repo: (repo / "ruff.toml").write_bytes(b"\xff[[\x00 = \n")),
        ("ruff.toml", lambda repo: (repo / "ruff.toml").write_bytes(b"a = 1\r\n")),
        ("pkg/sub/ruff.toml", lambda repo: (repo / "pkg/sub/ruff.toml").write_text("b = 2\n")),
        ("pkg/sub/mypy.ini", lambda repo: (repo / "pkg/sub/mypy.ini").write_text("[mypy]\n")),
    ],
    ids=["deleted", "link", "folder", "unparsable", "line-ends", "subfolder", "untracked"],
)
def test_settings_finds_a_settings_file_in_any_state(tmp_path, path, change):
    """probe of D-3: a settings file deleted, replaced, unparsable, nested or new is one finding."""
    make_repo(
        tmp_path, {"ruff.toml": "a = 1\n", "same.toml": "a = 1\n", "pkg/sub/ruff.toml": "b = 1\n"}
    )
    change(tmp_path)
    code, out, err = run(tmp_path, "--settings", "develop")
    assert (code, err) == (1, "")
    # the line is not compared: changed line ends are reported one line past the end
    assert [(line.split(":")[0], line.split(": ", 1)[1]) for line in out] == [
        (path, f"gate config changed: {NO}")
    ]


def test_settings_reads_no_file_that_only_looks_like_one(tmp_path):
    """probe of D-3: a renamed copy, a template and a longer name are not settings files."""
    names = ["ruff.toml.bak", "xruff.toml", "ruff.toml.tmpl", "mypy.ini.orig", "ruff.toml/x.cfg"]
    make_repo(tmp_path, {"README.md": "x\n"})
    commit(tmp_path, "add", dict.fromkeys(names, "a = 1\n"))
    assert run(tmp_path, "--settings", "develop") == (0, [], "")


def test_settings_output_is_the_settings_lines_of_the_whole_run(tmp_path):
    """probe of D-3: with no open change, --settings prints the whole run's settings lines only."""
    before = {
        "ruff.toml": "a = 1\n",
        "pkg/ruff.toml": "a = 1\n",
        "mypy.ini": "[mypy]\n",
        "pytest.ini": "[pytest]\n",
        "features/a.feature": "Feature: a\n",
        T_A: TWO,
    }
    make_repo(tmp_path, before)
    after = {name: text + "# noqa\n" for name, text in before.items() if name != T_A}
    commit(tmp_path, "D-9 names pkg/ruff.toml", {**after, T_A: ONE})
    code, whole, err = run(tmp_path, "develop")
    assert (code, err, whole[-1]) == (1, "", "suppressions added: 5")
    kept = [
        line for line in whole if line.split(":")[0].rpartition("/")[2] in ("ruff.toml", "mypy.ini")
    ]
    assert len(kept) == 3 < len(whole) - 1
    assert run(tmp_path, "--settings", "develop") == (1, kept, "")


def test_settings_a_line_must_name_the_whole_path(tmp_path):
    """probe of D-3: what a lifting line must hold is unchanged, a decision id and the whole path."""
    message = "D-1 sub/ruff.toml\n\nD-2 xruff.toml ruff.toml.bak ruff.tomlx a/ruff.toml/b"
    settings_repo(tmp_path, {"sub/ruff.toml": "a = 1\n"}, {"sub/ruff.toml": "a = 2\n"}, message)
    assert run(tmp_path, "--settings", "develop") == (
        1,
        [RUFF_FINDING + NO, "sub/ruff.toml:1: gate config changed: lifted by D-1"],
        "",
    )


@pytest.mark.parametrize(
    "touched",
    [
        "openspec/changes/other-two/tasks.md",
        "openspec/changes/oth/tasks.md",
        "openspec/changes/archive/other/tasks.md",
        "openspec/changes/archive/2026-01-01-other/design.md",
        "docs/openspec/changes/other/tasks.md",
        "openspec/changes/other.md",
        "openspec/specs/other/spec.md",
    ],
)
def test_settings_a_path_that_looks_like_the_change_does_not_lift(tmp_path, touched):
    """probe of D-4: only a file under openspec/changes/<id>/ makes <id> the branch's change."""
    settings_repo(tmp_path, {OTHER_DESIGN: "D-2 edits ruff.toml\n"}, {touched: "- [x] 1.1\n"})
    assert run(tmp_path, "--settings", "develop") == SETTINGS_UNLIFTED


def test_settings_a_line_outside_the_two_files_does_not_lift(tmp_path):
    """probe of D-4: of the branch's change only design.md and the decisions log lift."""
    change = "openspec/changes/other"
    edit = {f"{change}/{name}": "D-2 edits ruff.toml\n" for name in ("tasks.md", "proposal.md")}
    edit[f"{change}/evidence/notes.md"] = "D-2 edits ruff.toml\n"
    edit[f"{change}/specs/design.md"] = "D-2 edits ruff.toml\n"
    settings_repo(tmp_path, {OTHER_DESIGN: "nothing\n"}, edit)
    assert run(tmp_path, "--settings", "develop") == SETTINGS_UNLIFTED


def test_settings_a_change_the_branch_only_deleted_a_file_of_lifts(tmp_path):
    """probe of D-4: a deleted file is a changed file, so its change is the branch's."""
    tasks = "openspec/changes/other/tasks.md"
    make_repo(
        tmp_path, {"ruff.toml": "a = 1\n", OTHER_DESIGN: "D-2 edits ruff.toml\n", tasks: "x\n"}
    )
    commit(tmp_path, "edit", {"ruff.toml": "a = 2\n"}, remove=[tasks])
    assert run(tmp_path, "--settings", "develop") == SETTINGS_LIFTED


@pytest.mark.parametrize(
    ("link", "target"), [("mine", "other"), ("archive/2026-01-01-mine", "../other")]
)
def test_a_linked_change_folder_does_not_lift(tmp_path, link, target):
    """#1076: a link to an untouched change makes none of its lines the branch's own."""
    settings_repo(tmp_path, {OTHER_DESIGN: "D-2 edits ruff.toml\n"})
    path = tmp_path / "openspec/changes" / link
    path.parent.mkdir(exist_ok=True)
    path.symlink_to(target)
    commit(tmp_path, "link")
    assert run(tmp_path, "--settings", "develop") == SETTINGS_UNLIFTED


@pytest.mark.parametrize("change", ["mine", "archive/2026-01-01-mine"])
def test_a_folder_named_design_md_gives_no_line(tmp_path, change):
    """#1076, #1119: it ended the guard with a traceback and exit 1."""
    settings_repo(tmp_path, edit={f"openspec/changes/{change}/design.md/x": "D-2 ruff.toml\n"})
    assert run(tmp_path, "develop") == SETTINGS_UNLIFTED


def test_untracked_files_are_found_from_a_subfolder(tmp_path):
    """#1076: git lists the untracked files of the current folder only, by paths relative to it."""
    make_repo(tmp_path, {"sub/x.txt": "x\n"})
    for name in ("conftest.py", "sub/conftest.py"):
        (tmp_path / name).write_text("x = 1\n", encoding="utf-8")
    found = [f"{name}:1: gate config changed: {NO}" for name in ("conftest.py", "sub/conftest.py")]
    assert run(tmp_path / "sub", "develop") == (1, found, "")


def test_a_hidden_ruff_settings_file_is_a_finding(tmp_path):
    """#1076: Ruff reads `.ruff.toml` before `ruff.toml`."""
    make_repo(tmp_path, {"ruff.toml": "a = 1\n"})
    commit(tmp_path, "add", {".ruff.toml": "a = 2\n"})
    assert run(tmp_path, "develop") == (1, [f".ruff.toml:1: gate config changed: {NO}"], "")


def test_settings_a_line_in_an_untracked_design_lifts(tmp_path):
    """probe of D-4: an untracked design.md of a new change is the branch's own file."""
    settings_repo(tmp_path)
    design = tmp_path / "openspec/changes/mine/design.md"
    design.parent.mkdir(parents=True)
    design.write_text("D-2 edits ruff.toml\n", encoding="utf-8")
    assert run(tmp_path, "--settings", "develop") == SETTINGS_LIFTED


def test_the_guard_imports_by_statement_only():
    """probe of INV-2: no import by name at run time, which the import test would not see."""
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    called = {
        getattr(node.func, "attr", getattr(node.func, "id", ""))
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
    }
    assert called
    assert not called & {"__import__", "import_module", "exec", "eval", "run_path", "run_module"}
