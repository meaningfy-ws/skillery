# Hand-over: orchestrate-external-skills, after stage 2a

## Done
Stage 1 (1a PR #266, 1b PR #302): both forks registered, all 24 skills read in full.
2026-12-05: the remaining PLAN re-planned (D-28 to D-39, owner round, DEC-22 MEDIUM).
2026-12-13: independent clarity-gate run 5 failed at 8.7; the lead fixed its findings (owner:
"registered" as in D-11) and re-measured on `73721353`; run 6 passed at 9.0, its should-fix
findings closed (`evidence/clarity-gate.md`). Stage 2a (tasks 2.1, 2.2), PR #460:
`orchestration_coverage` and the `external-skills-install` render, OES-TC-6 to 18. Two grouped
reviews, no Critical, 15 findings under the floor (D-40); checker pass; demo accepted by the
owner (`evidence/acceptance-2a.md`); merged with `--admin` (D-41).

## Decided since the PLAN
D-17 to D-27 history (`evidence/delivery-log.md`); D-28 to D-39 (2026-12-05); D-11 "registered"
(owner, 2026-12-13); D-40 (one builder for 2a, its review floor); D-41 (`--admin` merge of #460).

## Open
- Follow-up (DEC-23): trim `design.md` (now about 38 KB) toward the MEDIUM budget of 12 KB.
- Gate run 6 minors left open: anchors (stage-1b conflicts, delivery log), no `@manual` scenario
  for the 2b demo, whether a `superpowers`-only column 3 earns a pointer line (D-13).
- PR #442 (D stage 2) merged on 2026-12-13, so D-30's signal holds: 2b can run whole.

## Next
Stage 2b at MEDIUM: task 2.8 (test first), 2.3, the eight references of 2.4 (the four of D-30 I-1
against D's merged review profiles), 2.5, 2.6, 2.7, then 2b's pull request. Read first: tasks.md §3, design.md D-9 to D-12 and D-28 to D-40, `specs/skill-orchestration/spec.md`,
both conflict files in `inputs/`, D's design D-3, D-5, D-30 and D-38.

## Prompt
Act as the team lead. Deliver stage 2b of openspec/changes/orchestrate-external-skills from
handover.md.
