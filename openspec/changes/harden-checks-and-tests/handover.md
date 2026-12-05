# Hand-over: harden-checks-and-tests, after stage 3

## Done
Stage 3 (tasks 3.1 to 3.3, 3.7 to 3.10; 3.4 removed, 3.5 and 3.6 dropped): the import-contract
check, PR #430, merged with `gh pr merge --admin` after this note by the owner's grant (D-68).
Proofs 2 and 3 are in `evidence/tester-report.md` and `evidence/sample-project.md`.

## Decided since the PLAN
D-68 (Prepare: authority, review set, tester yes, sample project, task 3.12 deferred), D-69
(import-linter pin 2.16), D-70 (findings and floor).

## Open
- After the merge, within D-68's grant: comment on #391 that the per-EPIC contract judgement left
  this EPIC and is the review-economy EPIC's to decide (task 3.10, D-57).
- The import-linter pin stays at 2.16 until `linkml` allows `click>=8.2` (D-69).
- `project-setup` is at 24,546 of 24,576 bytes; any addition needs its own equal cut (D-47).
- Under the floor in D-70, for a later pass: nine items, among them the `domain` and `models`
  layer names, `domain-no-io` in the multi-component switch, and the unchecked layers inside
  `commons/`.
- D-58's acceptance for proof 2 was met only after the sort: the new brief still wrote four R2
  properties that TC-07 already proves (`evidence/tester-report.md`).
- Open issue #415 (merge only on green CI) is the conflict D-68 overrode for this stage.

## Next
Task 3.11, the acceptance demo with the owner: the three proofs of DEC-15, verdict in
`evidence/acceptance.md`. Then task 3.12, the programme's closing check (D-68), then the docs
decision (`evidence/docs-owed.md`) and the archive. Read first: `tasks.md` §3 (3.11, 3.12),
`design.md` D-13, D-58, D-68, D-70, and `evidence/`.

## Prompt
Act as the team lead. Close openspec/changes/harden-checks-and-tests from handover.md: the
acceptance demo (task 3.11), the closing check (task 3.12), the docs decision and the archive.
