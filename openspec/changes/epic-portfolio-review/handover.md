# Hand-over: epic-portfolio-review, after planning

## Done
Shaping, then planning, 2026-12-16 (nothing committed by either session): `proposal.md` (DEC-1 to
DEC-16, RISK-1 to RISK-5), `inputs/`, spec deltas `epic-portfolio-review` and `epic-shape`;
`design.md` (D-1 to D-11, INV-1 to INV-5, RISK-6 to RISK-9), `tasks.md` (3 stages, 21 tasks),
`inputs/approvals.md` (empty table). Gate: run 1 8.9, run 2 9.2, pass (`evidence/clarity-gate.md`).

## Decided since the PLAN
None yet. The PLAN corrects the EPIC in `design.md#d-11`: (a) the review advises the commit, it
does not commit; (b) spec deltas carry DEC-16; (c) DEC-8's skips gain PF-3; (d) the *without* arm
is the traced session scored by hand; (e) per cluster a shaping, then a planning subagent.

## Open
- Owner: OQ-1 validate DEC-1 to DEC-16, INV-1 to INV-5 and D-11, sign off the scenarios; OQ-2 an
  approval row for the *with* arm, or "not run".
- Lead: OQ-3 the roadmap entry; OQ-4 the `scenario-runner` and `commercial-portfolio` headers.

## Next
Stage 1, task 1.1: `history.json`, `replay.py` and their tests. Read first: `tasks.md` stage 1,
`design.md#d-1`, `#d-9`.

## Prompt
Start on opus (guardrails §5). Act as the team-lead of stage 1 of
openspec/changes/epic-portfolio-review: read handover.md and tasks.md, load epic-delivery, and follow
its stage loop from task 1.1. No model runs.
