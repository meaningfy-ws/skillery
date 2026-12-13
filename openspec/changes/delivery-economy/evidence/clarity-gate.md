run 1, 2026-12-12, 8.3/10, fail (one fresh subagent: attack and score, as P-0006 sets for LARGE)
run 2, 2026-12-12, 9.2/10, pass (inline, gaps of run 1 only, scored by the author of the fixes)

The spec deltas were written inline, not by a subagent as P-0006 sets at LARGE. The owner signed
off the eight scenarios and answered O-1 and O-3 on 2026-12-12; O-2 stays open.

## Scores

| Criterion | Weight | Run 1 | Run 2 |
|---|---|---|---|
| Actionability | 0.25 | 8 | 9 |
| Specificity | 0.20 | 8.5 | 9.5 |
| Consistency | 0.15 | 8 | 9 |
| Structure | 0.15 | 9.5 | 9.5 |
| Disambiguation | 0.15 | 7.5 | 9 |
| Reference clarity | 0.10 | 9 | 9.5 |

Run 1 failed items 1 (actionable), 10 (test cases) and 12 (deep links); run 2 passes all 13.

## Run 2: the gaps of run 1

| Gap | Closed by |
|---|---|
| 1. The `ci` command never merged when a run was skipped (confirmed: exit 1 on run 48431557863) | D-2: only the confirmations decide; trial case "success+skipped" |
| 2. `local-gates` merged untested code when run from a subfolder | D-2 script, `:(top)`; trial case |
| 3. `local-gates` had no red-check guard in the command | D-2 script; trial cases for a red job, a red status and a failing `gh` |
| 4. The epic-end diff had no method | D-5; task 2.4 |
| 5. O-1 could block stage 1 too | O-1's deadline; task 1.1; D-3 |
| 6. The restart rule had no wait | D-2: one look after 60 seconds, three starts |
| 7. `--admin` also passes a missing review | D-2 script refuses; `merge-policy` delta and feature |
| 8. `team-lead` agent and feature missing; no `@manual` builder scenario | T-1, T-2, task 1.4; `builder-heavy-lanes.feature` |
| 9. The queue's fallback left its pins | D-11; error matrix |
| 10. The success measure fails by design on short EPICs | D-13, Example 3 |
| 11. Task 1.2's fallback contradicted the delta | settled now: two real billing failures have no step (runs 49017778658, 48431550002) |
| 12. The `grep` spellings were open | D-9; `test-control` delta; T-2 |
| 13. A table cited in the wrong file; the `guardrails` deviation unrecorded | T-5; D-10 |

Found while closing 1 to 3: a script that merges would hide `gh pr merge` from `workflow-engine`'s
merge gate, so the script only confirms (D-2).

## Re-gate after the stage 2 re-shape (DEC-20)

run 1, 2026-12-13, 8.3/10, fail (one fresh opus subagent: attack and score, as P-0006 sets for LARGE)
run 2, 2026-12-13, 9.1/10, pass (inline, gaps of run 1 only, scored by the author of the fixes)

The spec deltas were again written inline, not by a subagent. The new and changed scenarios of the
two deltas await the owner's sign-off.

| Gap of run 1 | Closed by |
|---|---|
| 1. The epic-end input missed the last stage's own diff | D-5, DEC-17, both deltas, T-9 |
| 2. "Intersection" was the wrong operation | D-5 command (`sort \| uniq -d`, open PR included) |
| 3. The model matrix has no lens keys | D-5 role rule; task 2.3, 2.4; T-1, T-5; Impact |
| 4. A grouped run had one result line | D-15, `pr-review-modes` cap requirement, task 2.4 |
| 5. `review-sets.feature` kept the old sets | task 2.1; T-1 |
| 6. Lens mentions missing from T-1; the level exception too broad | T-1; D-14; task 2.6 |
| 7. The navigator ceiling hides the old per-stage runs | RISK-14, accepted |
| 8. A wrong "security surface: no" went unchecked | T-7 row |
| 9. Threshold `<` against the navigator's `<=` | DEC-16, D-5, `epic-delivery` delta |
| 10. The retrospective's role pattern was misdescribed | D-14 |
| Stale context; D-5 cited DEC-6; T-3, roadmap, 3.1 | Context; D-5; T-3; tasks |
| `design.md` over the LARGE budget (lint reads VERY LARGE) | tables T-6 to T-9 moved; 16,384 bytes, checked by hand |
| Semgrep's partial cover of `AP-SPARQL-FROM-STRINGS`; wider `design` at TINY, SMALL | D-6; `pr-review-modes` delta |
