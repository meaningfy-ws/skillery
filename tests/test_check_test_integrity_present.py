"""check_test_integrity.py (the template): the present behaviour of lines whose mutants no other test kills."""

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "skills/project-setup/assets/templates/quality/check_test_integrity.py"
)
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
DRIVERS = "architecture/modules/architecture/examples/drivers.csv"
HEADER = "id,title,status,realised_by,read_by,read_on\n"
RUFF_FINDING = "ruff.toml:1: gate config changed: "


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_test_integrity", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(cwd: Path, *args: str) -> None:
    subprocess.run([*GIT, *args], cwd=cwd, check=True, capture_output=True)


def commit(cwd: Path, message: str, files: dict[str, str]) -> None:
    for name, text in files.items():
        target = cwd / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", message)


def make_repo(tmp_path: Path, files: dict[str, str]) -> None:
    """A repository with the files committed on develop; on branch feature."""
    git(tmp_path, "init", "-q", "-b", "develop")
    commit(tmp_path, "base", files)
    git(tmp_path, "checkout", "-q", "-b", "feature")


def run(cwd: Path, *args: str) -> tuple[int, list[str], str]:
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True, check=False
    )
    return done.returncode, done.stdout.splitlines(), done.stderr


# --- the Makefile's variables (lines 87 and 89) ---------------------------------------------------


@pytest.mark.parametrize(
    ("text", "some", "every"),
    [
        ("CHECKS += lint\n", {"lint"}, {"lint"}),
        ("CHECKS ?= lint\n", {"lint"}, {"lint"}),
        ("CHECKS = lint\nCHECKS ?= test\n", {"lint"}, {"lint"}),
        ("CHECKS = lint\nCHECKS += test\n", {"lint", "test"}, {"lint", "test"}),
        ("CHECKS = lint\nCHECKS := test\n", {"lint", "test"}, set()),
    ],
    ids=["first-is-added", "first-is-conditional", "conditional-later", "added-later", "set-twice"],
)
def test_a_makefile_variable_by_its_assignment_sign(
    text: str, some: set[str], every: set[str]
) -> None:
    held = load().gate_levels(text)

    assert held == (dict.fromkeys(some, "enforced"), dict.fromkeys(every, "enforced"))


# --- the spec of an open change (lines 284 to 287) ------------------------------------------------


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("openspec/changes/x/specs/spec.md", True),
        ("openspec/changes/x/specs/cap/spec.md", True),
        ("openspec/changes/x/specs", False),
        ("openspec/changes/x", False),
        ("openspec/changes/archive/specs/spec.md", False),
        ("openspec/changes/x/design/spec.md", False),
        ("docs/changes/x/specs/spec.md", False),
        ("openspec/specs/x/specs/spec.md", False),
    ],
)
def test_a_spec_of_an_open_change_by_its_path(path: str, expected: bool) -> None:
    assert load().open_change_spec(path) is expected


# --- the first line that differs (line 297) -------------------------------------------------------


@pytest.mark.parametrize(
    ("old", "new", "line"),
    [
        ("a\nb\n", "a\nc\n", 2),
        ("a\n", "a\nb\n", 2),
        ("a\nb\n", "a\n", 2),
        (None, "a\n", 1),
        ("a\n", None, 1),
    ],
    ids=["changed", "longer", "shorter", "added", "deleted"],
)
def test_the_first_line_that_differs(old: str | None, new: str | None, line: int) -> None:
    assert load().first_difference(old, new) == line


# --- the records tables (lines 345 to 404) --------------------------------------------------------


def test_only_a_present_decision_with_a_file_has_a_page() -> None:
    module = load()
    rows = [
        (2, {"id": "ADR-1", "status": "present", "file": "decisions/a.adoc"}),
        (3, {"id": "ADR-2", "status": "planned", "file": "decisions/b.adoc"}),
        (4, {"id": "ADR-3", "status": "present", "file": "https://example.org/c"}),
        (5, {"id": "ADR-4", "status": "present", "file": ""}),
    ]

    pages = module.present_pages({module.DECISIONS: (["id", "status", "file"], rows)})

    assert pages == {f"{module.PAGES}/decisions/a.adoc": "ADR-1"}


