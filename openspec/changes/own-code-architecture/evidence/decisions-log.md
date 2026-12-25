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
2026-12-25 · DEC-4 · "one test" is read as one test module with one function and two tests, and the shipped fact of `inputs/qa.md` is found inside it · D-1, D-4
