# Decisions log: own-code-architecture

## Shaping and planning

2026-12-25 · round 1 · sent with eight questions and seven assumptions, nothing written as a decision · the planner waited for the owner
2026-12-25 · DEC-1 to DEC-5 · confirmed · the owner answered round 1 "Accept all as recommended (Recommended)"
2026-12-25 · DEC-4 · the paths of a row go in its `package` cell · tried on 28a7d687: `check_records.py` passes such a row, and no gate step derives an import contract here
2026-12-25 · DEC-1 · the rows are areas, where `architecture`'s *Rows* rule asks one row per module of a product package · the owner chose the areas (Q1); the code is 16 script folders and `tools/`, not one package
2026-12-25 · question rounds · closed after one of the two that SMALL allows; what waits on `own-code-gate` is written as assumptions in `inputs/qa.md` · the owner's answer covered every question
2026-12-25 · readiness check · pass · kind named, success measure with inputs, baseline and what must not be used, a demo the owner performs, no-gos present, five decisions all answered
2026-12-25 · P-0017 · the PLAN is derived before `own-code-gate` is archived · owner decision, verbatim: "Start shaping them in parallel"; the delivery order does not change; what waits on the earlier EPIC is the assumptions table of `design.md` and task 1.1
2026-12-25 · baseline · 120 product Python files, not the 121 of `proposal.md` · `develop` c0b43434 removed `tools/scenarios/probe.py`; counted again at task 1.1
2026-12-25 · DEC-5 · measured at planning: the audit's first rule holds for 13 of the 15 scaffold checks (two import LinkML), and a third candidate is false · D-7 writes each rule as measured
2026-12-25 · spec delta · two added requirements where `proposal.md` says one requirement gains the duties · the old text plus the new passes OpenSpec's 500 characters (D-8)
2026-12-25 · PLAN · attacked inline: six counterexamples, each folded into `design.md` or `tasks.md` · listed in `evidence/clarity-gate.md`
2026-12-25 · PLAN · gated inline: run 1 at 8.9, four gaps, all closed at the gap check · `evidence/clarity-gate.md`
2026-12-25 · budget · proposal, design and tasks pass SMALL's 14,336 bytes · the proposal alone is 8,960; the rows, assumptions and fault tables are what a builder needs; put to the owner in `inputs/closing-round.md`, Q5
2026-12-25 · closing round · written, not answered · `inputs/closing-round.md`; the coordinator carries it to the owner
2026-12-25 · closing round · answered · the owner, relayed by the coordinator: "Accept all as recommended"; Q1 to Q3 take option A (D-6, D-5, D-4), RISK-2, RISK-3, RISK-4, RISK-5 and RISK-7 are accepted, and the size over SMALL's budget is accepted with nothing cut; no line of `design.md` or `tasks.md` changes
2026-12-25 · D-4 · the test takes `tomllib` with `pytest.importorskip` and has no `import` statement for it · the lead's cross-check (check 4, row 1): `own-code-gate` D-2 checks types at Python 3.10 and lists a file that imports `tomllib`; chosen over a listed entry, which would need a decision line and put a new file on the list of files still to clean; not tried with mypy, so task 1.2's "Done when" checks it
cross-check 2026-12-25: 9 clashes; fixed in own-code-architecture (1 of 9: check 4, row 1, in D-4 and task 1.2)
2026-12-25 · gate · change check of the revised D-4 and task 1.2: sound, no `DEC-` changed · `evidence/clarity-gate.md`
2026-12-25 · re-shape · the owner's decision after the blind review of the four own-code EPICs (`/var/tmp/own-code-epics-review.md`, sections 2, 5, 6 and 7), relayed by the coordinator: the EPIC "takes the three cuts and may start beside own-code-gate in a second worktree"
2026-12-25 · DEC-5 · dropped: no cross-cutting rule row, `rules.csv` is not touched, task 2.2 and D-7 are gone · the first candidate held for 13 of 15 checks and the third was false; the rule is tested where it binds; now a no-go
2026-12-25 · DEC-4 · the "shipped" check is cut: faults 7 and 8, D-4, INV-2, and the reading of `pyproject.toml` with `tomllib` are gone, and so is the `importorskip` device of the cross-check fix · the proposal's no-go had left the fact to review; it stays reviewed
2026-12-25 · DEC-2 · rewritten: the nine bundle rows stay as they are and name no node; the copies of task 1.5, the planned rows and the flip at the archive are gone · they existed only so that bundle rows name a node, and the goal is about code; no kept part needs them: fault 5 now judges only a component with a `package`, and the measure counts code components
2026-12-25 · Starts after · `none`, was `own-code-gate` archived; roadmap row `starts_after: []` · the owner allows the start beside `own-code-gate`; the EPIC uses only the file set that EPIC's proposal names, and adds one new Python file; task 1.1 confirms the assumptions against what exists at the start
2026-12-25 · `own-code-gate` citations · corrected against its branch at 331559c8: it gates Ruff and the formatter only, so every mention of its mypy, its type list and its D-2 is gone; the PLAN cites its DEC-2 (no import contract), DEC-5 (the reformatting) and DEC-6 (the initiative)
2026-12-25 · appetite · SMALL after the cuts: one capability, 2 stages, 7 tasks, one new test file; proposal, design and tasks are 23,184 bytes, was 29,888, still over SMALL's recommended 14,336 · the proposal alone is 7,900; the rest is the rows table, the fault table and the assumptions a builder needs; the owner accepted the size at Q5 of the closing round
2026-12-25 · PLAN · gated again inline, a fresh run because a `DEC-` was dropped: run 2 · `evidence/clarity-gate.md`
2026-12-25 · closing round · Q1 and Q5 stay answered; Q2, Q3 and one risk of Q4 are withdrawn by the re-shape; no new question · `inputs/closing-round.md`
2026-12-25 · DEC-4 · "one test" is read as one test module with one function and two tests, and the shipped fact of `inputs/qa.md` is found inside it · D-1, D-4

