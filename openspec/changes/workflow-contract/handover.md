# Hand-over: workflow-contract, after the clarity gate (PLAN gated 9.0/10)

## Done
EPIC shaped (`proposal.md`, DEC-1 to DEC-17) and PLAN derived (`design.md`, `tasks.md`, 25 tasks in
4 stages), spec delta for `workflow-definitions`, `inputs/qa.md`. Plan attack folded (round 3);
gate run 1 8.3/10 fail (`gate-runner`), run 2 9.0/10 pass (planner, inline;
`evidence/clarity-gate.md`). Nothing committed.

## Decided since the PLAN
- Lead decision A: `jsonschema` stands, no fallback; DEC-15 amends `lint-contract` D-1.
- Lead decision B: the phase-exit note is cut (DEC-12); the `session-navigation` delta is removed.
- Attack findings 5 to 12 folded: DEC-3, DEC-8, DEC-13 (SK-5), DEC-16, DEC-17.
- Gate gaps fixed: invariants write paths, three worked examples, D-6 judgement words replaced by
  per-file lists in `tasks.md` 3.1–3.9, id legend and anchors.

## Open
- For the lead's roadmap: `devops-opponents` (DEC-16; the devops phases with no opponent source),
  needed before task 4.1 (RISK-6). `release-opponents`, `docs-opponents` and `next-session-note`
  are in `docs/development/roadmap.md#after-the-mvp-candidates-no-proposal-yet`; the
  `next-session-note` seeds are the plan attacker's findings 2, 3 and 4 on this PLAN (failure modes
  of the note, the `sameSession` offer input and the `session:next` warning), A-1 (`NavState.offer`
  may have no reader) and X-10.
- Owner answers applied (X-11, X-12; `inputs/qa.md` round 4): schema in YAML, `jsonschema`
  approved (OQ-3, OQ-5 closed), no model spend.
- Owner items: OQ-4 (DEC-2 to DEC-17, scenarios), OQ-6
  (opponent lists, DEC-16 ids), OQ-2 (advisory `due` dates, A-2).

## Next
Commit the PLAN (lead), then delivery after `lint-contract` is archived. Read first: `proposal.md`,
`design.md`, `tasks.md`, `../economy-rules/inputs/cross-cutting-decisions.md`.

## Prompt
Start on sonnet (lead). Act as the team lead: deliver openspec/changes/workflow-contract stage by
stage per tasks.md once lint-contract is archived; one fresh session per stage, from this file.
