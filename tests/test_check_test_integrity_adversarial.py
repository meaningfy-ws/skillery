"""check_test_integrity.py (the template): hard inputs beside the lines that stage 7 of own-code-shipped-scripts edited.

Every expected value here was taken from the script as it stood before that stage (commit b9ec2375),
run on the same input: the cleaned script must answer as that one did (INV-1), from the same path
and with the same command line (INV-3). That it imports the standard library only (INV-2) is proved
by `test_the_guard_imports_the_standard_library_only` in `test_check_test_integrity.py`.
"""

import ast
import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parent.parent
SHIPPED = "skills/project-setup/assets/templates/quality/check_test_integrity.py"
SCRIPT = ROOT / SHIPPED
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
T = "architecture/modules/architecture/examples"
DRIVERS = f"{T}/drivers.csv"
DECISIONS = f"{T}/decisions.csv"
HEADER = "id,title,status,realised_by,read_by,read_on\n"
NO = "no decision line names this path"
TWO = "def test_a():\n    assert 1\n    assert 2\n"
ONE = "def test_a():\n    assert 1\n"
RUFF = f"ruff.toml:1: gate config changed: {NO}\n"
FEWER = f"tests/test_a.py:1: assertions 2 -> 1: test_a: {NO}\n"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_test_integrity", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run([*GIT, *args], cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout


def commit(cwd: Path, message: str, files: dict[str, str]) -> None:
    for name, text in files.items():
        target = cwd / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", message)


def branch(cwd: Path, files: dict[str, str], edits: dict[str, str]) -> None:
    """A repository with the files committed on develop and the edits committed on branch feature."""
    git(cwd, "init", "-q", "-b", "develop")
    commit(cwd, "base", files)
    git(cwd, "checkout", "-q", "-b", "feature")
    commit(cwd, "edit", edits)


def run(cwd: Path, *args: str) -> tuple[int, str, str]:
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True, check=False
    )
    return done.returncode, done.stdout, done.stderr


def tree(cwd: Path) -> tuple[list[tuple[str, bytes]], str]:
    """Every file outside .git with its bytes, and what git says of the working tree."""
    files = [
        (path.relative_to(cwd).as_posix(), path.read_bytes())
        for path in sorted(cwd.rglob("*"))
        if path.is_file() and path.relative_to(cwd).parts[0] != ".git"
    ]
    return files, git(cwd, "status", "--porcelain")


# --- INV-3: the path, the name and the command line -----------------------------------------------


def test_the_guard_keeps_its_path_its_name_and_its_usage_line() -> None:
    usage = "python3 scripts/quality/check_test_integrity.py [--settings] [BASE]"

    assert SCRIPT.is_file()
    assert usage in (ast.get_docstring(ast.parse(SCRIPT.read_text(encoding="utf-8"))) or "")
    assert '"scripts/quality/check_test_integrity.py"' in (
        ROOT / "quality/setup-manifest.json"
    ).read_text(encoding="utf-8")


