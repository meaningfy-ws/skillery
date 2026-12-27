"""The fixture harness (design D-5, INV-2): every registry row proves itself on its own fixture pair."""

from pathlib import Path

import pytest
import yaml

from tools.repo_lint.contract import REGISTRY, CheckResult, Finding, Row, load_registry

FIXTURES = Path(__file__).parent / "lint_fixtures"


def _write(root: Path, files: dict) -> None:
    for rel, text in (files or {}).items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def prove(row: Row, fixture: dict, tmp_path: Path) -> list[str]:
    """Problems of one row against its fixture pair; empty when the row proves itself (INV-2)."""
    passing, failing = fixture.get("pass"), fixture.get("fail")
    if not isinstance(passing, dict) or not isinstance(failing, dict):
        return [f"{row.id}: fixture needs both `pass` and `fail` trees"]
    problems: list[str] = []
    pass_root, fail_root = tmp_path / "pass", tmp_path / "fail"
    pass_root.mkdir(parents=True)
    fail_root.mkdir(parents=True)
    _write(pass_root, passing.get("files"))
    _write(fail_root, failing.get("files"))

    got = row.function(pass_root).findings
    if got:
        problems.append(f"{row.id}: pass tree gives {len(got)} finding(s): {got[0].message}")

    result = row.function(fail_root)
    expects = failing.get("expect") or []
    if not expects:
        problems.append(f"{row.id}: fail tree has no `expect` entry")
    for e in expects:
        if not any(
            f.file == e.get("file") and str(e.get("message")) in f.message for f in result.findings
        ):
            problems.append(f"{row.id}: no finding for expect {e}")
    for f in result.findings:
        if not (f.fix and f.fix.strip()):
            problems.append(f"{row.id}: finding without a fix: {f.message}")
    return problems


def _load_fixture(row_id: str) -> dict:
    path = FIXTURES / f"{row_id}.yaml"
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


REAL_ROWS = load_registry(REGISTRY)


@pytest.mark.parametrize("row", REAL_ROWS, ids=[r.id for r in REAL_ROWS])
def test_row_proves_itself(row: Row, tmp_path: Path) -> None:
    assert prove(row, _load_fixture(row.id), tmp_path) == []


def test_probe_coverage_reports_the_procedure_exempt_on_the_pass_tree(tmp_path: Path) -> None:
    row = next(r for r in REAL_ROWS if r.id == "probe_coverage")
    _write(tmp_path, _load_fixture(row.id)["pass"]["files"])
    result = row.function(tmp_path)
    assert result.findings == []
    assert [(e.file, e.reason) for e in result.exempt] == [
        ("skills/typed/SKILL.md", "procedure: typed, never listed")
    ]


def _toy(function) -> Row:
    return Row("toy", function, "X-1", "blocking")


GOOD_FIXTURE = {
    "pass": {"files": {"ok.md": "fine"}},
    "fail": {"files": {"bad.md": "broken"}, "expect": [{"file": "bad.md", "message": "broken"}]},
}


def _bites(repo: Path) -> CheckResult:
    return CheckResult(
        [Finding("bad.md", 1, "broken", "mend it")] if (repo / "bad.md").exists() else []
    )


def test_harness_accepts_a_check_that_bites(tmp_path: Path) -> None:
    assert prove(_toy(_bites), GOOD_FIXTURE, tmp_path) == []


def test_harness_rejects_a_fail_tree_that_passes(tmp_path: Path) -> None:
    """INV-2 breaks: the check never fires, so the fail tree passes; the harness must fail."""
    problems = prove(_toy(lambda repo: CheckResult()), GOOD_FIXTURE, tmp_path)
    assert any("no finding for expect" in p for p in problems)


def test_harness_rejects_a_finding_on_the_pass_tree(tmp_path: Path) -> None:
    always = lambda repo: CheckResult([Finding("bad.md", 1, "broken", "mend it")])  # noqa: E731
    assert any("pass tree" in p for p in prove(_toy(always), GOOD_FIXTURE, tmp_path))


def test_harness_rejects_a_finding_without_a_fix(tmp_path: Path) -> None:
    def no_fix(repo: Path) -> CheckResult:
        return CheckResult(
            [Finding("bad.md", 1, "broken", "")] if (repo / "bad.md").exists() else []
        )

    assert any("without a fix" in p for p in prove(_toy(no_fix), GOOD_FIXTURE, tmp_path))


def test_harness_rejects_empty_expect_and_missing_fixture(tmp_path: Path) -> None:
    empty = {"pass": {"files": {}}, "fail": {"files": {"bad.md": "x"}, "expect": []}}
    assert any("no `expect`" in p for p in prove(_toy(_bites), empty, tmp_path / "a"))
    assert any("both" in p for p in prove(_toy(_bites), {}, tmp_path / "b"))
