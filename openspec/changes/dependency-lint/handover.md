# Hand-over: dependency-lint, DEFERRED (2026-12-16)

## Done
EPIC shaped (LARGE, DEC-1 to DEC-11); PLAN derived and gated 2026-12-15 (run 1 8.5 fail, run 2 9.0
pass, `evidence/clarity-gate.md`); spec deltas `skill-dependencies` and `catalogue-governance`.
Nothing delivered.

## Decided
- 2026-12-16, by owner decision: group C merged into `workflow-contract`; this EPIC deferred
  (`proposal.md#key-decisions` DEC-15). Moved there: the `loads` reach check (its task 2.6) and the
  rendered `dependencies` in `plugin.json` (its tasks 2.8 and 2.9, the fix for re-audit 3.4).
- Stays here: the reference graph, the three blocking checks replacing `bundle_requirements`, the
  three advisory checks, the anatomy view; `reference-sorting` and `phase-coverage` wait on it.

## Open
- The 9.0 gate no longer holds for the changed PLAN: re-derive and re-gate on resume (`tasks.md`,
  Open list).
- Owner items still open: DEC-2 to DEC-14, the DEC-5 re-shape, OQ-1, OQ-2, OQ-4 (OQ-3 moved with
  the rendering to `workflow-contract` OQ-5).

## Next
Nothing until `workflow-contract` is archived and the owner resumes this EPIC. Then a planning
session: read `proposal.md` DEC-15, `tasks.md` Open, `../workflow-contract/design.md` D-5, D-15.

## Prompt
Start on opus (planner). Act as the epic planner: resume openspec/changes/dependency-lint after
its DEC-15 deferral; re-derive the PLAN against develop and re-gate it.