# --- INV-1 and INV-3: the arguments, and the refs handed to git -----------------------------------


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ([], (1, RUFF + FEWER, "")),
        (["--settings"], (1, RUFF, "")),
        (["--settings", "--settings"], (1, RUFF, "")),
        (["develop", "--settings"], (1, RUFF, "")),
        (["develop", "nosuchref"], (1, RUFF + FEWER, "")),
        (["develop^{/base}"], (1, RUFF + FEWER, "")),
        (["@{-1}"], (1, RUFF + FEWER, "")),
        (["HEAD"], (0, "", "")),
        (["--settings=1"], (2, "", "the base --settings=1 is an option, not a branch or commit")),
        (["--Settings"], (2, "", "the base --Settings is an option, not a branch or commit")),
        (["-settings"], (2, "", "the base -settings is an option, not a branch or commit")),
        (
            ["--settings ", "develop"],
            (2, "", "the base --settings  is an option, not a branch or commit"),
        ),
        (["--", "develop"], (2, "", "the base -- is an option, not a branch or commit")),
        (["--help"], (2, "", "the base --help is an option, not a branch or commit")),
        (
            ["--settings", "--upload-pack=x"],
            (2, "", "the base --upload-pack=x is an option, not a branch or commit"),
        ),
        ([""], (2, "", "no merge base of HEAD and ")),
        (["develop..HEAD"], (2, "", "no merge base of HEAD and develop..HEAD")),
        (["develop:ruff.toml"], (2, "", "no merge base of HEAD and develop:ruff.toml")),
        (["../develop"], (2, "", "no merge base of HEAD and ../develop")),
        (["develop\n"], (2, "", "no merge base of HEAD and develop\n")),
        (["nosuchref", "develop"], (2, "", "no merge base of HEAD and nosuchref")),
    ],
    ids=repr,
)
def test_an_argument_list_gives_the_exit_code_and_output_of_the_base_and_writes_no_file(
    tmp_path: Path, args: list[str], expected: tuple[int, str, str]
) -> None:
    branch(
        tmp_path,
        {"ruff.toml": "a = 1\n", "tests/test_a.py": TWO},
        {"ruff.toml": "a = 2\n", "tests/test_a.py": ONE},
    )
    before = tree(tmp_path)
    code, out, err = expected

    assert run(tmp_path, *args) == (code, out, f"cannot read: {err}\n" if err else "")
    assert tree(tmp_path) == before


# --- security: a settings change beside the depth of an open change's files -----------------------


@pytest.mark.parametrize(
    ("touched", "expected"),
    [
        (
            "openspec/changes/other/evidence/x.md",
            (0, "ruff.toml:1: gate config changed: lifted by D-2\n", ""),
        ),
        ("openspec/changes/README.md", (1, RUFF, "")),
        ("openspec/other/tasks.md", (1, RUFF, "")),
        ("openspec/changes/another/tasks.md", (1, RUFF, "")),
    ],
    ids=["deeper", "beside-the-changes", "outside-changes", "another-change"],
)
def test_a_settings_change_lifts_only_by_an_open_change_the_branch_touched_inside(
    tmp_path: Path, touched: str, expected: tuple[int, str, str]
) -> None:
    design = "openspec/changes/other/design.md"
    branch(
        tmp_path,
        {"ruff.toml": "a = 1\n", design: "D-2 edits ruff.toml\n"},
        {"ruff.toml": "a = 2\n", touched: "x\n"},
    )

    assert run(tmp_path, "--settings", "develop") == expected


# --- security: odd names from `git diff` ----------------------------------------------------------


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (
            ["develop"],
            f"--settings/ruff.toml:1: gate config changed: {NO}\n"
            f"-x.feature:1: scenario or spec changed: {NO}\n"
            f"a b/c\nd.feature:1: scenario or spec changed: {NO}\n"
            f"tests/--settings/test_a.py:1: assertions 2 -> 1: test_a: {NO}\n",
        ),
        (["--settings", "develop"], f"--settings/ruff.toml:1: gate config changed: {NO}\n"),
    ],
    ids=["all", "settings"],
)
def test_a_changed_file_whose_name_reads_as_an_option_is_still_found(
    tmp_path: Path, args: list[str], expected: str
) -> None:
    names = ["-x.feature", "a b/c\nd.feature"]
    branch(
        tmp_path,
        {
            **dict.fromkeys(names, "Feature: x\n"),
            "--settings/ruff.toml": "a = 1\n",
            "tests/--settings/test_a.py": TWO,
        },
        {
            **dict.fromkeys(names, "Feature: y\n"),
            "--settings/ruff.toml": "a = 2\n",
            "tests/--settings/test_a.py": ONE,
        },
    )

    assert run(tmp_path, *args) == (1, expected, "")


# --- security: no failure prints a class name -----------------------------------------------------

