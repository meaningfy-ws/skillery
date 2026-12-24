> Derives from: `delivery-telemetry` (`proposal.md`)

## 1. The time table

- [x] 1.1 Write `time.tsv` from the report · D-1 · D-2 · D-3 · D-4 · DEC-2 · small 30
  Files: `skills/session-retrospective/scripts/epic_report.py`, `tests/test_session_retrospective.py`
  Steps: write four failing tests, one per scenario of `features/delivery-telemetry.feature`, with the names `test_time_table_merges_one_epic`, `test_time_table_splits_by_kind`, `test_time_table_gives_a_subagent_its_role`, `test_time_table_loses_no_second` (each column sums to the events' seconds within 18 s per row; a second run gives the same bytes); then D-1 to D-3.
  Impact: `aggregate` ← `main` ← `cli`; rated CRITICAL by process count on a stale index (D-4).
  Keep: the return value of `aggregate`, the five existing output files, the existing tests. Done when: `pytest tests/test_session_retrospective.py` passes.
- [x] 1.2 Name the table in the skill and the changelog · DEC-1 · DEC-3 · small 4
  Files: `skills/session-retrospective/SKILL.md`, `CHANGELOG.md`
  Steps: add `time.tsv` to step 2 of the Quick Start, with "summed hours, overlapping calls counted each; this machine's sessions only"; add one CHANGELOG line.
  Keep: the skill's description. Done when: `make lint` passes.

## Roadmap

- [x] 1.1
- [x] 1.2

## Verification

`make validate` passes, and `time.tsv` of a fresh digest shows `architecture-as-docs` under one id.
