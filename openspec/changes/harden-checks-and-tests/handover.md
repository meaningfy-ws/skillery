# Hand-over: harden-checks-and-tests, after stage 2

## Done
Stage 2 (tasks 2.1 to 2.7; 2.3 removed): the tester's methods and the minimal test set (#389
items 1 to 7), PR #423, merged after this note with `gh pr merge --admin` by the developer's
grant (design D-66).

## Decided since the PLAN
D-66 (Prepare: authority, review set, tester no, the walk of D-50) and D-67 (findings, floor).

## Open
- After the merge, with the grant of D-66: close #389 with a comment (items 1 to 7 delivered,
  item 8 handed on) and open one issue for item 8, for the review-economy EPIC (task 2.7, D-61).
- `cosmic-python` is at 24,576 of 24,576 bytes: any later addition needs its own equal cut, or
  the owner's data-file choice (D-61).
- Under the floor in D-67, for a later pass: nine items, among them TC-15's crash-style
  helpers, TC-14 not covering Hypothesis and Schemathesis, and the overlap of `CHK-5` and
  `CHK-153`.
- Open issue #415 (merge only on green CI) is the conflict D-66 overrode for this stage.

## Next
By the order of D-62: `activity-test-profiles` stage 1 (documentation), from its own
`handover.md`; then this EPIC's stage 3 (the import-contract check) and the closing check
(task 3.12). Stage 3 needs the tester for proof 2: its lead records a `D-n` in Prepare (D-58),
using `evidence/tester-brief-before.md` as the old brief.

## Prompt
Act as the team lead. Deliver stage 3 of openspec/changes/harden-checks-and-tests from
handover.md, after activity-test-profiles stage 1 has merged.
