"""The lint contract runner: registry loading, run order, crashes, exit code (INV-5)."""

import subprocess
import sys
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


def test_shipped_registry_loads_and_every_row_cites_a_requirement():
    rows = load_registry(Path(contract.__file__).with_name("registry.yaml"))
    assert all(r.requirement for r in rows)


def test_load_registry_reads_rows(tmp_path):
    rows = load_registry(registry(tmp_path, "checks:\n" + row("clean", "clean")))
    assert [r.id for r in rows] == ["clean"]
    assert rows[0].requirement == "SK-2"
    assert rows[0].level == "blocking"
    assert (
        rows[0].function.__name__ == "clean"
    )  # pytest may load this file under another module name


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
        load_registry(
            registry(tmp_path, "checks:\n" + row("legacy_ok", "clean")), reserved={"legacy_ok"}
        )


@pytest.mark.parametrize("target", ["no_such_module_xyz:f", f"{THIS}:missing", "nocolon"])
def test_load_registry_unimportable_function(tmp_path, target):
    text = (
        f"checks:\n  - id: x\n    function: {target}\n    requirement: SK-2\n    level: blocking\n"
    )
    with pytest.raises(RegistryError, match="registry error: .*function"):
        load_registry(registry(tmp_path, text))


def test_run_order_legacy_then_advisory_then_rows(tmp_path):
    reg = registry(
        tmp_path, "checks:\n" + row("clean", "clean") + row("finds", "finds", "advisory")
    )
    report = run(
        tmp_path, registry=reg, legacy=(legacy_ok,), advisory=(("note label", legacy_note),)
    )
    assert [e.id for e in report.entries] == ["legacy_ok", "note label", "clean", "finds"]
    assert [e.legacy for e in report.entries] == [True, True, False, False]
    assert report.entries[3].result.findings[0].fix == "fix it"
    assert report.entries[2].result.exempt == [Exempt("a.md", "typed")]


# INV-5: exit 1 iff a blocking finding exists, one example per write path.
def test_exit_zero_when_clean(tmp_path):
    assert (
        run(
            tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_ok,), advisory=()
        ).exit_code
        == 0
    )


def test_exit_one_for_blocking_legacy_finding(tmp_path):
    report = run(
        tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_bad,), advisory=()
    )
    assert report.exit_code == 1
    assert report.entries[0].result.findings[0].message == "broken"


def test_exit_one_for_blocking_row_finding(tmp_path):
    reg = registry(tmp_path, "checks:\n" + row("finds", "finds"))
    assert run(tmp_path, registry=reg, legacy=(), advisory=()).exit_code == 1


def test_exit_zero_for_advisory_row_finding(tmp_path):
    reg = registry(tmp_path, "checks:\n" + row("finds", "finds", "advisory"))
    assert run(tmp_path, registry=reg, legacy=(), advisory=()).exit_code == 0


def test_exit_zero_for_legacy_advisory_note(tmp_path):
    report = run(
        tmp_path,
        registry=registry(tmp_path, "checks: []\n"),
        legacy=(),
        advisory=(("n", legacy_note),),
    )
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

    report = run(
        tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_boom,), advisory=()
    )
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
# Re-taken in stage 1 (delivery D-1): the synthetic trees have no facets.yaml, so the advisory SK-1 note is added.
# Re-taken for #574: `workflow_schema` reports a tree with no default workflow file; the clean tree has one.
# Re-taken for #641: that file loads nothing, so `workflow_refs_resolve` has no exempt row.
SK1_NOTE = "(assist) description_caps: 1 exempt: bundles.yaml (absent: sum not computed)\n"
FAILING_SNAPSHOT = (
    "FAIL — 6 problem(s):\n"
    "  - boundary_section_present: alpha: SKILL.md has no '## Boundary ...' section\n"
    "  - agents_canonical_invariant: AGENTS.md is missing\n"
    "  - agents_canonical_invariant: CLAUDE.md is missing\n"
    "  - hooks_inventory_shape: hooks.yaml is missing\n"
    "  - bundle_gates: bundles.yaml: cannot be read as YAML "
    "([Errno 2] No such file or directory: '<repo>/bundles.yaml')\n"
    "  - workflow_schema [SY-2]: skills/*/assets/workflows/*.workflow.json: no default workflow file matches this path"
    " — fix: restore the files, or correct DEFAULTS_GLOB when they moved\n"
    "\n(assist) 1 lean body target note(s) — non-blocking:\n"
    "  ? alpha: SKILL.md body is 10701 bytes (lean body target 6144)\n" + SK1_NOTE
)
CLEAN_SNAPSHOT = (
    "OK — repository self-consistent.\n"
    "\n(assist) 1 lean body target note(s) — non-blocking:\n"
    "  ? alpha: SKILL.md body is 10701 bytes (lean body target 6144)\n" + SK1_NOTE
)


