> Derives from: the EPIC `own-code-scenario-count` in `proposal.md`

One stage, one pull request. `EV` is `openspec/changes/own-code-scenario-count/evidence`. The
commands COUNT, LIST, CHECK-1 to CHECK-3, ROWS and TOTAL are in D-3 of `design.md`. Impact: none run
and none needed; no symbol is edited. Riskiest task: 1.4.

## 1. Stage 1: the list, the table and the question

- [x] 1.1 Confirm the assumptions and record the base · D-1 · DEC-1 · small 0
  Files: `EV/feature-sorting.md`
  Steps: 1. Check A-1, A-2 and A-3 as D-1 says. 2. Stop and report to the planner if one fails. 3. Write the base commit, the number of feature files and COUNT's number of lines at the top of the file.
  Reuses: `own-code-gate` DEC-7, read where D-1 says.
  Keep: nothing sorted before the three hold. Done when: the three results and the base are written.
- [x] 1.2 List every scenario · D-3 · DEC-3 · small 0
  Files: `EV/scenarios.tsv`
  Steps: 1. Write the header `path`, `line`, `class`, `proved` and LIST's output. 2. Run CHECK-1.
  Reuses: the `@manual` tags and `Proved by` comments of the feature files, through LIST.
  Keep: no line edited by hand. Done when: CHECK-1 prints nothing.
- [x] 1.3 Sort the scenarios of `tests/features/agents/` · D-2 · DEC-1 · small 0
  Files: `EV/scenarios.tsv`
  Steps: 1. Read each feature file of the folder. 2. Replace each `?` of its lines by `agent` or `code`, by D-2. 3. Run CHECK-1.
  Reuses: `EV/scenarios.tsv` of 1.2.
  Keep: no file under `tests/` edited; columns 1, 2 and 4 and each `manual` as LIST wrote them. Done when: no line of the folder holds `?` and CHECK-1 prints nothing.
- [x] 1.4 Sort the scenarios of the other feature files · D-2 · DEC-1 · small 0
  Files: `EV/scenarios.tsv`
  Steps: as 1.3, for every other file; then run CHECK-2.
  Reuses: `EV/scenarios.tsv` of 1.3.
  Keep: as 1.3. Done when: CHECK-1 prints nothing and CHECK-2 prints only the three classes.
- [x] 1.5 Tally the table · D-3 · DEC-1 · small 0
  Files: `EV/feature-sorting.md`
  Steps: 1. Add the rule of D-2 with its examples. 2. Add the table from ROWS and TOTAL. 3. Run CHECK-3 and compare TOTAL's last number with COUNT's number of lines.
  Reuses: `EV/scenarios.tsv`.
  Keep: no number typed by hand. Done when: CHECK-3 prints nothing and the two numbers are equal.
- [x] 1.6 Have the sample read a second time · D-4 · DEC-3 · small 0
  Files: `EV/second-reading.tsv`, `EV/feature-sorting.md`, `EV/scenarios.tsv`
  Steps: 1. Print the sample. 2. Brief one read-only subagent with D-2's text and the sample's paths and lines. 3. Save its answer and count the agreeing lines. 4. Below nine in ten, do D-4's one repeat, then CHECK-1 to CHECK-3 again. 5. Write the result or results under the table.
  Reuses: `EV/scenarios.tsv`.
  Keep: the reader never sees a class; the sample is never picked by hand; `scenarios.tsv` changes only in D-4's repeat. Done when: the agreement is nine in ten or more and written, or delivery has stopped as D-4 says.
- [ ] 1.7 Write the question to the owner · D-5 · DEC-2 · small 0
  Files: `EV/bdd-question.md`
  Steps: 1. Write the totals with what each means. 2. Write options A and B of D-5. 3. Write the recommendation with the figures it rests on. 4. Run the command of INV-2.
  Reuses: `EV/feature-sorting.md`.
  Keep: no figure that is not in the table; no roadmap row or proposal for option A. Done when: the page is written and INV-2's command prints nothing; the owner's answer is logged at the acceptance demo.

## Verification

CHECK-1, CHECK-2 and CHECK-3 on the stage's head, the command of INV-2 printing nothing, `make validate` green, and the owner's answer logged at the acceptance demo.
