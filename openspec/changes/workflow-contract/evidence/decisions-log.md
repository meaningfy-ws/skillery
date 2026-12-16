# Decisions log: workflow-contract

## Shaping and planning

2026-12-15 · DEC-1 to DEC-17 · Shaped and the PLAN derived and gated (run 1 8.3 fail, run 2 9.0 pass); owner away, decisions by recommendation, to validate · `inputs/qa.md`.
2026-12-15 · DEC-12 · A lead decision after the plan attack; the cut next-session note went to the roadmap as a post-MVP candidate · R-0021, X-10.
2026-12-15 · DEC-14 · One mechanism by lead decision; the format and the dependency by the owner · X-11.
2026-12-15 · DEC-15 · Amends `lint-contract` D-1 with the `jsonschema` exception; the owner approved the dependency · X-11.
2026-12-15 · D-10 · The spec deltas were written by the planner, not a subagent · the lead forbade spawning in that session.
2026-12-16 · migration · Rewritten to the lean shape (`lean-shaping-planning` D-9): the status banner and the provenance tags moved here; slug anchors became short ids; the delivered tasks 1.1 to 1.8 keep one line each (the detail is in PR 573); `evidence/delivery-decisions.md` merged below · the skeletons of `plan-shapes.md`, the LARGE budget.

## Delivery decisions

Taken by the lead by recommendation, the owner being away; the owner may overrule each. Stage 1 (PR 573). The ids D-9 to D-14 below are delivery ids and differ from `design.md`'s D-9 and D-10.

2026-12-15 · D-9 · Name-only override: a repository file whose only key is a string `name` loads as `{name, extends: name}` in `parseWorkflow`, so it overrides the default of that name · D-1: a name-only file passes. Not: drop the pin case. Undo: revert the `parseWorkflow` change and the `override: a name only` case.
2026-12-15 · D-10 · Review floor: no Critical finding; 3 warnings and 4 suggestions under the floor, in issue 574, none fixed here; the most material: the schema accepts `{name, gates}` without `extends`, which navigator rejects (INV-1 gap, untested) · the floor. Undo: fix per issue 574.
2026-12-15 · D-11 · Task 1.1 needed no change · `jsonschema` was already in `requirements-dev.txt` and `validate.yml`.
2026-12-15 · D-12 · One commit for tasks 1.4 to 1.6 · they edit the same three files.
2026-12-15 · D-13 · `tests/test_lint_contract.py` `_synthetic_tree` carries a minimal schema · the new `workflow_schema` row fails any tree without the schema file.
2026-12-15 · D-14 · Delivery decisions lived in `evidence/delivery-decisions.md`, not `design.md` · `design.md` was at the LARGE budget. Now in this log.
2026-12-15 · checker · Task 1.7's test takes its verdict from `parseWorkflow`, not `workflowError` directly; INV-5 names a test `override without the new keys loads` that does not exist under that name (covered by `workflow-schema.test.ts` and `test_workflow_schema.py`) · stage 1 check.