REWRITTEN = [(2, "present record rewritten: DR-3")]
VOID = [(2, "read-back void: DR-3")]
PRESENT_OLD = "DR-3,old,present,,M,2026-12-21\n"
PLANNED_OLD = "DR-3,old,planned,add-cache,M,2026-12-21\n"


@pytest.mark.parametrize(
    ("base", "tree", "archived", "expected"),
    [
        (PRESENT_OLD, "DR-3,old,present,,N,2026-12-30\n", set(), []),
        (PRESENT_OLD, "DR-3,other,present,,M,2026-12-30\n", set(), REWRITTEN),
        (PRESENT_OLD, "DR-3,old,draft,,M,2026-12-30\n", set(), REWRITTEN),
        ("DR-3,old,planned,add-cache,,\n", "DR-3,other,planned,add-cache,,\n", set(), []),
        (
            PRESENT_OLD + "DR-3,new,planned,add-cache,,\n",
            "DR-3,new,present,,M,2026-12-30\n",
            {"add-cache"},
            [],
        ),
        (
            PRESENT_OLD + "DR-3,new,planned,add-cache,,\n",
            "DR-3,new,present,,M,2026-12-30\n",
            set(),
            REWRITTEN,
        ),
        (
            PRESENT_OLD + "DR-3,new,draft,add-cache,,\n",
            "DR-3,new,present,,M,2026-12-30\n",
            {"add-cache"},
            REWRITTEN,
        ),
        (PLANNED_OLD, "DR-3,other,planned,add-cache,,\n", set(), VOID),
        (PLANNED_OLD, "DR-3,other,draft,,,\n", set(), []),
        (PLANNED_OLD, "DR-3,other,draft,,M,2026-12-21\n", set(), VOID),
        (PLANNED_OLD, "DR-3,other,draft,,M,2026-12-22\n", set(), []),
    ],
    ids=[
        "present-read-again",
        "present-rewritten",
        "present-made-draft",
        "planned-is-no-present-record",
        "planned-of-an-archived-change-realised",
        "planned-of-an-open-change-realised",
        "draft-of-an-archived-change-realised",
        "planned-emptied-reading",
        "draft-emptied-reading",
        "draft-same-reading",
        "draft-later-reading",
    ],
)
def test_a_records_table_row_by_its_status(
    base: str, tree: str, archived: set[str], expected: list[tuple[int, str]]
) -> None:
    found = load().record_findings(DRIVERS, HEADER + base, HEADER + tree, archived, {})

    assert found == expected


# --- which file is a test file, and its skips (lines 456 and 466) ---------------------------------

ONE_TEST = "def test_a():\n    assert 1\n"
TWO_ASSERTIONS = "def test_a():\n    assert 1\n    assert 2\n"
CONTRACT = "@require(1)\ndef f():\n    pass\n"


def test_a_helper_in_the_tests_folder_is_read_for_contracts() -> None:
    found = load().findings("tests/helper.py", CONTRACT, "def f():\n    pass\n")

    assert found == [(1, "contract removed or changed: f")]


def test_a_test_named_file_outside_a_tests_folder_is_no_test_file() -> None:
    assert load().findings("src/test_a.py", TWO_ASSERTIONS, ONE_TEST) == []


def test_a_skip_that_names_which_is_no_exempt_skipif() -> None:
    marked = ONE_TEST + "@pytest.mark.skip(reason=str(shutil.which('git')))\n" + ONE_TEST

    assert load().findings("tests/test_s.py", ONE_TEST, marked) == [(3, "skip without issue link")]


