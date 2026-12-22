# Hand-over: architecture-coverage, acceptance report open

## Done
Acceptance report written, close PR #871 open (not merged).
Merged PRs of this EPIC: #868, #869.

## Decided since the PLAN
D-8, D-9, D-10, D-11 (evidence/decisions-log.md, Delivery decisions).

## Open
The owner's answer on PR #871: `accept architecture-coverage` or `reject architecture-coverage: <what is wrong>`.
The report marks one criterion failing today: `make check-records` in a new project, until a release holds the schema.

## Next
The accept step: the owner answers PR #871. On accept: add the verdict to evidence/acceptance.md, merge
PR #871, then the docs stage, the archive (recheck the task 2.12 trigger first; not triggered on
2026-12-22) and the close-out. Read first: evidence/acceptance-report.md.

## Prompt
On branch feature/architecture-coverage: Start on sonnet (guardrails §5). Act as the team lead. Take the owner's answer on PR #871 and finish the close of openspec/changes/architecture-coverage from handover.md.