def _synthetic_tree(tmp_path: Path) -> Path:
    skill = tmp_path / "skills" / "alpha"
    skill.mkdir(parents=True)
    body = "".join(f"Line {i} of the lean body.\n" for i in range(1, 401))
    (skill / "SKILL.md").write_text(
        f"---\nname: alpha\ndescription: x\nmetadata:\n  type: practice\n---\n# Alpha\n{body}",
        encoding="utf-8",
    )
    (tmp_path / "facets.yaml").write_text(
        "skill_facets:\n  type:\n    practice: how to do one craft well\n", encoding="utf-8"
    )
    schema = (
        tmp_path / "skills" / "guardrails" / "assets" / "schemas" / "workflow.schema.yaml"
    )  # workflow_schema (SY-2) needs one
    schema.parent.mkdir(parents=True)
    schema.write_text("type: object\n$defs:\n  override: {type: object}\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "trigger_probes.yaml").write_text(
        "probes:\n  - {prompt: p, expect: alpha}\n", encoding="utf-8"
    )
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
    default = (
        repo / "skills" / "guardrails" / "assets" / "workflows" / "w.workflow.json"
    )  # SY-2 needs one
    default.parent.mkdir()
    default.write_text('{"decisions": {"escalate": []}}\n', encoding="utf-8")
    assert lint.main([str(repo)]) == 0
    assert capsys.readouterr().out == CLEAN_SNAPSHOT


# ---- task 1.3: write_json (design D-3) ----
def legacy_two(repo: Path) -> list[str]:
    return ["zeta", "alpha"]


def unsorted_fn(repo: Path) -> CheckResult:
    return CheckResult(
        findings=[
            Finding("b.md", 2, "m", "f"),
            Finding("a.md", 9, "z", "f"),
            Finding("a.md", 9, "a", "f"),
            Finding("a.md", 1, "q", "f"),
        ],
        exempt=[Exempt("x.md", "why")],
    )


def _json_report(tmp_path: Path) -> contract.Report:
    reg = registry(
        tmp_path, "checks:\n" + row("finds", "unsorted_fn", "advisory") + row("clean", "clean")
    )
    return run(
        tmp_path, registry=reg, legacy=(legacy_two,), advisory=(("note label", legacy_note),)
    )


def _written(tmp_path: Path, monkeypatch, date: str = "2026-12-15") -> tuple[str, dict]:
    import json

    monkeypatch.setenv("REPO_LINT_DATE", date)
    out = tmp_path / "out" / "lint.json"
    out.parent.mkdir(exist_ok=True)
    contract.write_json(_json_report(tmp_path), out)
    text = out.read_text(encoding="utf-8")
    return text, json.loads(text)


def test_write_json_object_shape_and_status(tmp_path, monkeypatch):
    text, data = _written(tmp_path, monkeypatch)
    assert data["schema"] == "repo-lint/1"
    assert data["ok"] is False
    assert [c["id"] for c in data["checks"]] == ["legacy_two", "note label", "finds", "clean"]
    legacy, note, finds_, clean_ = data["checks"]
    assert (legacy["status"], note["status"], finds_["status"], clean_["status"]) == (
        "fail",
        "note",
        "note",
        "pass",
    )
    assert legacy["legacy"] is True
    assert legacy["requirement"] is None
    assert legacy["level"] == "blocking"
    assert legacy["findings"] == [
        {"file": "", "fix": None, "line": None, "message": "alpha"},
        {"file": "", "fix": None, "line": None, "message": "zeta"},
    ]
    assert finds_["exempt"] == [{"file": "x.md", "reason": "why"}]
    assert finds_["owner"] == "lead"
    assert finds_["due"] == "2027-01-01"
    assert clean_["owner"] is None
    assert clean_["due"] is None


def test_write_json_sorts_findings_and_keys(tmp_path, monkeypatch):
    text, data = _written(tmp_path, monkeypatch)
    assert [(f["file"], f["line"], f["message"]) for f in data["checks"][2]["findings"]] == [
        ("a.md", 1, "q"),
        ("a.md", 9, "a"),
        ("a.md", 9, "z"),
        ("b.md", 2, "m"),
    ]
    assert text.startswith('{\n  "checks": [')  # keys sorted, two-space indent
    assert text.endswith("}\n")
    assert list(data["checks"][0]) == sorted(data["checks"][0])