REGISTRY = "ruff\tmake\tlint\tenforced\tenforced\tenforced\tRuff\n"
STANDARD = 'tier = "standard"\n'
TIERS = "scripts/quality/assurance-tiers.tsv"
PROFILE = "quality-profile.toml"
DEEP = "x = " + "(" * 3000 + ")" * 3000 + "\n"


@pytest.mark.parametrize(
    ("files", "edits", "message"),
    [
        ({PROFILE: STANDARD, TIERS: REGISTRY}, {PROFILE: "tier = \n"}, f"{PROFILE}: cannot parse"),
        ({PROFILE: STANDARD}, {PROFILE: 'tier = "script"\n'}, f"MISSING: {TIERS}"),
        (
            {DRIVERS: HEADER + "DR-1,One,present,,M,2026-12-21\n"},
            {DRIVERS: HEADER + 'DR-1,"One\n'},
            f"{DRIVERS}: cannot parse",
        ),
        (
            {"tests/test_a.py": ONE},
            {"tests/test_a.py": "def (:\n"},
            "tests/test_a.py:1: cannot parse",
        ),
        ({"src/m.py": "x = 1\n"}, {"src/m.py": "x = (\n"}, "src/m.py:1: cannot parse"),
        ({"tests/test_a.py": ONE}, {"tests/test_a.py": DEEP}, "tests/test_a.py:1: cannot parse"),
    ],
    ids=["profile", "registry", "table", "test-file", "source-file", "too-deep"],
)
def test_what_cannot_be_read_exits_2_with_its_message_alone(
    tmp_path: Path, files: dict[str, str], edits: dict[str, str], message: str
) -> None:
    branch(tmp_path, files, edits)

    assert run(tmp_path, "develop") == (2, "", f"{message}\n")


