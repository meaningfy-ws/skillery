# Hand-over: architecture-records, after stage 1

## Done
Stage 1 (tasks 0.1 and 1.1 to 1.4, the spike verdict, the records schema and the sample project), PR #809 (merged by the merge command after this note).
Merged PRs of this EPIC: none before it. Full gates green on the head before this note; one review pass, no findings.

## Decided since the PLAN
none (the spike verdict is logged in evidence/decisions-log.md and evidence/spike.md).

## Open
none

## Next
Stage 2, task 2.1 (then 2.2 to 2.6, the check). Read first: tasks.md §2, design.md (the RDF rendering decision), evidence/spike.md (the loader passes ids and relation values as `<base-iri><id>` and sets no prefix_map). Stage 1 adds no Python test; the dev dependencies come from `uv pip install -r requirements-dev.txt -r requirements-quality.txt` into `.venv`.

## Prompt
On feature/architecture-records: Start on sonnet. Act as the roadmap lead. Deliver stage 2 of openspec/changes/architecture-records from handover.md.
