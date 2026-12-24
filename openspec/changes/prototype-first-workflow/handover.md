# Hand-over: prototype-first-workflow, after stage 3

## Done
Stage 3, tasks 3.1 to 3.4 (the manual scenarios, the drafting step and `references/draft.md` in product discovery, the drafting allowance in the modelling skill, the build-lifecycle paragraph and the changelog line), PR #981, merged by the merge command after this note. Review (correctness, design): no Critical; three Major and four Minor under the floor, issue #979 (D-3). Checker: unmet=0. Full gate PASS on head 24539774 (make test, lint, build-docs, check-records, check-specs).
Merged PRs of this EPIC: #959 (shaping), #974 (stage 1), #978 (stage 2), #981 (stage 3).

## Decided since the PLAN
Delivery decisions 1 to 3: stage 2 Minor findings under the floor, red-run record cleared, stage 3 review findings under the floor, issue #979 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 4, task 4.1, the proof. Read first: tasks.md §4, evidence/case.md, evidence/baseline.md, evidence/draft.feature. Rerun the case unchanged with the branch's bundles, record the measures beside the baseline in evidence/trial.md, run the draft trace check on the drafted model. The baseline never asked for the case's two real examples; its transcript is local under ~/.claude/projects/-tmp-pfw-baseline-7cvWpK-repo. The owner's run of the scenarios of evidence/draft.feature is an after-the-fact check in tasks.md.

## Prompt
On feature/prototype-first-workflow: start on sonnet. Act as the team lead. Deliver stage 4 of openspec/changes/prototype-first-workflow from handover.md.