@pytest.mark.parametrize("name", ["Unreadable", "UnreadableError"])
def test_main_catches_the_error_under_its_old_name_and_its_new_one(
    name: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    module = load()

    def read(_base: str, _settings: bool) -> None:
        raise getattr(module, name)("cannot read: it")

    monkeypatch.setattr(module, "read", read)

    assert module.Unreadable is module.UnreadableError
    assert module.main(["develop"]) == 2
    assert capsys.readouterr() == ("", "cannot read: it\n")


# --- the four `zip` calls: the shorter side ends the pairing --------------------------------------


@settings(deadline=None)
@given(
    old=st.none() | st.lists(st.sampled_from(["a", "b", ""]), max_size=5),
    new=st.lists(st.sampled_from(["a", "b", ""]), max_size=5),
)
def test_the_first_difference_of_two_texts_of_any_two_lengths(
    old: list[str] | None, new: list[str]
) -> None:
    """INV-1 at `first_difference`: the first line that differs, else the line after the shorter text."""
    before = old or []
    shared = min(len(before), len(new))
    expected = next((n + 1 for n in range(shared) if before[n] != new[n]), shared + 1)
    texts = (
        (None if old is None else "".join(f"{line}\n" for line in old)),
        "".join(f"{line}\n" for line in new),
    )

    assert load().first_difference(*texts) == expected


@pytest.mark.parametrize(
    ("text", "rows"),
    [
        ("id,status\nA\n", [(2, {"id": "A"})]),
        ("id,status\nA,present,extra\n", [(2, {"id": "A", "status": "present"})]),
        ("id,status,id\nA,present,B\n", [(2, {"id": "B", "status": "present"})]),
        ("id,status\n\nA,present\n", [(3, {"id": "A", "status": "present"})]),
    ],
    ids=["short-row", "long-row", "column-twice", "empty-line"],
)
def test_a_table_row_of_another_length_than_its_header(
    text: str, rows: list[tuple[int, dict[str, str]]]
) -> None:
    header = text.splitlines()[0].split(",")

    assert load().table(text) == (header, rows)


MAKE = "CHECKS = lint test\nlint:\n\truff check\ntest:\n\tpytest\n"


@pytest.mark.parametrize(
    ("levels", "expected"),
    [
        (({}, {}), [(1, "gate lowered: lint"), (1, "gate lowered: test")]),
        (({"lint": "enforced"},), [(1, "gate lowered: test")]),
        (({"lint": "enforced", "test": "enforced"},), []),
        (
            ({"lint": "enforced", "test": "enforced"}, {}, {}),
            [(1, "gate lowered: lint"), (1, "gate lowered: test")],
        ),
        ((), []),
    ],
    ids=["two", "one", "one-all-held", "three", "none"],
)
def test_the_levels_of_the_new_makefile_pair_with_the_old_ones_up_to_the_shorter(
    levels: tuple[dict[str, str], ...],
    expected: list[tuple[int, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = load()
    real = module.gate_levels
    monkeypatch.setattr(module, "gate_levels", lambda text: real(text) if text == MAKE else levels)

    assert module.makefile_findings(MAKE, "lint:\n\truff check\ntest:\n\tpytest\n") == expected


@pytest.mark.parametrize(
    ("lifted", "expected"),
    [
        ([None, None], (1, f"a.feature:1: w: {NO}\nb.feature:2: w: {NO}\n")),
        ([None], (1, f"a.feature:1: w: {NO}\n")),
        (["D-1"], (0, "a.feature:1: w: lifted by D-1\n")),
        (
            ["D-1", "D-2", None],
            (0, "a.feature:1: w: lifted by D-1\nb.feature:2: w: lifted by D-2\n"),
        ),
        ([], (0, "")),
    ],
    ids=["two", "one", "one-lifted", "three", "none"],
)
def test_main_prints_the_findings_paired_with_their_lifts_up_to_the_shorter(
    lifted: list[str | None],
    expected: tuple[int, str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    module = load()
    found = [("a.feature", 1, "w"), ("b.feature", 2, "w")]
    monkeypatch.setattr(module, "read", lambda _base, _settings: (found, [], [], 0))
    monkeypatch.setattr(module, "lift", lambda _found, _lines, _own: lifted)

    assert (module.main(["develop"]), capsys.readouterr().out) == expected


# --- the Makefile: beside "+", "?" and "-" --------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "some", "every"),
    [
        ("CHECKS = lint\nCHECKS +?= test\n", {"lint", "test"}, set()),
        ("CHECKS = lint\nCHECKS ?+= test\n", {"lint", "test"}, set()),
        ("CHECKS = lint\nCHECKS ::= test\n", {"lint", "test"}, set()),
        ("CHECKS ?= lint\nCHECKS ?= test\n", {"lint"}, {"lint"}),
        ("CHECKS += lint\nCHECKS = test\n", {"lint", "test"}, set()),
        ("CHECKS = lint\nCHECKS = $(CHECKS) test\n", {"lint", "test"}, {"lint", "test"}),
    ],
    ids=["plus-if", "if-plus", "two-colons", "if-twice", "plus-then-set", "itself"],
)
def test_a_makefile_variable_by_a_sign_beside_the_added_and_the_conditional(
    text: str, some: set[str], every: set[str]
) -> None:
    held = load().gate_levels(text)

    assert held == (dict.fromkeys(some, "enforced"), dict.fromkeys(every, "enforced"))


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("\t-pytest", (1, [], ["pytest"])),
        ("\t@-pytest", (1, [], ["pytest"])),
        ("\t- -pytest", (1, [], ["pytest"])),
        ("\t+pytest", (0, ["pytest"], [])),
        ("\tpytest -x", (0, ["pytest -x"], [])),
        ("\t'-' pytest", (0, ["_ pytest"], [])),
        ("\ta-b", (0, ["a-b"], [])),
    ],
    ids=["dash", "at-dash", "dash-twice", "plus", "option", "quoted-dash", "dash-inside"],
)
def test_a_recipe_line_by_the_dash_in_its_prefix_only(
    line: str, expected: tuple[int, list[str], list[str]]
) -> None:
    assert load().failing([[line]]) == expected


@pytest.mark.parametrize(
    ("new", "expected"),
    [
        (MAKE.replace("lint test", "lint\nCHECKS ?= test"), [(1, "gate lowered: test")]),
        (MAKE.replace("lint test", "lint\nCHECKS := lint test"), [(1, "gate lowered: test")]),
        (MAKE.replace("lint test", "lint\nCHECKS += test"), []),
        (MAKE.replace("CHECKS =", "CHECKS ?="), []),
        (MAKE.replace("\tpytest", "\t-pytest"), [(4, "gate neutered: test")]),
        (MAKE.replace("\tpytest", "\t@-pytest"), [(4, "gate neutered: test")]),
        (MAKE.replace("\tpytest", "\tpytest || true"), [(4, "gate neutered: test")]),
        (MAKE.replace("\tpytest", "\t+pytest"), []),
        (MAKE.replace("\tpytest", "\tpytest -x"), []),
    ],
    ids=[
        "if-unset-drops",
        "set-again",
        "added",
        "all-if-unset",
        "dash",
        "at-dash",
        "or-true",
        "plus",
        "option",
    ],
)
def test_a_makefile_edit_beside_the_signs_cannot_weaken_a_gate_unseen(
    new: str, expected: list[tuple[int, str]]
) -> None:
    module = load()

    assert module.makefile_findings(MAKE, new) == expected
    assert module.findings("Makefile", MAKE, new) == expected


# --- paths: beside "specs", "archive", "Makefile" and "tests", and with ".." ----------------------


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("openspec/changes/x/Specs/s.md", False),
        ("openspec/changes/x/spec/s.md", False),
        ("openspec/changes/x/specs /s.md", False),
        ("openspec/changes/Archive/specs/s.md", True),
        ("openspec/changes/archived/specs/s.md", True),
        ("openspec/changes/x/specs/../design.md", True),
        ("openspec/changes/x//specs/s.md", True),
        ("./openspec/changes/x/specs/s.md", True),
        ("openspec/changes/../x/specs/s.md", False),
        ("openspec/changes/archive/../x/specs/s.md", False),
        ("openspec/changes/x/specs/", False),
        ("/openspec/changes/x/specs/s.md", False),
    ],
)
def test_a_spec_of_an_open_change_by_a_path_beside_the_names_and_the_depth(
    path: str, expected: bool
) -> None:
    assert load().open_change_spec(path) is expected


LOWERED = MAKE.replace("lint test", "lint")
FEWER_FOUND = [(1, "assertions 2 -> 1: test_a")]


@pytest.mark.parametrize(
    ("path", "old", "new", "expected"),
    [
        ("Makefile", MAKE, LOWERED, [(1, "gate lowered: test")]),
        ("makefile", MAKE, LOWERED, []),
        ("sub/Makefile", MAKE, LOWERED, []),
        ("./Makefile", MAKE, LOWERED, []),
        ("tests/test_a.py", TWO, ONE, FEWER_FOUND),
        ("x/tests/sub/test_a.py", TWO, ONE, FEWER_FOUND),
        ("tests/../x/test_a.py", TWO, ONE, FEWER_FOUND),
        ("test/test_a.py", TWO, ONE, []),
        ("Tests/test_a.py", TWO, ONE, []),
        ("tests_x/test_a.py", TWO, ONE, []),
        ("test_a.py", TWO, ONE, []),
        ("x/tests", TWO, ONE, []),
    ],
)
def test_a_path_beside_the_makefile_and_the_tests_folder(
    path: str, old: str, new: str, expected: list[tuple[int, str]]
) -> None:
    assert load().findings(path, old, new) == expected


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("@pytest.mark.skipif(shutil.which('git') is None)", []),
        ("@pytest.mark.skipif(True)  # which", [(2, "skip without issue link")]),
        ("@pytest.mark.skipif(which ('git') is None)", [(2, "skip without issue link")]),
        ("@pytest.mark.skip  # which(", [(2, "skip without issue link")]),
        ("@pytest.mark.xfail  # skipif which(", [(2, "skip without issue link")]),
        ("@pytest.mark.skipif(True)  # which('git')", [(2, "skip without issue link")]),
        ("@pytest.mark.skip  # skipif(which('git'))", [(2, "skip without issue link")]),
        ("@pytest.mark.Skipif(which('git'))", []),
    ],
    ids=[
        "skipif-which",
        "no-call",
        "space",
        "skip-alone",
        "xfail-comment",
        "skipif-comment",
        "call-in-comment",
        "capital",
    ],
)
def test_an_added_skip_line_beside_skipif_and_the_which_call(
    line: str, expected: list[tuple[int, str]]
) -> None:
    old = "import pytest\n" + ONE

    assert load().findings("tests/test_a.py", old, f"import pytest\n{line}\n{ONE}") == expected


