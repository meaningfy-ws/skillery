# Clarity gate: concept-classification

- run 1, 2026-12-29, 8.0/10, fail
- gap check of 8.0/10, 2026-12-29: 21 of 21 gaps closed, pass

Run 1 was scored by `gate-runner` on Opus (Actionability 8.0, Specificity 8.0, Consistency 7.5,
Structure 9.0, Disambiguation 7.5, Reference clarity 8.0). The gap check was made inline by the
planner. The byte budget is passed and accepted (RISK-12).

| Gap | Items | What was wrong | How it was closed |
|---|---|---|---|
| 1 | 10 | INV-2 mixed a property with examples, named the wrong task for the band, and was false in the mode `walk` | the row is limited to `tree` and `question`, with one example per path (tasks 3.4, 3.6, 5.6, 5.4) |
| 2 | 10 | INV-3 had no test for the path of a run | the example of task 3.4 is named |
| 3 | 1, 5, 10 | no answers file and no run test for four frameworks | tasks 4.3 to 4.6 each add the file and a case in `tests/test_cc_frameworks.py` |
| 4 | 1 | no task wrote `report-detail.md` | tasks 1.10 and 3.5 |
| 5 | 1 | the findings were not reported | task 4.8 |
| 6 | 1 | `rescore` had no parents for the constraints | `run.yaml` records them (D-9, task 4.7) |
| 7 | 5, 10 | the comparison scenario of stage 2 needed stage 3 | it compares two baseline runs |
| 8 | 1 | no option to choose classes (DEC-16) | `--class` (D-3, tasks 1.11 and 5.2) |
| 9 | 3 | the scale values were fixed, against DEC-14 | the setting `scale_values` (D-8, task 3.1) |
| 10 | 3 | `rescore` and `calibrated_from` | `rescore` accepts it (D-9, task 3.6) |
| 11 | 1 | the record, second look and gold entries of OntoClean | D-6 point 5, D-10, tasks 4.1 and 4.2 |
| 12 | 1 | the mode `walk` in the record and the scores | D-9, tasks 2.1 and 2.3 |
| 13 | 1 | `describe` with a resume | `descriptions.jsonl` in D-9, task 5.7 |
| 14 | 1 | settings missing for a resume; the cap on a resume; a capped run | D-8 rows, D-9, tasks 5.3 and 5.4 |
| 15 | 1 | the prompt per mode | the table of D-5, tasks 5.1 and 5.5 |
| 16 | 5 | the child's environment | D-11: the caller's, without the key |
| 17 | 5 | task 5.2 held four behaviours; `claude` was never offered | split into 5.2, 5.3 and 5.4; 5.2 offers it |
| 18 | 1 | five small undefined points | D-13 (`--gold`, fields), D-9 (tool and prompt version), D-10 (gold path), D-3 (folder) |
| 19 | 3 | the worksheet rule differed in the spec | the spec takes D-10's rule |
| 20 | 2, 12, 14 | references that led nowhere | the log holds the entries; the proposal's line on the PLAN is current |
| 21 | 10 | a scenario needing an agent session was not `@manual` | tagged |
