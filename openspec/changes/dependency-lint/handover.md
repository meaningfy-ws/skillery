# Hand-over: dependency-lint, parked (2026-12-16)

## Done
EPIC shaped (`proposal.md`, LARGE, DEC-1 to DEC-11, DEC-12 to DEC-14 from planning); PLAN derived
and gated 2026-12-15 (run 1 8.5 fail, run 2 9.0 pass, `evidence/clarity-gate.md`; 14 tasks in 3
stages, at `1ab93eaf`); spec deltas `skill-dependencies` (ADDED, 7 requirements) and
`catalogue-governance` (MODIFIED "Bundles declare the bundles they require"), written inline
(DEC-12). Nothing delivered.

## Decided since the PLAN
- 2026-12-16, by owner decision: group C merged into `workflow-contract`; this EPIC parked (DEC-15).
  Moved there: the `loads` reach check (its task 2.6) and the rendered `dependencies` in
  `plugin.json` (its tasks 2.8 and 2.9, the fix for re-audit 3.4).
- Stays here: the reference graph, the three blocking checks replacing `bundle_requirements`, the
  three advisory checks, the anatomy view; `reference-sorting` and `phase-coverage` wait on it.

## Open
- The 9.0 gate no longer holds for the changed PLAN: re-derive and re-gate on resume (T-1 under
  Open in `proposal.md`).
- Owner items still open: DEC-2 to DEC-14, the DEC-5 re-shape, the open questions in T-4 (the
  install approval moved with the rendering to `workflow-contract` OQ-5).

## Next
Nothing until `workflow-contract` is archived and the owner resumes this EPIC. Then a planning
session: read `proposal.md` (DEC-15, Open), the PLAN at `1ab93eaf`, `workflow-contract` D-5 and
D-15.

## Prompt
Start on opus (planner). Act as the epic planner: resume openspec/changes/dependency-lint after
its DEC-15 deferral; re-derive the PLAN against develop (the gated one is at 1ab93eaf) and re-gate it.