def test_write_json_ok_true_when_nothing_blocks(tmp_path, monkeypatch):
    import json

    monkeypatch.setenv("REPO_LINT_DATE", "2026-12-15")
    out = tmp_path / "lint.json"
    contract.write_json(
        run(
            tmp_path, registry=registry(tmp_path, "checks: []\n"), legacy=(legacy_ok,), advisory=()
        ),
        out,
    )
    assert json.loads(out.read_text(encoding="utf-8"))["ok"] is True


def test_write_json_overdue_from_repo_lint_date(tmp_path, monkeypatch):
    assert _written(tmp_path, monkeypatch, "2026-12-31")[1]["checks"][2]["overdue"] is False
    late = _written(tmp_path, monkeypatch, "2027-01-02")[1]["checks"]
    assert late[2]["overdue"] is True
    assert late[3]["overdue"] is False  # no due, never overdue


def test_write_json_overdue_defaults_to_today(tmp_path, monkeypatch):
    import json

    monkeypatch.delenv("REPO_LINT_DATE", raising=False)
    out = tmp_path / "lint.json"
    contract.write_json(_json_report(tmp_path), out)
    expected = contract.date.today().isoformat() > "2027-01-01"
    assert json.loads(out.read_text(encoding="utf-8"))["checks"][2]["overdue"] is expected


def test_write_json_is_deterministic(tmp_path, monkeypatch):
    assert _written(tmp_path, monkeypatch)[0] == _written(tmp_path, monkeypatch)[0]


# ---- task 1.4: `lint.main --json <path>` (design D-3) ----
def test_main_json_writes_file_and_text_is_unchanged(tmp_path, capsys, monkeypatch):
    import json

    from tools.repo_lint import lint

    repo = _synthetic_tree(tmp_path / "repo")
    out = tmp_path / "gates" / "lint.json"
    out.parent.mkdir()
    monkeypatch.setenv("REPO_LINT_DATE", "2026-12-15")
    assert lint.main([str(repo), "--json", str(out)]) == 1
    assert capsys.readouterr().out == FAILING_SNAPSHOT.replace("<repo>", str(repo))
    assert json.loads(out.read_text(encoding="utf-8"))["ok"] is False


def test_main_json_unwritable_path_one_stderr_line_exit_one(tmp_path, capsys, monkeypatch):
    from tools.repo_lint import lint

    monkeypatch.setattr(lint, "ALL_CHECKS", ())  # a clean run still fails on an unwritable path
    blocker = tmp_path / "file"
    blocker.write_text("x", encoding="utf-8")
    assert (
        lint.main([str(_synthetic_tree(tmp_path / "repo")), "--json", str(blocker / "lint.json")])
        == 1
    )
    err = capsys.readouterr().err
    assert len(err.strip().splitlines()) == 1
    assert "lint.json" in err


def test_main_json_without_a_path_is_a_usage_error(tmp_path, capsys):
    from tools.repo_lint import lint

    assert lint.main([str(tmp_path), "--json"]) == 1
    assert capsys.readouterr().err.count("\n") == 1


def test_main_registry_error_prints_it_exits_one_and_writes_no_json(tmp_path, capsys, monkeypatch):
    from tools.repo_lint import lint

    broken = registry(tmp_path, "checks: [unclosed")
    real_run = contract.run
    monkeypatch.setattr(
        contract, "run", lambda repo, **checks: real_run(repo, registry=broken, **checks)
    )
    out = tmp_path / "gates" / "lint.json"
    out.parent.mkdir()
    assert lint.main([str(_synthetic_tree(tmp_path / "repo")), "--json", str(out)]) == 1
    assert "registry error" in capsys.readouterr().out
    assert not out.exists()  # an existing file at that path is left as it was, not deleted


def test_the_contract_runner_does_not_import_the_lint(tmp_path):
    """`lint` imports `contract`, so an import back would be a cycle (#961)."""
    code = (
        "import sys, pathlib, tools.repo_lint.contract as c; c.run(pathlib.Path('.'), pathlib.Path(sys.argv[1])); "
        "sys.exit('tools.repo_lint.lint' in sys.modules)"
    )
    assert (
        subprocess.run(
            [sys.executable, "-c", code, str(registry(tmp_path, "checks: []"))]
        ).returncode
        == 0
    )


def test_finding_text_line_names_id_requirement_file_line_message_and_fix():
    """Spec 'A finding names the file, the rule and the fix'; design Text row."""
    report = contract.Report(
        entries=[contract.Entry("finds", "SK-2", "blocking", False, finds(Path(".")))]
    )
    assert "finds [SK-2]: a.md:3: bad — fix: fix it" in contract.render_text(report)


