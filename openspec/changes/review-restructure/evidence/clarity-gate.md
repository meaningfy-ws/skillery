run 1, 2026-12-13, 7.7/10, fail (one fresh subagent: attack and score, as P-0006 sets for LARGE)
run 2, 2026-12-13, 9.2/10, pass (inline, gaps of run 1 only, scored by the author of the fixes)

The spec deltas were written by one subagent, as P-0006 sets at LARGE, and corrected inline after
run 1. The developer signed off the four proofs of T-3 on 2026-12-13, which also closes the
sign-off left open by `delivery-economy`.

## Scores

| Criterion | Weight | Run 1 | Run 2 |
|---|---|---|---|
| Actionability | 0.25 | 8 | 9 |
| Specificity | 0.20 | 7.5 | 9.5 |
| Consistency | 0.15 | 7 | 9 |
| Structure | 0.15 | 9 | 9.5 |
| Disambiguation | 0.15 | 7 | 9 |
| Reference clarity | 0.10 | 7.5 | 9.5 |

Run 1 failed items 1, 2, 3 and 12, item 10 partly (no `@manual` tag); run 2 passes all 13.

## Run 2: the gaps of run 1

| Gap | Closed by |
|---|---|
| 1. `role=late` lines never reach the digest (confirmed: `RESULT_RE` has no `late` role) | D-5 *Late Criticals*; T-1 and task 1.2 add `session_digest.py`; T-2 case |
| 2. The risk flag is lost (confirmed: the mark event stores no risk field) | D-5: read from the mark event's stored line text, so no new digest field |
| 3. Late lines with equal counts and different sources collapse | D-5: keyed on source, in rounds and in the twin rule; delta scenario; T-2 case |
| 4. The epic of an evidence file, the files read, fenced lines | D-5 *Evidence files*: the folder holding `evidence/`, the archive prefix stripped, fences ignored; delta scenario |
| 5. This EPIC's record mixes old and new ids | D-5 *Old ids*: groups split into the new ids; RISK-10; delta scenario |
| 6. "Ceiling 1 per stage, 2 at the epic end" is impossible | D-3 and T-2: 1, 2 from MEDIUM up, 3 on a risk; RISK-11 accepted, as `delivery-economy` RISK-14 |
| 7. `smallAdded` can disagree with the lead's count | D-2: same `--numstat`, uncapped; the lead's count rules; T-6 row; T-2 cases |
| 8. T-1 missed `lib/state.ts` and the caller | T-1, D-3 (`register.tsx` today, re-read in task 2.1), task 2.2 |
| 9. Stale references (`D-14`, `model-matrix.json`, missing anchors, "(if any)") | T-2, T-3, T-6 cite D-4; `role-inventory.json`; tasks 1.4, 2.8, 3.2 anchored; `supply-chain.md` kept as a level |
| 10. D-4's "nowhere else" against task 2.5 | D-4 names the agent, its feature and the delta |
| 11. `exclude` undefined | D-2: optional, `^[^/]+/$`, absent or empty counts every line; T-2 and T-6 rows |
| 12. When a Critical is late, who names its lens, Criticals after the check | D-5 definition and lens rule; D-8 before and after the check; epic-delivery delta; T-6 row |
| 13. A miss in a skipped stage fires nothing | `SKIP MISS` (D-5, D-6, delta scenario, T-6 row, task 3.1) |
| 14. RISK-9 missed two sibling edits | RISK-9 names `flow-delivery` `stage-loop.md` and `evidence-scope` `stage-check` |

Also closed, from run 1's unexpected findings: the reviewer form is `lens=<correctness|design|security>`;
the deltas' decision ids name their change; recall is per epic and lens in delta and design alike;
`stage-check`'s *Read* section adds the PR body (D-8, task 2.6); D-6's issue per miss is dropped as
beyond DEC-8, the default changes only by a later EPIC reading the records.

Run 1's open questions, settled in the PLAN: a miss changes only the EPIC that saw it (D-6, DEC-8);
this EPIC's record is reported in the new ids (D-5); the navigator's ceiling of 2 is accepted
(RISK-11).
