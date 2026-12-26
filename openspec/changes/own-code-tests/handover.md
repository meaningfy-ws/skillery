# Hand-over: own-code-tests, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.3), PR #1102 (merged by the merge command after this note).
Merged PRs of this EPIC: none before it. Gate: make validate PASS on ed3dd100.

## Decided since the PLAN
D-1 to D-10 (evidence/decisions-log.md, Delivery decisions). Floor-rejected findings: issue #1103.

## Open
none

## Next
Stage 2, task 2.1. Read first: tasks.md §2, design.md D-5 (row TID251), D-6, D-7, INV-2, evidence/baseline.md.
Six test files keep PT018 after D-6 case 3 (evidence/compare-1.md, Fix 1); the builder checks case 3 in each task from its own `-rs` run (D-9).
The worktree needs `make worktree-setup` and `npm ci --prefix docs` once. The roadmap page is regenerated in each commit that ticks a box (D-5, D-10).
The owner said on 2026-12-26 that a colleague works on this repository in parallel: fetch and merge origin/develop before the gates and again before the merge command.

## Prompt
On feature/own-code-tests: Start on opus. Act as the roadmap lead: deliver stage 2 of openspec/changes/own-code-tests from handover.md.
