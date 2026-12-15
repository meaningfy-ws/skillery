# Clarity gate: initiative-flow

Appetite MEDIUM: attack and both gate runs inline by the planner (P-0006). `design.md` 12,269 bytes
(budget 12,288).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with findings F-a to F-d
  (`inputs/qa.md`), no-gos present, every key decision a `DEC-` (DEC-3 to DEC-13 by recommendation).
- Plan attack (inline), 2026-12-15, three counterexamples folded in: the assessment session's
  "merged branches" cleanup would delete an in-flight EPIC's branch after each stage merge (cleanup
  limited to archived EPICs, D-4, spec scenario); a fresh session could open on another branch (the
  Prompt names the branch, Prepare checks it, D-4, D-5, error row); "spine files only" contradicted the
  roadmap being a doc today (`openspec/` and the roadmap, D-1, DEC-1). Also a squash-merging repository
  cannot fast-forward (D-5, error row).
- run 1, 2026-12-15, 8.95/10, fail. Gaps: G1 the budget `epic-planning` shares with `roadmap-spine`
  unstated; G3 stage 1's branch command unstated; G4 the record file of the cross-check unnamed; G6 the
  Assessment-row and template edits had no test phrase.
- run 2, 2026-12-15, 9.1/10 on the four listed gaps (inline, gaps only), pass. Fixes: RISK-2 names
  the shared 1,591 bytes; D-5 `git switch -c <branch> origin/develop`; D-3 names the slicing record;
  D-7 adds "of archived epics" and "on <branch>:".

- run 3, 2026-12-15, stage 2 added by the owner (DEC-15 to DEC-17, D-9, tasks 2.1 to 2.5, INV-5,
  RISK-6, one spec requirement), inline on the new text only: 9.0/10, pass. Remaining gap accepted:
  RISK-6, Orca's `contains=` matching is assumed, checked by task 2.4 with a removal fallback. To fit
  the MEDIUM budget, examples, anti-patterns, two error rows and the open questions were shortened;
  D-1 to D-8 unchanged (stage 1 builds from them).

- run 4, 2026-12-15, DEC-18 added by the owner (task 2.6, one spec requirement, D-9 sentence),
  inline on the new text only: 9.0/10, pass. Goals section and one anti-pattern row dropped for the
  budget.

Scenario sign-off by the owner: skipped (R-0033); the scenarios are the spec deltas' `#### Scenario:`
blocks and `tests/features/initiative-flow.feature` (task 1.6).
Accepted gaps: none.