# --- the records tables: beside "present", "planned" and "draft", and file cells with ".." ---------

FILES = (
    "id,status,file\n"
    "A,present,a/../b.py\n"
    "B,present,../x.adoc\n"
    "C,Present,c.py\n"
    "D,present ,d.py\n"
    "E,planned,e.py\n"
    "F,present,https://e/f\n"
    "G,present,http://e/g\n"
    "H,present,\n"
    "I,present,../../../../tests/test_a.py\n"
)


def test_the_files_that_present_rows_name_by_status_and_by_file_cell() -> None:
    module = load()
    parsed = module.table(FILES)
    pages = "architecture/modules/architecture/pages"

    assert module.named_files({DRIVERS: parsed, DECISIONS: parsed}) == {
        "b.py",
        "../x.adoc",
        "http:/e/g",
        "../../../../tests/test_a.py",
    }
    assert module.present_pages({DRIVERS: parsed, DECISIONS: parsed}) == {
        f"{pages}/b.py": "A",
        "architecture/modules/architecture/x.adoc": "B",
        f"{pages}/http:/e/g": "G",
        "tests/test_a.py": "I",
    }
    assert module.present_pages({DRIVERS: parsed}) == {}


READ = "DR-1,One,present,,M,2026-12-21\n"
REWRITTEN = [(2, "present record rewritten: DR-1")]
VOID = [(2, "read-back void: DR-1")]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        (READ, "DR-1,One,Present,,M,2026-12-21\n", REWRITTEN),
        (READ, "DR-1,One,present ,,M,2026-12-21\n", REWRITTEN),
        (READ + "DR-1,One!,planned,c1,,\n", "DR-1,One!,present,c1,M,2026-12-30\n", []),
        (READ + "DR-1,One!,Planned,c1,,\n", "DR-1,One!,present,c1,M,2026-12-30\n", REWRITTEN),
        (READ + "DR-1,One!,planned,c2,,\n", "DR-1,One!,present,c2,M,2026-12-30\n", REWRITTEN),
        (READ.replace("present", "draft"), "DR-1,One!,draft,,,\n", []),
        (READ.replace("present", "draft"), "DR-1,One!,Draft,,,\n", VOID),
        (READ.replace("present", "draft"), "DR-1,One!,draft,,M,2026-12-21\n", VOID),
    ],
    ids=[
        "capital-present",
        "present-and-space",
        "planned-realised",
        "capital-planned",
        "planned-by-another",
        "draft-emptied",
        "capital-draft",
        "draft-same-day",
    ],
)
def test_a_record_by_a_status_beside_present_planned_and_draft(
    old: str, new: str, expected: list[tuple[int, str]]
) -> None:
    found = load().record_findings(DRIVERS, HEADER + old, HEADER + new, {"c1"}, {})

    assert found == expected


