# Hand-over: generated-views, stage 4 in progress

<!-- Five headings, nothing else. Point, never copy: decisions stay in the log.
     Saved as openspec/changes/<change-id>/handover.md, the last commit of the stage's PR. -->

## Done
Stage 4, tasks 4.1 to 4.3 built and ticked (commits f49e52c9, 0b19cd18, 42169280); full gates green on the head commit (`make validate`, log `.gates/stage4.log`). Review set, checker and merge not yet run.
Merged PRs of this EPIC: #883 (stage 1), #888 (stage 2), #892 (stage 3).

## Decided since the PLAN
D-18, D-19 (evidence/decisions-log.md, Delivery decisions).

## Open
Task 4.4 waits for `artefact-governance` stage 4 (the registry, `artefacts.csv`) to be merged into `develop`; it is not yet. Clears when that PR is merged: then add the two D-11 registry rows to the 4.3 changelog line, do 4.4, run the epic-end review and the checker, and merge.

## Next
Stage 4, task 4.4, once the artefact-governance registry is on `develop`. Read first: tasks.md §4, design.md D-11.

## Prompt
On feature/generated-views: Start on sonnet (guardrails §5). Act as the roadmap lead. Finish stage 4 of openspec/changes/generated-views from handover.md.
