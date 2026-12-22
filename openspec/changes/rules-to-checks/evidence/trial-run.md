# Trial run: `rules-to-checks` task 4.1

Run 2026-12-22 on this repository (D-9): the 208 tracked Python files of `tools/`, `tests/` and the
skills' `scripts/`, one rule at a time, `semgrep scan --metrics=off --config
quality/semgrep/report-only/<rule>.yaml <files>` (Semgrep 1.185.0). A directory scan skips `tests/`
by default, so the files were named. Findings were read in the source.

| Rule | Before | After the fixes | Verdict |
|---|---|---|---|
| `mfy-test-without-assert` | 50 | 15 | 35 false, 15 true |
| `mfy-skip-without-issue` | 23 | 15 | 8 false, 15 true |
| `mfy-model-not-on-strict-base` | 2 | 2 | 2 true |
| `mfy-model-copy-update` | 0 | 0 | silent |
| `mfy-contract-violation-caught` | 0 | 0 | silent |
| `mfy-adapter-built-in-service` | 0 | 0 | silent, never matched a real file: kept report-only (D-12) |
| `mfy-io-in-domain` | 0 | 0 | silent, never matched a real file: kept report-only (D-12) |

## `mfy-test-without-assert`
- False (35): a test whose assertion sits in a named helper (`_check_phase_lines`, `_expect_hit`,
  `refused`, `_exits_2_in_one_line`, `check_schema`). Fix: a call of a name starting `assert`,
  `expect`, `check`, `verify`, `refus` or `exit`, with an optional leading `_`, counts as an
  assertion; `# ok:` cases `test_named_check_helper`, `test_named_expect_helper`,
  `test_named_refusal_helper`, and a `# ruleid:` case for an unnamed helper.
- True (15): a test that asserts nothing: "must not crash" tests (`test_quality_adversarial.py`
  473, 674, 680, 686, 692; `test_repo_lint_negative.py` 570; `test_branch_tools_adversarial.py` 422;
  `test_workflow_criteria_adversarial.py` 122), set-up-only or load-only tests
  (`test_devops_templates.py` 33, `test_scenario_layout.py` 72, `test_langfuse_route.py` 20,
  `test_lead_precheck_adversarial.py` 152, 157, `test_linkml_neo4j_integration.py` 147) and a
  skip-only placeholder (`test_scenario_approvals.py` 189). Rule 17 asks for an assertion or a
  reasoned suppression.

## `mfy-skip-without-issue`
- False (8): a runtime `pytest.skip(...)` inside an `if` or an `except`, which skips for a tool or
  condition the machine lacks (root, an absent file, Hypothesis, a Neo4j edition); rule 14 exempts
  it. Fix: `pattern-not-inside` an `if` and a `try`/`except`; two `# ok:` cases.
- True (15): `xfail` marks in `test_branch_tools_adversarial.py` with a reason and no link.

## `mfy-model-not-on-strict-base`
True (2): `Customer` and `Order` in a review scenario's input
(`tests/scenarios/.../misplaced-contract/input/orders/models/order.py`) sit on `BaseModel` by
design, as test data. The rule was right, and D-12 now excludes `**/tests/**`, so they are silent.

## Silent rules
No `model_copy(update=)`, no caught `ViolationError`, no adapter built in a service and no I/O in a
domain module exists in this repository (it has no `domain/` or `services/` layer). Silence proves
no false positive, not recall; the fixtures prove recall. A rule that never matched a real file is
not proven (DEC-7, RISK-6): `mfy-adapter-built-in-service` and `mfy-io-in-domain` stay in
`report-only/` until a project with those layers runs them (D-12). Only five rules end in `rules/`.

## Rule gaps taken (D-7)
H1, a tuple with `ViolationError` anywhere, and M1, `BaseModel` anywhere in the bases: both fixed
with a `# ruleid:` case. M2 to M4 stay unchanged: no finding on the trial reached them.

## Close
No rule is left report-only for a false finding: every false one was fixed and re-run.
