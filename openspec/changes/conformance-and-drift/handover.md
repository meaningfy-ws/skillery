# Hand-over: conformance-and-drift, after stage 2

## Done
Stage 2 (tasks 2.1 to 2.7, the setup check: manifest and generator, `check_setup.py` with files, pins, profile lines, fan figures, rubric and OpenSpec pin, install and `make check-setup`), PR 812, merged.
Merged PRs of this EPIC: 810 (stage 1), 812 (stage 2). Full gates green on 88b176c, the merged head (develop merged in, one conflict in quality/README.md kept both rows); one correctness review and one tester pass, four Critical fixed in one pass (D-4), verifier unmet=0.

## Decided since the PLAN
D-3 (builder choices), D-4 (review and tester outcome), D-5 (task 2.2 not red-first), all in evidence/decisions-log.md. Follow-ups under the floor: issue 814.

## Open
none

## Next
Stage 3, task 3.1 (then 3.2 to 3.4, prose and proof). Read first: tasks.md §3, design.md (DEC-1, DEC-6, DEC-10, DEC-11, DEC-13). Carried to the close: `openspec validate conformance-and-drift --strict` (D-2).

## Prompt
On feature/conformance-and-drift: Start on sonnet. Act as the roadmap lead. Deliver stage 3 of openspec/changes/conformance-and-drift from handover.md.
