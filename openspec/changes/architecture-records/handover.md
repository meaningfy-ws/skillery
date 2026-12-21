# Hand-over: architecture-records, after stage 2

## Done
Stage 2 (tasks 2.1 to 2.6: LinkML in the validate workflow, `check_records.py`, the one-schema-file guard, the readers check and `render_records.py`), PR #813 (merged; `develop` was merged into the branch before the merge, and the full gates ran again on that head).
Merged PRs of this EPIC: #809 (stage 1). Full gates green on the head before this note; two review lenses and the checker, no Critical finding, nine findings under the floor.

## Decided since the PLAN
D-14: the nine sub-floor review findings are rejected and logged in evidence/decisions-log.md; none is fixed.

## Open
none

## Next
Stage 3, task 3.1 (then 3.2 to 3.7, the templates and the wiring). Read first: tasks.md §3 and design.md. The check and the render scripts live in `skills/project-setup/assets/templates/quality/`; the dev dependencies come from `uv pip install -r requirements-dev.txt -r requirements-quality.txt` into `.venv`.

## Prompt
On feature/architecture-records: Start on sonnet. Act as the roadmap lead. Deliver stage 3 of openspec/changes/architecture-records from handover.md.
