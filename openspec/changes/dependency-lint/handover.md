# Hand-over: dependency-lint, after the clarity gate (PLAN gated 9.0/10)

## Done
EPIC shaped (`proposal.md`, LARGE, DEC-1 to DEC-11); PLAN derived (`design.md` 15,951 bytes,
DEC-12 to DEC-14 now in the proposal (lean shape, 2026-12-16); `tasks.md`, 14 tasks in 3 stages); spec deltas `skill-dependencies`
(ADDED, 7 requirements) and `catalogue-governance` (MODIFIED "Bundles declare the bundles they
require"), written inline (DEC-12); `inputs/qa.md`; `evidence/clarity-gate.md` (readiness check
pass). Nothing committed.

## Decided
- The core of the bet already exists: legacy `bundle_requirements` (blocking) covers cycles, core
  and Delegates; it moves onto the check contract as three blocking checks (DEC-3).
- Measured: 0 cross-bundle hard edges, 39 skills with undeclared mentions, 14 upward Delegates
  edges; mentions and layers are advisory (DEC-4, DEC-7).
- The reference migration leaves this EPIC for `reference-sorting` and `phase-coverage` (DEC-5).
- `plugin.json` gets `dependencies` as `name@meaningfy-skillery`, core first (DEC-6); `CORE_BUNDLE`
  defined in `gen.py` to avoid an import cycle (D-5).

## Open
- Gate: run 1 8.5/10 fail (`gate-runner`), run 2 9.0/10 pass (planner, inline).
- Plan attack folded (`inputs/qa.md#round-2-plan-attack-folded`); DEC-14 is the lead's; 14 tasks.
- Owner items: DEC-2 to DEC-14 and the scenarios, the DEC-5 re-shape, OQ-1 (advisory `due`, DEC-14),
  OQ-2 (layer id), OQ-3 (install change approval and desktop check, RISK-1, RISK-2), OQ-4.

## Next
Commit the PLAN (lead); delivery once `skill-types` and `workflow-contract` are archived. Read
first: `proposal.md`, `design.md`, `tasks.md`, the cross-cutting decisions in the archived `economy-rules` inputs.

## Prompt
Start on sonnet (lead). Act as the team lead: deliver openspec/changes/dependency-lint stage by
stage per tasks.md once skill-types and workflow-contract are archived; one fresh session per
stage, from this file.