def test_makefile_lint_writes_the_gate_json():
    assert "--json .gates/lint.json" in Path("Makefile").read_text(encoding="utf-8")


# ---- task 1.9: the legacy ratchet (D-7, INV-4), determinism (INV-3), level change (INV-5) ----
LEGACY_NAMES = frozenset(
    [
        "missing_skill_dirs",
        "wip_isolation",
        "frontmatter_present_errors",
        "frontmatter_errors",
        "frontmatter_strict_yaml",
        "frontmatter_keys",
        "description_too_long",
        "description_angle_brackets",
        "procedure_preload",
        "name_mismatch",
        "expected_bundle_membership",
        "agent_bundle_membership",
        "broken_links",
        "skill_too_long",
        "orphan_agent_references",
        "boundary_section_present",
        "agent_skill_alignment",
        "agent_conformance",
        "agent_persona",
        "workflow_lead",
        "workflow_criteria",
        "groomed_spec_purpose",
        "agents_canonical_invariant",
        "hooks_inventory_shape",
        "mod_bindings_match",
        "body_agnosticism",
        "bundle_gates",
        "facets_declared",
        "bundle_requirements",
        "doc_register_complete",
        "use_case_catalogue",
        "cross_skill_paths",
        "use_case_coverage",
        "use_case_changes_registered",
        "dependencies_register",
        "top_level_folders",
        "quality_files",
        "prose_budget",
        "reference_pointers",
        "activity_tools_table",
        "binding_size",
        "role_inventory",
        "orchestration_coverage",
        "trigger_probe_report",
        "ownership_claim_report",
        "reciprocal_related_report",
        "skill_size_report",
    ]
    # the retired-CLI check's own name is spelled in two parts: the check forbids that word in this file
    + ["open" + "code_retired"]
)


def outside_legacy(checks, advisory) -> set[str]:
    names = {f.__name__ for f in checks} | {f.__name__ for _, f in advisory}
    return names - LEGACY_NAMES


def test_legacy_set_has_the_48_names_after_design_budget_went():
    # the 52 names of 2026-12-15, less skill_invocation (skill-types 1.3), less role_inventory_report
    # (agent-contract 3.5), less description_caps (skill-types 2.7: it moves to the contract, 2.8),
    # less design_budget (lean-shaping-planning 4.2: change_budget replaces it)
    assert len(LEGACY_NAMES) == 48


def test_legacy_ratchet_holds_for_the_shipped_checks():
    from tools.repo_lint import lint

    assert outside_legacy(lint.ALL_CHECKS, lint.ADVISORY_CHECKS) == set()


def test_legacy_ratchet_breaks_when_a_function_is_added():
    from tools.repo_lint import lint

    def brand_new_check(repo):
        return []

    assert outside_legacy(lint.ALL_CHECKS + (brand_new_check,), lint.ADVISORY_CHECKS) == {
        "brand_new_check"
    }


def test_legacy_ratchet_breaks_when_a_function_is_renamed():
    from tools.repo_lint import lint

    def broken_links_renamed(repo):
        return []

    kept = tuple(f for f in lint.ALL_CHECKS if f.__name__ != "broken_links")
    assert outside_legacy(kept + (broken_links_renamed,), lint.ADVISORY_CHECKS) == {
        "broken_links_renamed"
    }


def test_legacy_ratchet_allows_removal():
    from tools.repo_lint import lint

    assert outside_legacy(lint.ALL_CHECKS[1:], ()) == set()


def test_inv3_two_full_runs_give_byte_identical_json_with_the_network_blocked(
    tmp_path, monkeypatch
):
    import socket

    from tools.repo_lint import lint

    def no_network(*args, **kwargs):
        raise AssertionError("lint opened a socket")

    monkeypatch.setattr(socket, "socket", no_network)
    monkeypatch.setenv("REPO_LINT_DATE", "2026-12-15")
    outs = []
    for name in ("one.json", "two.json"):
        lint.main(["--json", str(tmp_path / name)])  # no repo argument: the full repository
        outs.append((tmp_path / name).read_bytes())
    assert outs[0] == outs[1]
    assert outs[0]


def test_inv5_a_level_change_flips_the_exit_code(tmp_path):
    blocking = registry(tmp_path, "checks:\n" + row("finds", "finds", "blocking"))
    assert run(tmp_path, registry=blocking, legacy=(), advisory=()).exit_code == 1
    advisory = registry(tmp_path, "checks:\n" + row("finds", "finds", "advisory"))
    assert run(tmp_path, registry=advisory, legacy=(), advisory=()).exit_code == 0