# --- tests_of and _bindings: how a name of cases is bound -----------------------------------------

MARKED = "\n\n@pytest.mark.parametrize('a', CASES)\ndef test_a(a):\n    assert a\n"


@pytest.mark.parametrize(
    ("bound", "without_cases"),
    [
        ("CASES = []\n", True),
        ("CASES: list = []\n", True),
        ("CASES = list()\n", True),
        ("CASES = []\nfill(cases=CASES)\n", True),
        ("CASES = []\npytest.mark.parametrize('b', CASES)\n", True),
        ("CASES = [1]\n", False),
        ("CASES = dict()\n", False),
        ("CASES = []\nCASES = []\n", False),
        ("CASES = []\ndel CASES\n", False),
        ("CASES = []\n\n\ndef fill():\n    global CASES\n    CASES = [1]\n", False),
        ("CASES = []\n\n\ndef other():\n    CASES = [1]\n", False),
        ("CASES = []\nfill(CASES)\n", False),
        ("CASES = []\nx.fill(CASES)\n", False),
        ("CASES = []\nCASES.append(1)\n", False),
        ("CASES = []\nCASES[0:0] = [1]\n", False),
        ("CASES = []\nCASES += [1]\n", False),
        ("CASES = []\nfrom m import CASES\n", False),
        ("CASES = []\nfor CASES in [[1]]:\n    pass\n", False),
    ],
    ids=[
        "once",
        "once-annotated",
        "once-by-list",
        "passed-by-keyword",
        "passed-to-parametrize",
        "once-filled",
        "once-by-dict",
        "twice",
        "deleted",
        "global",
        "local-of-a-function",
        "passed-to-a-call",
        "passed-to-a-method",
        "method-called",
        "slice-set",
        "added-to",
        "imported",
        "loop-target",
    ],
)
def test_a_parametrised_test_by_how_its_name_of_cases_is_bound(
    bound: str, without_cases: bool
) -> None:
    text = f"import pytest\n\n{bound}{MARKED}"
    line = text.splitlines().index("def test_a(a):") + 1

    assert load().tests_of("tests/test_a.py", text) == {("test_a", ()): (line, 1, without_cases)}


