# Comparison: own-code-tests, stage 1

## Task 1.2: the composite assertions split by Ruff's fix

Base `8ba70664`, `ruff 0.17.5`. Its files: the 106 test files whose key holds `PT018` in
`baseline.md` (none is one of the four of D-6). Command: `ruff check --select PT018 --fix
--unsafe-fixes <the 106 files>`, run until it fixed nothing (pass 1: `917 fixed, 64 remaining`;
pass 2: no fix), then `make format` (`26 files reformatted`). No test file was edited by hand.

| Count over the 106 files (D-4) | Before | After |
|---|---|---|
| Test functions | 3,224 | 3,224 |
| Asserted clauses | 6,591 | 6,591 |
| `assert` statements | 5,516 | 6,433 |
| `PT018` findings | 848 | 64 |

Per file: the number of test functions is equal in all 106, and the number of asserted clauses is
equal in all 106 (none fell, none rose). No file was put back by the error matrix. 98 test files
changed; 8 of the 31 below hold only findings Ruff does not fix and are unchanged.

`ruff.toml`: `PT018` left the key of 75 files, and 26 of those keys, left with no code, are deleted;
no key and no code is added (compared with the base by `tomllib`).

### `PT018` kept

No case of D-6: these 31 files (32 at planning) keep `PT018` in their key because Ruff offers no fix
for the findings left, and task 1.3 splits them by hand.

| File | `PT018` left | File | `PT018` left |
|---|---|---|---|
| `tests/test_architecture_coverage_text.py` | 1 | `tests/test_no_package_facts.py` | 1 |
| `tests/test_architecture_targets.py` | 3 | `tests/test_port_contracts.py` | 1 |
| `tests/test_artefact_governance_text.py` | 1 | `tests/test_portfolio_facts.py` | 1 |
| `tests/test_branch_closeout_adversarial.py` | 2 | `tests/test_portfolio_templates.py` | 2 |
| `tests/test_branch_tools_adversarial.py` | 3 | `tests/test_project_setup_templates.py` | 6 |
| `tests/test_bundle_pages_text.py` | 1 | `tests/test_project_specs.py` | 1 |
| `tests/test_conformance.py` | 4 | `tests/test_quality_adversarial.py` | 5 |
| `tests/test_dep_skills_adversarial.py` | 2 | `tests/test_quality.py` | 4 |
| `tests/test_derive_importlinter.py` | 2 | `tests/test_repo_lint_budget.py` | 1 |
| `tests/test_devops_templates.py` | 2 | `tests/test_rulebook.py` | 2 |
| `tests/test_external_skills_adversarial.py` | 1 | `tests/test_sales_assets.py` | 1 |
| `tests/test_lead_economy_text.py` | 2 | `tests/test_skill_inventory.py` | 1 |
| `tests/test_lead_precheck_adversarial.py` | 1 | `tests/test_stage_feed.py` | 1 |
| `tests/test_lead_without_orca_page.py` | 1 | `tests/test_test_suite_care.py` | 3 |
| `tests/test_mutate_changed.py` | 4 | `tests/test_use_case_form.py` | 1 |
| | | `tests/test_use_case_spec.py` | 3 |

### Comments the fix dropped

Ruff's fix is unsafe because it can drop a comment. A comparison of the comment tokens of each file
with the base finds seven comments gone, one per file, each a trailing comment of a split assertion.
The counts of D-4 do not see them, and this task edits no test by hand, so they are not put back here.

| File | Comment dropped |
|---|---|
| `tests/test_bundle_gen.py` | `# no settings left once the band went (D-13)` |
| `tests/test_linkml_neo4j_generators.py` | `# restriction named in a comment` |
| `tests/test_portfolio_facts.py` | `# the checks that need no git still flag` |
| `tests/test_roadmap_page.py` | `# an id may occur once` |
| `tests/test_scenario_cli.py` | `# access and refresh token` |
| `tests/test_session_retrospective.py` | `# counts are not doubled` |
| `tests/test_worktree_claim.py` | `# not "own": the pid is another process's now` |

## Task 1.3: the composite assertions Ruff left, split by hand

Base `9ef8bd8b`. Its files: the 31 files above, with 64 findings. Each composite is split by hand
into one `assert` per clause, in the same order. Every one of the 64 carried a message, which is why
Ruff offered no fix. The message is repeated on each clause, unchanged: it described the composite,
so a failure of any clause prints what it printed before. Then `make format` (no file changed).

| Count over the 31 files (D-4) | Before | After |
|---|---|---|
| Test functions | 1,074 | 1,074 |
| Asserted clauses | 2,677 | 2,677 |
| `assert` statements | 2,571 | 2,637 |
| `PT018` findings | 64 | 0 |

Per file: the number of test functions and the number of asserted clauses are equal in all 31. No
file was put back by the error matrix. 66 statements were added: 62 composites had two clauses and
2 had three.

`ruff.toml`: `PT018` left the 31 keys, and 13 of those keys, left with no code, are deleted; no key
and no code is added (compared with the base by `tomllib`). No key of a test file holds `PT018`.

### `PT018` kept

None: no case of D-6 arose in this stage.

### The seven comments put back (delivery decision D-4)

Each is back with its text unchanged. A comment that described one clause trails that clause; one
that described both clauses stands on its own line above them. The comment tokens of all 106 files
of the stage now equal those at `8ba70664`, the base of task 1.2.

| File | Comment | Place |
|---|---|---|
| `tests/test_bundle_gen.py` | `# no settings left once the band went (D-13)` | trails `assert "userConfig" not in nav` |
| `tests/test_linkml_neo4j_generators.py` | `# restriction named in a comment` | above the two `loan_block` assertions |
| `tests/test_portfolio_facts.py` | `# the checks that need no git still flag` | above the `PF-1` and `PF-6` assertions |
| `tests/test_roadmap_page.py` | `# an id may occur once` | above the two `id=` assertions |
| `tests/test_scenario_cli.py` | `# access and refresh token` | trails `assert final["scanned_tokens"] == 2` |
| `tests/test_session_retrospective.py` | `# counts are not doubled` | above the two sum assertions |
| `tests/test_worktree_claim.py` | `# not "own": the pid is another process's now` | trails `assert "stale claim of old" in r.stderr` |

## The suite, base and head (D-4)

`python -m pytest tests/ -q -n auto`, run by the lead on 2026-12-26.

| Commit | Collected | Passed | Skipped | Xfailed | Time |
|---|---|---|---|---|---|
| base `aa679509` | 6309 | 6241 | 45 | 23 | 282 s |
| head `0ebe62ff` | 6309 | 6241 | 45 | 23 | 266 s |

Equal: collected and passed are not lower, skipped is not higher.

`git diff --name-only aa679509 0ebe62ff` names only files under `tests/`, `ruff.toml`, `CHANGELOG.md`, this change's folder, and `docs/development/roadmap.html`, the page regenerated with each ticked box (delivery D-5).
