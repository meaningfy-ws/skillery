# Hand-over: prototype-first-workflow, after stage 4

## Done
Stage 4, task 4.1 (the proof: the frozen case rerun on the branch's bundles, `evidence/trial.md` beside `evidence/baseline.md`, the draft trace check run on the drafted model), PR #984, merged by the merge command after this note. Epic-end review (correctness, design): no Critical; eight Warnings under the floor, issue #979. Checker: unmet=0. Full gate PASS on head 8dc4d64 (make validate). All five measures pass; four defects found by the trial, none Critical, listed in issue #979.
Merged PRs of this EPIC: #959 (shaping), #974 (stage 1), #978 (stage 2), #981 (stage 3), #984 (stage 4). Every build box is ticked.

## Decided since the PLAN
Delivery decisions 1 to 5: stage 2 and stage 3 findings under the floor, red-run record cleared, stage 4 trial defects and epic-end review findings under the floor, issue #979 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
The close: write `evidence/acceptance-report.md` on feature/prototype-first-workflow and open the close PR `docs: prototype-first-workflow acceptance report`; never merge it before the owner answers. The report's demo is `evidence/trial.md`; the owner's run of the scenarios of `evidence/draft.feature` (reading the diagram where they work) is still to be done and goes under "Left open", with the four trial defects.

## Prompt
On feature/prototype-first-workflow: start on sonnet. Act as the team lead. Run the close of openspec/changes/prototype-first-workflow from handover.md.
