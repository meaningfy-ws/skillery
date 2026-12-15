# Hand-over: roadmap-spine, after stage 1

## Done
Stage 1, PR 545: tasks 1.1 to 1.5 (`jsonschema` in the installs, `roadmap.schema.yaml`,
`tools/roadmap.py` with load, validate, waves, changes, position, appetite, starts-after copy;
`tests/test_roadmap.py`, 70 cases). Local gate `PASS make validate @47e53f5`. Review
correctness+design accepted=2 (D-11); the verifier passed the stage (verdict=pass).

## Decided since the PLAN
- D-8 base branch is `develop`. D-9 `jsonschema>=4.0`. D-10 the stage 1 API of `tools/roadmap.py`.
- D-11 review warnings 1 and 2 raised to Critical (accepted gaps scoped to the last run; one id
  namespace for initiatives and EPICs). All in `design.md` under Delivery decisions.

## Open
- Owner items: `tasks.md` OT-1 (validate the DECs and the four group names), OT-2 (the `@manual`
  render check), OT-5 (scenario sign-off), OT-4 (dates, later).
- Follow-ups under the floor: #547. Stage 2's `drift_errors` must read `Changes.errors` (an id both
  open and archived).
- `make validate` needs `npm ci` first, or the mods type check fails on `@types/node`.
- `initiative-flow` PR 544 also edits `skills/epic-planning/SKILL.md`: whichever merges second rebases.
- Lead: OT-3, `initiative-flow`'s `Starts after:` (recommended: after `roadmap-spine`, DEC-7).
- Later EPICs (DEC-9): `roadmap-dates`, `roadmap-projection`; entered as candidates in task 2.3.

## Next
Stage 2, task 2.1. Read first: `tasks.md` section 2 and `design.md` D-5 to D-11.

## Prompt
Act as the team lead. Deliver stage 2 of openspec/changes/roadmap-spine from handover.md.
