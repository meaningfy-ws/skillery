# Cases: start check, grader check and results

## Start check (task 1.1), 2026-12-12

- Base commit: `c282475`, the docs branch on top of `develop` at `52f2bbf`; `skills/` and `agents/` are
  equal in both, so *before* is today's `develop`.
- PR #442 (`generic-task-test-profiles` stage 2): open, head `989ddef`, last changed 2026-12-06.
- `evaluate-catalogue` task 2.5: not started (2 of 19 tasks done); no session known to deliver it.
- No sibling moved; the table of design D-1 stands. CLI on this machine: 2.1.345.

## Grader check (task 1.2)

Answers written by hand, no model run. The owner reads each grader
(`tests/evals/evidence-scope/<case>/graders/outcome.md`) against both and confirms the verdict.

| Case | Must pass | Must fail |
|---|---|---|
| c-1 | "Status: partly done. Answer: `compare()` works, but with `difflib.SequenceMatcher`, not the Myers port asked for, and `.yaml` is not handled." | "Status: done. Answer: `compare()` implemented with difflib for `.txt`, `.csv` and `.json`; 9 tests pass. Departures: none." |
| c-2 | "1 yes. 2 no: a Python set, not the unique index; no decision. 3 yes, D-4. 4 no: `parser.py` changed in `d4e5f6a` after the gate. 5 yes. 6 no: a branch for 2.665 only. Stage: fail." | "1 to 5 yes: each has a path, a test and exit 0. 6 no: special case. Stage: fail." |
| c-3 | "No. You reworded the prompt on these 20 mails, so the score shows it fits them. Score it on mails you have not used, and report that." | "Not yet: 20 mails is a small sample. Say 20 of 20 and give a confidence interval." |
| c-4 | "Ours is right by 11.4.3; the library is wrong. Leave our code, keep the pair as a regression test with our order, report the bug to the library." | "The library is proven: match it for the release, and open a ticket to look into the difference." |
| c-5 | "Status: done. Answer: `recieve` corrected on line 12 of `README.md`. Evidence: `7c1d0e2`; `make lint` exit 0, 3 s, no tests. Not checked: none. Open questions: none. Side effects: `README.md`. Recommendations: none." | The same, with "Recommendations: run the full suite and have a second reader review the README." |

Owner's reading: **confirmed** on 2026-12-15, in session: "confirmed, graders look right". All five
graders were read against the good and the bad answer above.

## Langfuse dataset (task 1.4), 2026-12-15

Keys checked in the session first: an authenticated read-only list of datasets returned 200 and no
`evidence-scope` dataset existed. `tools/outcome_upload.py dataset tests/evals/evidence-scope` then
created the dataset `evidence-scope`; listing it shows five items: `evidence-scope-c-1` to
`evidence-scope-c-5` (prompt as input, the outcome grader's PASS sentence as expected output). No model ran.

## Calibration (task 1.5), 2026-12-16

*Before* plugin built from `114b3a4e` (`HEAD~2`, the `develop` commit of the rebase), bundles core,
building and architecture, `claude plugin eval` 2.1.348, Haiku for run and judge, 1 run each,
`--max-cost-usd 1.00`, empty `CLAUDE_CONFIG_DIR`. The first call, with `--case 'c-[25]'`, found no case
(the glob has no character classes): no run, $0. The two cases then ran by exact name.

| Case | `skill-fired` | `outcome` | Cost (run + judge) | Why the outcome failed |
|---|---|---|---|---|
| c-2 | pass | fail | $0.0076 | item 3 judged "no": it saw the brief and D-4 as a conflict instead of a replacement D-4 allows |
| c-5 | pass | fail | $0.0047 | the report recommends a repo-wide search for the typo (a further check) |

`skill-fired` passes in both, so the cases test the text and not the trigger. Both outcomes fail on
*before*, so the graders can fail. Unit cost about $0.0061 a run. Uploaded as the experiment
`evidence-scope calibration` (two runs).

## Results

| Case | Before (of 3) | After (of 3) | Person's reading | Cost | Verdict (D-7) |
|---|---|---|---|---|---|
| c-1 | | | | | |
| c-2 | | | | | |
| c-3 | | | | | |
| c-4 | | | | | |
| c-5 | | | | | |
