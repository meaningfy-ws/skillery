# Clarity gate runs

- run 1, 2026-12-22, 8.2/10, fail (independent reader; 12 gaps, answered below)
- run 2, 2026-12-22, 9.3/10, pass (self-scored by the planning session that wrote the PLAN, so not an
  independent score; INV-1 to INV-3 confirmed by the owner the same day)

## Run 1

2026-12-22, independent reader, 8.2 of 10: **fail**. Its gaps, and where each is answered:

| Gap | Answer |
|---|---|
| G1 INV-1 to INV-3 not confirmed | confirmed by the owner, 2026-12-22, `inputs/qa.md` |
| G2 a path that cannot break an invariant gave a reason | bare `none`, `design.md#invariants` |
| G3 `expectation` in no task, test or spec | optional; D-2, task 1.2, the spec delta |
| G4 the schema text not in the PLAN | `schema.md`, an anchor per task; 1.6 needs no `records.yaml` |
| G5 no exact skill text or cuts | `texts.md#architecture-skill`, six cuts |
| G6 no fixture rows, no steps for the eight states | `schema.md#sample-rows`, `acceptance-steps.md` |
| G7 no message or test for new ids and a driver's priority | D-8, tasks 1.1, 1.2, 1.4 |
| G8 an eight-column draft row fails on `kind` only | the error matrix, task 1.8 |
| G9 DEC-6 against `source-changes` D-6 | the owner's answer: a follow-up change after the archive writes the row; DEC-6, RISK-7 |
| G10 the fourth scenario leaned on the first | it states its own rows |
| G11 hand-overs described a future state | present facts, tasks with a trigger, `amendments.md` |
| G12 references with no anchor | anchors added; what is left is under run 2, item 12 |

## Run 2

2026-12-22, after the owner's second round, scored by the planning session that wrote the PLAN, so
weaker evidence than run 1. 9.3 of 10: **pass**, by its author's own reading.

| Criterion | Weight | Score | What is missing from 10 |
|---|---|---|---|
| Actionability | 0.25 | 9.5 | 2.13 edits a file that is not in the tree yet |
| Specificity | 0.20 | 9.5 | the impact lines are from grep, on a stale index |
| Consistency | 0.15 | 9 | the sample texts are in `evidence/`, a second place to keep right |
| Structure | 0.15 | 9 | the key decisions of the EPIC are dense prose |
| Disambiguation | 0.15 | 9.5 | some decisions stay marked assumed (DEC-7, DEC-8, part of DEC-4, DEC-5, DEC-9) |
| Reference clarity | 0.10 | 9 | see item 12 |

| Item | Result |
|---|---|
| 1 Actionable | pass |
| 2 Current | pass |
| 3 Single source | pass |
| 4 Decision, not wish | pass |
| 5 Prompt-ready | pass |
| 6 No future state | pass; what depends on another change is a trigger or a condition |
| 7 No fluff | pass |
| 8 Type identified | pass |
| 9 Anti-patterns placed | pass |
| 10 Test cases placed | pass: INV-1 to INV-3 confirmed by the owner; six paths each, a test per path, bare `none` |
| 11 Error handling placed | pass |
| 12 Deep links | pass with a remark: decisions of other changes are cited by change name and id, and a section of `inputs/qa.md` by its title, with no anchor |
| 13 No duplication | pass |
| 14 Necessary | pass; DEC-10 and its task were cut |
