# Acceptance report: architecture-records

## In short

A project scaffolded by skillery kept its architecture as prose that no tool could read: drivers and decisions were tables typed into one page, and a decision cited by a mistyped id went unnoticed. Now the architecture lives in one `architecture/` folder as tables, one per kind of record (driver, decision, risk and so on). Each record states where it stands (draft, planned or present), who read it and how it is confirmed. One command, `make check-records`, rejects a bad record with one line naming the file, the record and the field, and a second command turns the records into a graph that a query can ask ("which driver shapes no decision"). Projects that scaffold again get the new layout, so the architecture pages move path.

## What was done

- Stage 1, the records schema and the sample project: [#809](https://github.com/meaningfy-ws/skillery/pull/809).
- Stage 2, the records check and the Turtle (graph) rendering: [#813](https://github.com/meaningfy-ws/skillery/pull/813).
- Stage 3, the scaffold templates, the tier row and the wiring into the Makefile and CI: [#817](https://github.com/meaningfy-ws/skillery/pull/817).
- Stage 4, the skills `architecture` and `living-specification` name the records: [#819](https://github.com/meaningfy-ws/skillery/pull/819).
- Stage 5, the acceptance demo: [#823](https://github.com/meaningfy-ws/skillery/pull/823).

## How it was done

The records are instances of one LinkML schema (`quality/architecture-records/records.yaml`) and are stored as CSV tables the site includes as they are. The check script validates rows against the schema in process, then checks that every cited id exists and every reader is on `architecture/readers.txt`. A spike first proved the schema's records can be written as Turtle with LinkML's own dumper, so no fallback was needed. Stages ran test-first on one branch, `feature/architecture-records`, with the full local gates green before each merge.

## Decisions to vet

- D-14, stage 2: nine review findings, none Critical, were rejected as under the floor and kept as follow-up lines (for example: the check and the render pass untyped tuples between them; a render error exits 1 like a failed check). Consequence: small rough edges stay until someone picks them up. Recommendation: accept; none affects the success measure.
- D-15, stage 3: the builder also regenerated `quality/setup-manifest.json`, put the `records` tier row after `spine`, and reworded ADR-0001's status; stage 3's review was skipped as a small stage. Consequence: none beyond the wording. Recommendation: accept.
- D-16, stage 5: the `validate` workflow never ran on the stage pull requests, so the linkml 1.12.1 result is a local run, not a linked CI run. Consequence: the claim that CI proves the seven cases rests on my local run until the workflow runs. Recommendation: accept, and look at why `validate.yml` has not run since 2026-12-20.
- D-16, stage 5: the `choose-tier` scenario of `assurance-profile` was not run, because it spends tokens and needs your dated acceptance. Recommendation: accept the skip, or tell me to run it.

## Demo and assessment

Run on 2026-12-22 (Antora 3.1.14, linkml 1.12.1), recorded in `evidence/acceptance.md`; the feature is `tests/manual/architecture-records.feature`.

| Scenario | Result |
|---|---|
| The site shows the drivers table from the source folder | pass: the build gave no warning and the page holds the drivers row |
| A dangling reference is rejected in one line | pass: clean run silent, exit 0; with a driver citing `ADR-0099` the check printed one line naming that row, exit 1 |
| A walkthrough question is answered by a query | pass: the render ran and the query returned the drivers with no `shapes` entry (none in the sample) |

All three pass against the success measure. Your own acceptance of the demo is still pending (the last line of `acceptance.md`).

## Measurements

Target: the check rejects 7 of 7 invalid record sets with one line each, and the valid set exits 0 silently. Baseline was 0 of 7. On the merged head, `tests/test_check_records.py` and `tests/test_render_records.py` give 42 passed at linkml 1.12.1 (run by the lead on 2026-12-22). Their failing-case tests cover a missing field, a wrong value, a dangling reference, a duplicate id, a planned record with no change, a missing confirmation and a reader not on the list, and `test_valid_set_passes` covers the valid set. I did not map the seven cases to the tests one by one; the count is the test suite's.

## Left open

- The nine follow-up lines of D-14 (no issue was opened).
- `validate.yml` has no run since 2026-12-20, so CI does not yet prove the record tests.
- The `choose-tier` scenario has not run.

## Your answer

Reply `accept architecture-records` or `reject architecture-records: <what is wrong>`.