## Delivery decisions

2026-12-25 · D-7 · stage 1 review, 0 Critical, 6 Minor, all rejected under the floor · one follow-up line each: (1) a case for a path outside `tools/`, `skills/` and `mods/` in the `whole-root` fault; (2) `evidence/baseline.md` says 121 files while `proposal.md` and `design.md` still say 120, fix at the close; (3) the DN-1 sentence is narrower than what runs in C-19, widen it at the reading; (4) the C-21 sentence omits `agent_audit.py`; (5) C-15 names DN-3 and DN-4 though `Makefile` runs `census.py` here, a judgement for the reading; (6) the row sentences are checked only by the reading of task 2.3
2026-12-25 · D-8 · stage 1 baseline: 121 Python files, `tools/scenarios/refusal.py` added under C-19 · no row changes; no stop
2026-12-25 · D-9 · no tester, no checker, one review pass · SMALL appetite, no invariant row with a tester cell, no security surface
2026-12-26 · D-10 · stage 2 review (PR 1083), 0 Critical, 1 Major, 3 Minor, all rejected under the floor · follow-up lines: (1) CHANGELOG.md says "Python code under tools/, skills/ and mods/" but mods/ holds no Python: say "the code under"; (2) open the built page once to see the two Mermaid blocks rendered, before 2.3; (3) the component labels of index.adoc are D-2 area names that no components.csv cell holds; (4) the prose counts three, four and nine are typed, no check compares them
2026-12-26 · D-11 · task 2.3, the owner's reading of the architecture page, does not block the merge of stage 2: it moves to *Open todos* of `tasks.md` as OT-1, a check the owner makes after the fact (initiative-flow DEC-18), and the note's *Open* is none · the owner answered item 279, relayed by the coordinator: "Fine, go on, I will read later, after"; undo: put the line back as task 2.3 under stage 2
2026-12-26 · D-12 · the close: proposal.md says 121 product Python files, as D-8 and the baseline measured · follow-up line (2) of D-7; the acceptance report waits on OT-1, the owner's reading, which no agent may do
2026-12-26 · D-13 · accepted by the owner on item 281 ("accept own-code-architecture"); no docs owed, the page is the deliverable · the archive follows; OT-1 stays open as an owner todo
