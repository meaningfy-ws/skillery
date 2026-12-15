"""The lint contract runner: registry loading, run order, crashes, exit code (INV-5)."""
from pathlib import Path

import pytest

from tools.repo_lint import contract
from tools.repo_lint.contract import (
    CheckResult,
    Exempt,
    Finding,
    RegistryError,
    load_registry,
    run,
)

THIS = "tests.test_lint_contract"


def clean(repo: Path) -> CheckResult:
    return CheckResult(findings=[], exempt=[Exempt("a.md", "typed")])


def finds(repo: Path) -> CheckResult:
    return CheckResult(findings=[Finding("a.md", 3, "bad", "fix it")], exempt=[])


def boom(repo: Path) -> CheckResult:
    raise ValueError("kaput")


def legacy_ok(repo: Path) -> list[str]:
    return []


def legacy_bad(repo: Path) -> list[str]:
    return ["broken"]


def legacy_note(repo: Path) -> list[str]:
    return ["a note"]


def registry(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "registry.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def row(id_: str, fn: str, level: str = "blocking") -> str:
    return (
        f"  - id: {id_}\n    function: {THIS}:{fn}\n    requirement: SK-2\n"
        f"    level: {level}\n"
        + ("    owner: lead\n    due: 2027-01-01\n" if level == "advisory" else "")
    )


def test_shipped_registry_loads_with_no_rows():
    assert load_registry(Path(contract.__file__).with_name("registry.yaml")) == []


def test_load_registry_reads_rows(tmp_path):
    rows = load_registry(registry(tmp_path, "checks:\n" + row("clean", "clean")))
    assert [r.id for r in rows] == ["clean"]
    assert rows[0].requirement == "SK-2" and rows[0].level == "blocking"
    assert rows[0].function.__name__ == "clean"  # pytest may load this file under another module name


def test_load_registry_unparseable(tmp_path):
    with pytest.raises(RegistryError, match="registry error"):
        load_registry(registry(tmp_path, "checks: [unclosed"))


def test_load_registry_not_a_checks_list(tmp_path):
    with pytest.raises(RegistryError, match="registry error"):
        load_registry(registry(tmp_path, "other: 1\n"))


def test_load_registry_duplicate_id(tmp_path):
    text = "checks:\n" + row("clean", "clean") + row("clean", "finds")
    with pytest.raises(RegistryError, match="duplicate id: clean"):
        load_registry(registry(tmp_path, text))


def test_load_registry_id_clashing_with_legacy_name(tmp_path):
    with pytest.raises(RegistryError, match="duplicate id: legacy_ok"):
        load_registry(registry(tmp_path, "checks:\n" + row("legacy_ok", "clean")), reserved={"legacy_ok"})


@pytest.mark.parametrize("target", ["no_such_module_xyz:f", f"{THIS}:missing", "nocolon"])
def test_load_registry_unimportable_function(tmp_path, target):
    text = f"checks:\n  - id: x\n    function: {target}\n    requirement: SK-2\n    level: blocking\n"
    with pytest.raises(RegistryError, match="registry error: .*function"):
        load_registry(registry(tmp_path, text))


def test_run_order_legacy_then_advisory_then_rows(tmp_path):
    reg = registry(tmp_path, "checks:\n" + row("clean", "clean") + row("finds", "finds", "advisory"))
    report = run(tmp_path, registry=reg, legacy=(legacy_ok,), advisory=(("note label", legacy_note),))
    assert [e.id for e in report.entries] == ["legacy_ok", "note label", "clean", "finds"]
    assert [e.legacy for e in report.entries] == [True, True, False, False]
    assert report.entries[3].result.findings[0].fix == "fix it"
    assert report.entries[2].result.exempt == [Exempt("a.md", "typed")]


# INV-5: exit 1 iff a blocking finding exists, one example per write path.
def test_exit_zero_when_clean(tmp_path):
    assert run(tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_ok,), advisory=()).exit_code == 0


def test_exit_one_for_blocking_legacy_finding(tmp_path):
    report = run(tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_bad,), advisory=())
    assert report.exit_code == 1
    assert report.entries[0].result.findings[0].message == "broken"


