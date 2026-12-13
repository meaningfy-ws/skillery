# Hand-over: delivery-economy, after stage 1

## Done
Stage 1, PR #459 (draft, into `develop`; merged by the merge command after this note, once the
owner approves). Tasks 1.1 to 1.7 ticked. Rebased onto `develop` after #458. Gates on the last code
commit `ca662e13`: `make validate` green (pytest 1847 passed, 25 skipped; mods 745 + 310 passed),
`make validate-spine` green, `openspec validate --strict` valid. Review: two grouped runs (L1+L2,
L3+L4+L5), 24 findings, 2 accepted as Critical and fixed; the checker's verdict and the floor list
are in the PR body. Task 1.6's run is in `evidence/acceptance.md`.

## Decided since the PLAN
none (design.md, Delivery decisions). The two Critical re-labels are recorded in their commits
(`1ee2be1e`, `ca662e13`) and the PR body.

## Open
- **Merge of #459:** the owner approves; then `merge-on: ci` (skillery names no `merge-on` key).
- **P-0009 versus the new text:** `docs/rules/P-0009` (admin merge, skip CI) names no `merge-on:`
  key, so under this stage's rule skillery's default is `ci` until the rule PR of O-3 restates it as
  `merge-on: local-gates`. Recommended: write that rule PR next, before the next admin merge.
- **Checker, disputed:** under `local-gates` a CANCELLED job with no steps still counts as "never
  started". Options: (a) treat every CANCELLED check as red, one fixer and one full-gates run as a
  `D-n` (recommended: a person's cancel is not billing, and the design's error matrix says a
  cancelled run merges nothing); (b) keep it and add a test that justifies it; (c) follow-up issue.
- **Checker, stale wording:** `tests/features/epic-delivery.feature:118` still says
  "watch-and-merge command". Recommended: task 2.6, which already sweeps that file.
- O-2 (before 3.8) and O-4 (before 3.4): the owner decides.
- O-3's rule PR is not written.

## Next
Stage 2, task 2.1, once `workflow-engine` task 4.1 is on `develop`. Stage 2 was re-shaped on
`feature/delivery-economy-reshape` (three lenses, DEC-14 to DEC-20); that branch rebases onto this
one after the merge. Read first: `tasks.md` §2, `design.md` D-5 to D-7 as re-shaped.

## Prompt
Act as the team lead. Deliver stage 2 of openspec/changes/delivery-economy from handover.md, once
workflow-engine task 4.1 is on develop and the re-shape branch has merged. Commit and push freely;
ask me before merging. Bring O-2 and O-4 to me; do not decide them.