# --- a parametrize without cases (lines 570 and 572) ----------------------------------------------


@pytest.mark.parametrize(
    ("mark", "found"),
    [
        ("@pytest.mark.parametrize('x', argvalues=[])", True),
        ("@pytest.mark.parametrize(argnames='x', argvalues=tuple())", True),
        ("@pytest.mark.parametrize('x', [1], ids=[])", False),
        ("@pytest.mark.parametrize('x', [], argvalues=[1])", False),
        ("@pytest.mark.usefixtures('a', [])", False),
        ("@parametrize('x', [])", False),
        ("@pytest.mark.parametrize", False),
    ],
    ids=["keyword", "keywords-only", "other-keyword", "keyword-wins", "other-mark", "bare", "name"],
)
def test_a_mark_without_cases(mark: str, found: bool) -> None:
    marked = f"{mark}\ndef test_a(x):\n    assert 1\n"

    assert load().findings("tests/test_s.py", "def test_a(x):\n    assert 1\n", marked) == (
        [(2, "test without cases: test_a")] if found else []
    )


# --- the tests of a file (lines 586 to 654) -------------------------------------------------------

PLAIN = (
    "import pytest\n\n\n"
    "def helper():\n    assert 1\n\n\n"
    "def test_a():\n    assert 1\n    assert 2\n\n\n"
    "async def test_b(self):\n    self.assertEqual(1, 1)\n"
    "    with pytest.raises(ValueError):\n        pass\n\n\n"
    "class TestX:\n    def test_m(self):\n        assert 1\n\n"
    "    def other(self):\n        assert 1\n\n"
    "    class TestInner:\n        def test_n(self):\n            assert 1\n\n\n"
    "class Helper:\n    def test_h(self):\n        assert 1\n\n\n"
    "if W:\n    def test_c():\n        pass\n"
)
A = "def test_a():\n    assert 1\n"
A_X = "def test_a(x):\n    assert x\n"
M = "    def test_m(self):\n        assert 1\n"
M_X = "    def test_m(self, x):\n        assert x\n"
BY_NAME = f"@pytest.mark.parametrize('x', CASES)\n{A_X}"
EMPTY_MARK = "pytest.mark.parametrize('x', [])"
TESTS_OF = {
    "plain": (
        PLAIN,
        {
            ("test_a", ()): (8, 2, False),
            ("test_b", ()): (13, 2, False),
            ("TestX.test_m", ()): (20, 1, False),
            ("test_c", ("W",)): (37, 0, False),
        },
    ),
    "flag-module": (f"__test__ = False\n\n\n{A}", {}),
    "flag-true": (f"__test__ = True\n\n\n{A}", {("test_a", ()): (4, 1, False)}),
    "flag-other-name": (f"__tests__ = False\n\n\n{A}", {("test_a", ()): (4, 1, False)}),
    "flag-conditional": (f"if W:\n    __test__ = False\n\n\n{A}", {("test_a", ()): (5, 1, False)}),
    "flag-class": (
        f"class TestX:\n    __test__ = False\n\n{M}\n\nclass TestY:\n{M}",
        {("TestY.test_m", ()): (9, 1, False)},
    ),
    "mark-module": (f"pytestmark = {EMPTY_MARK}\n\n\n{A_X}", {("test_a", ()): (4, 1, True)}),
    "mark-module-list": (
        "pytestmark = [pytest.mark.slow, pytest.mark.parametrize('x', ())]\n\n\n"
        f"{A_X}\n\nclass TestX:\n{M_X}",
        {("test_a", ()): (4, 1, True), ("TestX.test_m", ()): (9, 1, True)},
    ),
    "mark-other-name": (f"pytestmarks = {EMPTY_MARK}\n\n\n{A_X}", {("test_a", ()): (4, 1, False)}),
    "mark-class": (
        f"class TestX:\n    pytestmark = {EMPTY_MARK}\n\n{M_X}\n\n{A}",
        {("TestX.test_m", ()): (4, 1, True), ("test_a", ()): (8, 1, False)},
    ),
    "mark-on-class": (
        f"@{EMPTY_MARK}\nclass TestX:\n{M_X}",
        {("TestX.test_m", ()): (3, 1, True)},
    ),
    "name-once": (f"CASES = []\n\n\n{BY_NAME}", {("test_a", ()): (5, 1, True)}),
    "name-annotated": (f"CASES: list = []\n\n\n{BY_NAME}", {("test_a", ()): (5, 1, True)}),
    "name-in-two-marks": (
        f"CASES = []\n\n\n{BY_NAME}\n\n{BY_NAME.replace('test_a', 'test_b')}",
        {("test_a", ()): (5, 1, True), ("test_b", ()): (10, 1, True)},
    ),
    "name-twice": (f"CASES = []\nCASES = [1]\n\n\n{BY_NAME}", {("test_a", ()): (6, 1, False)}),
    "name-attribute": (
        f"CASES = []\nCASES.append(1)\n\n\n{BY_NAME}",
        {("test_a", ()): (6, 1, False)},
    ),
    "name-subscript": (
        f"CASES = []\nCASES[0:0] = [1]\n\n\n{BY_NAME}",
        {("test_a", ()): (6, 1, False)},
    ),
    "name-call-argument": (
        f"CASES = []\nfill(CASES)\n\n\n{BY_NAME}",
        {("test_a", ()): (6, 1, False)},
    ),
    "name-imported": (
        f"CASES = []\nfrom cases import CASES\n\n\n{BY_NAME}",
        {("test_a", ()): (6, 1, False)},
    ),
    "name-imported-module": (
        f"CASES = []\nimport CASES\n\n\n{BY_NAME}",
        {("test_a", ()): (6, 1, False)},
    ),
    "rebound": (
        f"{A}\n\n{A.replace('test_a', 'test_b')}\n\ntest_a = None\n",
        {("test_b", ()): (5, 1, False)},
    ),
    "rebound-wrapped": (f"{A}\n\ntest_a = wrap(test_a)\n", {("test_a", ()): (1, 1, False)}),
    "rebound-deleted": (f"{A}\n\ndel test_a\n", {}),
    "rebound-imported": (f"{A}\n\nfrom other import test_a\n", {}),
    "rebound-before": (f"test_a = None\n\n\n{A}", {("test_a", ()): (4, 1, False)}),
    "rebound-longer-and-shorter-name": (
        f"{A}\n\n{A.replace('test_a', 'test_ab')}\n\ntest_ab = None\ntest_ = None\n",
        {("test_a", ()): (1, 1, False)},
    ),
    "rebound-class": (
        f"class TestX:\n{M}\n\nclass TestXY:\n{M}\n\nTestX = None\n",
        {("TestXY.test_m", ()): (7, 1, False)},
    ),
    "rebound-method": (
        f"class TestX:\n{M}\n{M.replace('test_m', 'test_n')}\n    test_m = None\n\n\n"
        + A.replace("test_a", "test_m"),
        {("TestX.test_n", ()): (5, 1, False), ("test_m", ()): (11, 1, False)},
    ),
    "rebound-under-a-condition": (
        f"{A}\n\nif W:\n    test_a = None\n",
        {("test_a", ()): (1, 1, False)},
    ),
    "rebound-under-its-condition": (
        "if W:\n    def test_a():\n        assert 1\n\n    test_a = None\n",
        {},
    ),
    "rebound-outside-its-condition": (
        "if W:\n    def test_a():\n        assert 1\n\n\ntest_a = None\n",
        {},
    ),
    "class-under-a-condition": (
        "if W:\n    class TestX:\n        def test_m(self):\n            assert 1\n",
        {("TestX.test_m", ("W",)): (3, 1, False)},
    ),
    "class-in-lower-case": (f"class testX:\n{M}", {}),
    "names-near-the-prefix": (
        "def tests_a():\n    assert 1\n\n\ndef test():\n    assert 1\n\n\ndef test_():\n    assert 1\n",
        {("test_", ()): (9, 1, False)},
    ),
}


