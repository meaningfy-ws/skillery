"""The present behaviour of ``run_rules.py`` in the lines its cleaning changes.

``own-code-shipped-scripts`` D-3: the lines that only SWI-Prolog reaches, and the mutants the
mutation run left alive in a changed line. ``swipl`` is a stand-in here, so no engine is needed.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from tests.config_resolver import environment

SCRIPT = Path(__file__).resolve().parents[1] / "skills/formal-reasoning/scripts/run_rules.py"
REFUSED = 2
ENGINE_MISSING = 3
VERSION_LINE = "SWI-Prolog version 9.2.1"
STAND_IN = """#!{python}
import json, sys
from pathlib import Path

said = json.loads(Path(__file__).with_name("swipl.json").read_text())
if sys.argv[1:] == ["--version"]:
    print(said["version"])
    sys.exit(0)
sys.stdout.write(said["stdout"])
sys.stderr.write(said["stderr"])
sys.exit(said["code"])
"""


def run_prolog(tmp_path, *args, expect='["p"]', **said):
    """Run a one-rule Prolog project against a stand-in ``swipl``.

    ``said`` is what the stand-in is told to say: ``version``, ``stdout``, ``stderr``, ``code``.
    """
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    swipl = bin_dir / "swipl"
    swipl.write_text(STAND_IN.format(python=sys.executable))
    swipl.chmod(0o755)
    told = {"version": VERSION_LINE, "stdout": "p\n", "stderr": "", "code": 0, **said}
    (bin_dir / "swipl.json").write_text(json.dumps(told))
    project = tmp_path / "project"
    project.mkdir()
    (project / "rules.pl").write_text("%% P holds when q holds.\np :- q.\n")
    (project / "tests.toml").write_text(f'[[test]]\nid="T1"\nquery="p"\nexpect={expect}\n')
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(project), *args],
        capture_output=True,
        text=True,
        env={**environment(), "PATH": str(bin_dir)},
        timeout=120,
        check=False,
    )


def refusal(tmp_path, rules_name, rules_text, tests_text):
    """Run a project with no engine in reach; return the exit code and the error stream."""
    (tmp_path / "clingo.py").write_text("raise ImportError('simulated: clingo is not installed')\n")
    project = tmp_path / "project"
    project.mkdir()
    (project / rules_name).write_text(rules_text)
    (project / "tests.toml").write_text(tests_text)
    r = subprocess.run(
        [sys.executable, str(SCRIPT), str(project)],
        capture_output=True,
        text=True,
        env={**environment(), "PATH": "", "PYTHONPATH": str(tmp_path)},
        timeout=120,
        check=False,
    )
    assert r.stdout == ""
    return r.returncode, r.stderr


LP = "%% A holds when b holds.\na :- b.\n"
PL = "%% P holds when q holds.\np :- q.\n"


def one_test(**fields):
    return "[[test]]\n" + "".join(f"{key} = {json.dumps(value)}\n" for key, value in fields.items())


def test_a_clingo_mode_other_than_cautious_or_brave_is_refused(tmp_path):
    tests = one_test(id="T1", query="a/0", expect=[], mode="strict")

    assert refusal(tmp_path, "rules.lp", LP, tests) == (
        REFUSED,
        "refused:\ntests.toml: test 1: mode must be cautious or brave\n",
    )


def test_a_clingo_query_that_is_no_signature_is_refused(tmp_path):
    tests = one_test(id="T1", query="a(X)", expect=[])

    assert refusal(tmp_path, "rules.lp", LP, tests) == (
        REFUSED,
        "refused:\ntests.toml: test 1: a clingo query is a signature name/arity\n",
    )


def test_every_fault_of_the_tests_file_is_listed_in_its_order(tmp_path):
    tests = one_test(id="T1", query="a(X)", expect=[], mode="strict") + one_test(
        query="a/0", expect=[]
    )

    assert refusal(tmp_path, "rules.lp", LP, tests) == (
        REFUSED,
        "refused:\n"
        "tests.toml: test 1: mode must be cautious or brave\n"
        "tests.toml: test 1: a clingo query is a signature name/arity\n"
        "tests.toml: test 2: missing id\n",
    )


@pytest.mark.parametrize("mode", ["cautious", "brave"])
def test_a_sound_clingo_test_reaches_the_engine(tmp_path, mode):
    tests = one_test(id="T1", query="a/0", expect=[], mode=mode)

    code, said = refusal(tmp_path, "rules.lp", LP, tests)

    assert code == ENGINE_MISSING
    assert said.startswith("clingo: missing; ")


@pytest.mark.parametrize("mode", ["cautious", "strict"])
def test_a_mode_on_a_prolog_test_is_refused_whatever_it_is(tmp_path, mode):
    tests = one_test(id="T1", query="p", expect=[], mode=mode)

    assert refusal(tmp_path, "rules.pl", PL, tests) == (
        REFUSED,
        "refused:\ntests.toml: test 1: mode applies to clingo only\n",
    )


def test_a_prolog_query_need_not_be_a_signature(tmp_path):
    tests = one_test(id="T1", query="p(X)", expect=[])

    code, said = refusal(tmp_path, "rules.pl", PL, tests)

    assert code == ENGINE_MISSING
    assert said.startswith("SWI-Prolog (swipl): missing; ")


def test_a_tests_file_with_no_test_is_refused(tmp_path):
    assert refusal(tmp_path, "rules.pl", PL, "") == (
        REFUSED,
        "refused:\ntests.toml: no [[test]] entries\n",
    )


def test_the_findings_of_a_rules_file_come_in_three_groups(tmp_path):
    rules = "%% A.\na :- b, !.\nc :- d.\ne :- f. /* x */\n"

    assert refusal(tmp_path, "rules.pl", rules, one_test(id="T1", query="a", expect=[])) == (
        REFUSED,
        "refused:\n"
        "rules.pl:4: block comments are not supported; use `%` line comments\n"
        "rules.pl:3: rule has no `%%` paraphrase comment above it: c :- d.\n"
        "rules.pl:4: rule has no `%%` paraphrase comment above it: e :- f.\n"
        "rules.pl:2: `!` is outside the pure subset\n",
    )


def test_unsat_expected_of_prolog_means_no_solution(tmp_path):
    r = run_prolog(tmp_path, stdout="", expect='"UNSAT"')

    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS T1: []" in r.stdout


def test_the_json_report_leaves_the_answers_out(tmp_path):
    r = run_prolog(tmp_path, "--json")

    assert r.returncode == 0, r.stdout + r.stderr
    report = json.loads(r.stdout)
    assert sorted(report) == [
        "engine",
        "grounding",
        "memory_mib",
        "paraphrases",
        "summary",
        "tests",
        "time_s",
        "version",
        "warnings",
    ]
    assert report["engine"] == "prolog"
    assert report["summary"] == {"passed": 1, "failed": 0}


def test_the_third_word_of_the_version_line_is_the_version(tmp_path):
    r = run_prolog(tmp_path)

    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.startswith("prolog 9.2.1 | time ")
    assert "PASS T1: [p]" in r.stdout


def test_a_version_line_of_two_words_gives_an_unknown_version(tmp_path):
    r = run_prolog(tmp_path, version="SWI-Prolog version")

    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.startswith("prolog unknown | time ")


@pytest.mark.parametrize(
    ("stderr", "code", "said"),
    [
        ("", 1, "exit 1"),
        ("ERROR: unknown procedure q/0\n", 0, "ERROR: unknown procedure q/0"),
        ("Warning: goal (directive) failed\n", 0, "Warning: goal (directive) failed"),
    ],
)
def test_an_exit_code_an_error_or_a_warning_of_swipl_refuses_the_run(tmp_path, stderr, code, said):
    r = run_prolog(tmp_path, stderr=stderr, code=code)

    assert r.returncode == REFUSED, r.stdout + r.stderr
    assert r.stderr == f"refused:\nswipl, test T1: {said}\n"
    assert r.stdout == ""


def test_other_text_on_the_error_stream_of_swipl_refuses_nothing(tmp_path):
    r = run_prolog(tmp_path, stderr="a note\n")

    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS T1: [p]" in r.stdout
