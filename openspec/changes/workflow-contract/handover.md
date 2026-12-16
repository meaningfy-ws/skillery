# Hand-over: workflow-contract, after stage 4 (2026-12-16)

## Done
- Stage 1 (PR 573), stage 2 (PR 640) and stage 3 (PR 644), merged.
- Stage 4 (tasks 4.1 to 4.3), the PR merged by the merge command after this note: the five
  `workflow_*` rows of `tools/repo_lint/registry.yaml` are `level: blocking` (owner and due removed);
  `docs/development/mods.md`, `workflows.md` and `governance.md` describe the schema, the phase
  contract, the reach rule and the required bundles; the CHANGELOG has its line. `make validate` and
  `make validate-spine` green on the head commit; `make bundles` and `make skill-inventory` left no diff.
- Gate note: with `TMPDIR` on `/home`, `test_branch_census.py::test_exit_2_...` fails (git prints two
  lines across a filesystem boundary); it passes with the default `TMPDIR`. Not a regression.
- Not blocking, kept in `tasks.md` Open todos and the log: OQ-1, OQ-2, OQ-4, OQ-6, OQ-7, OQ-8,
  issues 574 and 641, the two `todo` ATTACK tests.

## Decided since the PLAN
No new decision in stage 4. Earlier: delivery D-9 to D-20, DEC-18 to DEC-23.

## Open
none

## Next
The EPIC close, in a fresh session: accept (the acceptance demo or its skip, `evidence/acceptance.md`),
docs current (`technical-writing`; the docs of stage 4 are written), then archive the change
(`spec-stewardship`). OQ-2 is moot once the rows are blocking; OQ-8 (the @manual install scenario)
stays with the owner before the next release.

## Prompt
On develop in the Orca worktree workflow-contract (or a fresh one off develop): run the EPIC close of
openspec/changes/workflow-contract from handover.md: accept, docs current, archive. One fresh session.