def test_exit_one_for_blocking_row_finding(tmp_path):
    reg = registry(tmp_path, "checks:\n" + row("finds", "finds"))
    assert run(tmp_path, registry=reg, legacy=(), advisory=()).exit_code == 1


def test_exit_zero_for_advisory_row_finding(tmp_path):
    reg = registry(tmp_path, "checks:\n" + row("finds", "finds", "advisory"))
    assert run(tmp_path, registry=reg, legacy=(), advisory=()).exit_code == 0


def test_exit_zero_for_legacy_advisory_note(tmp_path):
    report = run(tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(), advisory=(("n", legacy_note),))
    assert report.exit_code == 0


def test_crash_is_a_blocking_finding_and_the_run_goes_on(tmp_path):
    reg = registry(tmp_path, "checks:\n" + row("boom", "boom", "advisory") + row("clean", "clean"))
    report = run(tmp_path, registry=reg, legacy=(), advisory=())
    crashed = report.entries[0].result.findings
    assert [f.message for f in crashed] == ["check crashed: ValueError: kaput"]
    assert crashed[0].fix
    assert report.exit_code == 1  # a crash blocks even in an advisory check
    assert [e.id for e in report.entries] == ["boom", "clean"]


def test_legacy_crash_is_a_blocking_finding(tmp_path):
    def legacy_boom(repo):
        raise RuntimeError("x")

    report = run(tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_boom,), advisory=())
    assert report.exit_code == 1
    assert report.entries[0].result.findings[0].message == "check crashed: RuntimeError: x"


def test_registry_error_stops_before_any_check(tmp_path):
    ran = []

    def spy(repo):
        ran.append(1)
        return []

    with pytest.raises(RegistryError):
        run(tmp_path, registry=registry(tmp_path, "checks: [unclosed"), legacy=(spy,), advisory=())
    assert ran == []


# ---- task 1.2: the legacy text output stays byte-identical (design D-2) ----
# Both snapshots were taken from the pre-change `lint.main`; `<repo>` stands for the tree's path.
FAILING_SNAPSHOT = (
    "FAIL — 6 problem(s):\n"
    "  - skill_invocation: alpha: metadata.invocation is None; it must be one of entry, reference, procedure\n"
    "  - boundary_section_present: alpha: SKILL.md has no '## Boundary ...' section\n"
    "  - agents_canonical_invariant: AGENTS.md is missing\n"
    "  - agents_canonical_invariant: CLAUDE.md is missing\n"
    "  - hooks_inventory_shape: hooks.yaml is missing\n"
    "  - bundle_gates: bundles.yaml: cannot be read as YAML "
    "([Errno 2] No such file or directory: '<repo>/bundles.yaml')\n"
    "\n(assist) 1 lean body target note(s) — non-blocking:\n"
    "  ? alpha: SKILL.md body is 10701 bytes (lean body target 6144)\n"
)
CLEAN_SNAPSHOT = (
    "OK — repository self-consistent.\n"
    "\n(assist) 1 lean body target note(s) — non-blocking:\n"
    "  ? alpha: SKILL.md body is 10701 bytes (lean body target 6144)\n"
)


def _synthetic_tree(tmp_path: Path) -> Path:
    skill = tmp_path / "skills" / "alpha"
    skill.mkdir(parents=True)
    body = "".join(f"Line {i} of the lean body.\n" for i in range(1, 401))
    (skill / "SKILL.md").write_text(f"---\nname: alpha\ndescription: x\n---\n# Alpha\n{body}", encoding="utf-8")
    return tmp_path


def test_main_text_on_a_failing_tree_is_unchanged(tmp_path, capsys):
    from tools.repo_lint import lint

    repo = _synthetic_tree(tmp_path)
    assert lint.main([str(repo)]) == 1
    assert capsys.readouterr().out == FAILING_SNAPSHOT.replace("<repo>", str(repo))


def test_main_text_on_a_clean_tree_is_unchanged(tmp_path, capsys, monkeypatch):
    from tools.repo_lint import lint

    monkeypatch.setattr(lint, "ALL_CHECKS", ())  # the clean tree: no blocking check applies
    repo = _synthetic_tree(tmp_path)
    assert lint.main([str(repo)]) == 0
    assert capsys.readouterr().out == CLEAN_SNAPSHOT
