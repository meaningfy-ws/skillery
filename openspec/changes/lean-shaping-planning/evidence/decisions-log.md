# Decisions log: lean-shaping-planning

## Shaping and planning

## Delivery decisions

2026-12-16 · D-13 · `tools/migration_facts.py` prints the checklist; the migrator saves it with `> evidence/fact-checklist.md` · tasks 1.4 says the tool only reads, D-9 says it writes the file; printing keeps it read-only and the file still lands. Undo: add an `--out` option.
2026-12-16 · D-14 · One module owns the id grammar and the forms that define an id, including a bold run that starts with the id (`**D-1 Title.**`, an anchored `<a id="d-1"></a>**D-1 …**`); `plan_lint` and `migration_facts` both import it · stage 1 review, Critical: the fact check missed most real `D-` definitions, so a migration could drop them and exit 0 (INV-2). Undo: revert the fix commit.
2026-12-16 · D-15 · The stage review's findings below Critical go to #613, resolved before task 3.10 makes the checks blocking · the floor fixes only Criticals; these would become false positives once blocking. Undo: close #613.
2026-12-16 · D-16 · Task 2.2's probes are one clarity-gate positive and one near-miss in `tests/trigger_probes.yaml`, and `tests/test_gate_text.py` checks the agents' text; the file holds skill probes only, so no agent probe is added · `tests/trigger_probes.yaml` lists skills and the gate-runner description changed only by dropping the count. Undo: add agent probes when the file takes agents.
2026-12-16 · D-17 · Task 3.2 adds no trigger probe: `tests/trigger_probes.yaml` holds skill probes only (D-16), and the planner's goal names `explore` to `propose` then `design` to `revise` because `agent_iteration_contract` rejects a goal spanning the whole workflow · the lint and the probe file fix both. Undo: add agent probes when the file takes agents.
2026-12-16 · D-18 · Issue #613 is resolved before 3.10: items 1 to 4 are fixed in `plan_shape.py` with tests (`change_budget` now checks only folders holding `design.md` or `tasks.md`), item 2 by one stated citation form in `plan-shapes.md`; item 5 (duplicated parsing) goes with `design_budget` at task 4.2 · the duplication disappears when 4.2 deletes the old check. Undo: reopen #613.
2026-12-16 · D-19 · The pending list of task 3.10 holds the 12 active changes but this one, as written · D-2. Undo: delete the list and fix the changes it names.
