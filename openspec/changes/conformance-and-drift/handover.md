# Hand-over: conformance-and-drift, at the close

## Done
All build stages merged: PRs 810, 812, 816. The close builder wrote `evidence/acceptance-report.md`, ran the acceptance demo (all criteria pass), settled the D-2 carry (spec deltas shortened, `openspec validate conformance-and-drift --strict` valid, D-9) and opened the close PR 818 (`docs: conformance-and-drift acceptance report`). `make validate` PASS on 14c5637 plus the report files.

## Decided since the PLAN
D-1 to D-9 in evidence/decisions-log.md. Follow-ups under the floor: issue 814 and the two should-fix of D-6.

## Open
The owner's answer on PR 818: `accept conformance-and-drift` or `reject conformance-and-drift: <what is wrong>`. The close PR is not merged.

## Next
The owner's accept or reject on PR 818. On accept: add `evidence/acceptance.md`, merge PR 818 after the local gates, then the docs stage, the archive and the close-out. On reject: log it in the decisions log and plan a fix stage.

## Prompt
On feature/conformance-and-drift: Start on sonnet. Act as the roadmap lead. Read the owner's answer on PR 818 from handover.md and continue the close of openspec/changes/conformance-and-drift.
