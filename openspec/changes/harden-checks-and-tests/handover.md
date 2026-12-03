# Hand-over: harden-checks-and-tests, after stage 1

## Done
Stage 1, its prose side (tasks 1.7, 1.12, 1.14, 1.16), PR #422, merged after this note with
`gh pr merge --admin` by the developer's grant (design D-63). The tool side was PR #246.

## Decided since the PLAN
D-63 to D-65 (design.md, Delivery decisions).

## Open
- `cosmic-python` has 2 bytes free (`evidence/budget-1-12.md`). Stage 2's task 2.5 (rule 22 and
  item 10) must pay for itself with an equal cut, or the owner chooses the data file under
  `quality/` (D-52, D-61).
- Under the floor in D-65, for a later pass: seven reciprocal-Related advisories on
  `cosmic-python`, the `CHK-151` wording, three `tests/test_quality.py` tidy-ups, and the removed
  *The report* pointer.
- Open issue #415 (merge only on green CI) is the conflict D-63 overrode for this stage.

## Next
Stage 2 (the tester's methods and the minimal test set, #389), task 2.1. Read first: tasks.md §2,
design.md D-49 to D-62, specs/epic-delivery and specs/code-principles-governance.

## Prompt
Act as the team lead. Deliver stage 2 of openspec/changes/harden-checks-and-tests from
handover.md.
