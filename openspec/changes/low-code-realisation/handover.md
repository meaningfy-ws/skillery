# Hand-over: low-code-realisation, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.6, and 2.0), PR #975 (merged by the merge command after this note).
Merged PRs of this EPIC: #958 (plan).

## Decided since the PLAN
See the Delivery decisions of evidence/decisions-log.md: the continue decision after the round-trip trial, the order of the baselines, the parallel split, the review and tester results, the platform.toml additions, the port fix and the format of the two shared snapshot files.

## Open
none

## Next
Stage 2, task 2.2. The task branches for 2.1, 4.2, 4.4 and 4.5 are already merged into `feature/low-code-realisation`; 2.2 to 2.4 (one builder), 3.1 (n8n), 3.2 (Appsmith) and 3.3 (NocoDB) are built on task branches `costezki/task-low-code-realisation-<n>` and merge into it one at a time, each with its own tests. Read first: tasks.md section 2, design.md on the tool, the secret gate and what `load` refuses, evidence/roundtrip.md.

## Prompt
On feature/low-code-realisation: Start on sonnet. Act as the roadmap lead; follow skills/epic-delivery/references/roadmap-lead.md for openspec/changes/low-code-realisation from handover.md.