def test_the_bindings_of_a_file_count_stores_imports_uses_and_call_arguments() -> None:
    text = f"import pytest\nCASES = []\nfill(CASES)\nCASES.append(1){MARKED}"

    assert load()._bindings(ast.parse(text)) == {"CASES": 5, None: 4, "pytest": 3}


@pytest.mark.parametrize(
    ("head", "mark", "expected"),
    [
        ("", "@pytest.mark.parametrize('a', argvalues=[])", {"test_a": True}),
        ("", "@pytest.mark.parametrize(argnames='a', argvalues=())", {"test_a": True}),
        ("", "@pytest.mark.parametrize('a', [1], argvalues=[])", {"test_a": True}),
        ("", "@pytest.mark.parametrize('a', [], argvalues=[1])", {"test_a": False}),
        ("", "@pytest.mark.parametrize('a', argvalue=[])", {"test_a": False}),
        ("", "@pytest.mark.parametrized('a', [])", {"test_a": False}),
        ("CASES = []\n", "@parametrize('a', CASES)", {"test_a": True}),
        ("pytestmark = pytest.mark.parametrize('a', [])\n", "", {"test_a": True}),
        ("pytestmark = [pytest.mark.parametrize('a', ())]\n", "", {"test_a": True}),
        ("pytestmarks = pytest.mark.parametrize('a', [])\n", "", {"test_a": False}),
        ("__test__ = False\n", "", {}),
        ("__test__ = 0\n", "", {"test_a": False}),
        ("__test = False\n", "", {"test_a": False}),
    ],
    ids=[
        "argvalues",
        "argvalues-first",
        "argvalues-wins-empty",
        "argvalues-wins-filled",
        "argvalue",
        "parametrized",
        "bare-name",
        "pytestmark",
        "pytestmark-list",
        "pytestmarks",
        "test-flag-false",
        "test-flag-zero",
        "another-flag",
    ],
)
def test_a_test_by_a_name_beside_parametrize_argvalues_pytestmark_and_the_test_flag(
    head: str, mark: str, expected: dict[str, bool]
) -> None:
    text = f"import pytest\n{head}{mark}\ndef test_a(a):\n    assert a\n"

    found = load().tests_of("tests/test_a.py", text)

    assert {name: empty for (name, _under), (_line, _count, empty) in found.items()} == expected