@pytest.mark.parametrize("case", TESTS_OF)
def test_the_tests_of_a_file(case: str) -> None:
    """{(qualified name, conditions): (line, assertions, without cases)}, as the guard reads today."""
    text, expected = TESTS_OF[case]

    assert load().tests_of("tests/test_o.py", text) == expected


def test_a_class_not_named_as_a_test_class_holds_no_test() -> None:
    held = "class Helper:\n    def test_m(self):\n        assert 1\n"

    assert load().findings("tests/test_o.py", held, "class Helper:\n    pass\n") == []


# --- the lines that lift, and the command (lines 805 to 888) --------------------------------------


def test_a_design_directly_in_the_archive_folder_lifts_nothing(tmp_path: Path) -> None:
    make_repo(
        tmp_path,
        {
            "features/a.feature": "Feature: a\n",
            "openspec/changes/archive/design.md": "D-1 features/a.feature\n",
        },
    )
    commit(tmp_path, "edit", {"features/a.feature": "Feature: b\n"})

    assert run(tmp_path, "develop") == (
        1,
        ["features/a.feature:1: scenario or spec changed: no decision line names this path"],
        "",
    )


def test_settings_a_file_deep_in_an_open_change_makes_its_lines_lift(tmp_path: Path) -> None:
    """The change's id is the third part of a changed path, however deep the file lies."""
    design = "openspec/changes/other/design.md"
    make_repo(tmp_path, {"ruff.toml": "a = 1\n", design: "D-2 edits ruff.toml\n"})
    commit(
        tmp_path,
        "edit",
        {"ruff.toml": "a = 2\n", "openspec/changes/other/evidence/notes.md": "note\n"},
    )

    assert run(tmp_path, "--settings", "develop") == (0, [RUFF_FINDING + "lifted by D-2"], "")


