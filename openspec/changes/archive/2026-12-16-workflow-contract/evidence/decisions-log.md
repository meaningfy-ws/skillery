# Decisions log: workflow-contract

## Shaping and planning

2026-12-15 · DEC-1 to DEC-17 · Shaped and the PLAN derived and gated (run 1 8.3 fail, run 2 9.0 pass); owner away, decisions by recommendation, to validate · `inputs/qa.md`.
2026-12-15 · DEC-12 · A lead decision after the plan attack; the cut next-session note went to the roadmap as a post-MVP candidate · R-0021, X-10.
2026-12-15 · DEC-14 · One mechanism by lead decision; the format and the dependency by the owner · X-11.
2026-12-15 · DEC-15 · Amends `lint-contract` D-1 with the `jsonschema` exception; the owner approved the dependency · X-11.
2026-12-15 · D-10 · The spec deltas were written by the planner, not a subagent · the lead forbade spawning in that session.
2026-12-16 · migration · Rewritten to the lean shape (`lean-shaping-planning` D-9): the status banner and the provenance tags moved here; slug anchors became short ids; the delivered tasks 1.1 to 1.8 keep one line each (the detail is in PR 573); `evidence/delivery-decisions.md` merged below · the skeletons of `plan-shapes.md`, the LARGE budget.
2026-12-15 · stage 1 · Delivered (PR 573, tasks 1.1 to 1.8); the review floor is issue 574 · the stage loop.
2026-12-16 · DEC-18 to DEC-22 · Re-shaped by owner decision: group C ("lint over the workflow contract": this EPIC, `dependency-lint`, the candidates `reference-sorting` and `phase-coverage`) merged into this EPIC as the main one; `dependency-lint` deferred with its folder kept; this EPIC takes re-audit 3.4 (the `requires` rendering) and the `loads` reach check; DEC-18 to DEC-22 by recommendation, to validate; the PLAN re-derived (stages 2 and 4 grow, stage 1 untouched), attacked and re-gated (run 1 8.6 fail, run 2 9.0 pass, `evidence/clarity-gate.md`); D-10 holds for the re-shape's deltas · `inputs/qa.md`, round 5.
2026-12-16 · DEC-23 · DEC-16's three post-MVP ids and `design-opponents` became one EPIC, `phase-opponents`; by recommendation, to validate · the lead, after the candidate merge.
2026-12-16 · merge · The lean migration (develop, `f21b789f`) was taken before the re-shape reached develop; the re-shape (`1ab93eaf`) was re-applied in the lean form while merging develop into `roadmap-lead`: banner history here, tags dropped, rejected options as "Not:", slug anchors as short ids · merging develop into `roadmap-lead`.
2026-12-16 · DEC-24 · Appetite LARGE → VERY LARGE: the faithful lean form is 41,932 bytes against the LARGE budget of 32,768 · the owner chose it over splitting the `requires` rendering out or a deferred lean pass.

## Delivery decisions

Taken by the lead by recommendation, the owner being away; the owner may overrule each. Stage 1 (PR 573). The ids D-9 to D-14 below are delivery ids and differ from `design.md`'s D-9 and D-10.

2026-12-15 · D-9 · Name-only override: a repository file whose only key is a string `name` loads as `{name, extends: name}` in `parseWorkflow`, so it overrides the default of that name · D-1: a name-only file passes. Not: drop the pin case. Undo: revert the `parseWorkflow` change and the `override: a name only` case.
2026-12-15 · D-10 · Review floor: no Critical finding; 3 warnings and 4 suggestions under the floor, in issue 574, none fixed here; the most material: the schema accepts `{name, gates}` without `extends`, which navigator rejects (INV-1 gap, untested) · the floor. Undo: fix per issue 574.
2026-12-15 · D-11 · Task 1.1 needed no change · `jsonschema` was already in `requirements-dev.txt` and `validate.yml`.
2026-12-15 · D-12 · One commit for tasks 1.4 to 1.6 · they edit the same three files.
2026-12-15 · D-13 · `tests/test_lint_contract.py` `_synthetic_tree` carries a minimal schema · the new `workflow_schema` row fails any tree without the schema file.
2026-12-15 · D-14 · Delivery decisions lived in `evidence/delivery-decisions.md`, not `design.md` · `design.md` was at the LARGE budget. Now in this log.
2026-12-15 · checker · Task 1.7's test takes its verdict from `parseWorkflow`, not `workflowError` directly; INV-5 names a test `override without the new keys loads` that does not exist under that name (covered by `workflow-schema.test.ts` and `test_workflow_schema.py`) · stage 1 check.

Stage 2 (PR 640).

2026-12-16 · D-15 · Review floor: no Critical finding; 3 warnings and 3 notes under the floor, in issue 641, none fixed here; later stages add to it · stage 2 review.
2026-12-16 · D-16 · One commit for tasks 2.1 to 2.5 · they edit the same check file, registry and tests; 2.6 to 2.8 one commit each; 2.9 is the PR body report, which passed (RISK-9 not triggered).
2026-12-16 · D-17 · Advisory `due` set to 2026-12-30 (stage 2 date plus 14 days, OQ-2) · the owner may change it.
2026-12-16 · D-18 · `workflow_refs_resolve` and the reach rule exceed their line estimates (about 187 and 52 lines against 60 and 25) · shared helpers and the source loader; no behaviour added.
2026-12-16 · checker · Pass, no unmet item; the 2.9 report summarises the nine validate runs instead of pasting them, a minor gap · stage 2 check.
2026-12-16 · D-19 · Stage 3 continued the unfinished edits of an earlier session (9 uncommitted workflow files, correct against tasks 3.1 to 3.9, five checks 0 findings); only task 3.2's `same_as` for `VERY LARGE` and `HUGE` was missing and was added, with the one test that read those entries raw (`epic-delivery-workflow.test.ts`) now reading the expanded set · undo: revert the stage 3 commit.
2026-12-16 · D-20 · Review floor, stage 3: no Critical, no Warning; 3 Info under the floor (the `as unknown as` cast in the test; devops `triage` and `check` chained linearly where D-6 mandates it and a later contract may want `when` branches; the inline `proponent`/`model` per phase, which the schema has no default for) · stage 3 review.
2026-12-16 · checker · Pass, items 1 to 4 met; the RISK-3 opponent-and-source list is the PR body report · stage 3 check.