def test_settings_a_changed_file_named_as_the_changes_folder_is_read(tmp_path: Path) -> None:
    """A changed path of two parts names no change, and stops nothing."""
    make_repo(tmp_path, {"ruff.toml": "a = 1\n", "openspec/changes": "x\n"})
    commit(tmp_path, "edit", {"ruff.toml": "a = 2\n", "openspec/changes": "y\n"})

    assert run(tmp_path, "--settings", "develop") == (
        1,
        [RUFF_FINDING + "no decision line names this path"],
        "",
    )


@pytest.mark.parametrize(
    ("argv", "code", "printed"),
    [
        (
            ["develop"],
            1,
            [
                "features/a.feature:1: scenario or spec changed: no decision line names this path",
                RUFF_FINDING + "lifted by D-1",
                "suppressions added: 1",
            ],
        ),
        (["--settings", "develop"], 0, [RUFF_FINDING + "lifted by D-1"]),
        (["develop", "--settings"], 0, [RUFF_FINDING + "lifted by D-1"]),
        (["--settings=1", "develop"], 2, []),
    ],
    ids=["whole", "settings-first", "settings-last", "settings-with-a-value"],
)
def test_the_command_pairs_each_finding_with_its_own_lift(
    tmp_path: Path, argv: list[str], code: int, printed: list[str]
) -> None:
    make_repo(
        tmp_path, {"ruff.toml": "a = 1\n", "features/a.feature": "Feature: a\n", "src/a.py": "x\n"}
    )
    commit(
        tmp_path,
        "edit: D-1 ruff.toml",
        {
            "ruff.toml": "a = 2\n",
            "features/a.feature": "Feature: b\n",
            "src/a.py": "x  # nosemgrep\n",
        },
    )

    assert run(tmp_path, *argv)[:2] == (code, printed)
