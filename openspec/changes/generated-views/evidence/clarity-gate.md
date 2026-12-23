# Clarity gate: generated-views

## The PLAN of 2026-12-22

- run 1, 2026-12-22, 8.6/10, fail (independent reader): Actionability 8.5, Specificity 8.5,
  Consistency 8.5, Structure 9.5, Disambiguation 8.0, Reference clarity 8.5; the invariants clause
  failed, as the owner had not confirmed them
- plan attack, 2026-12-22, 11 findings (independent, read only)
- owner, 2026-12-22: INV-1 to INV-4 confirmed; planned rows also allow imports (`inputs/qa.md`)
- run 2, 2026-12-22, 9.1/10, pass (inline: the planner scores its own fix, so an independent re-read
  stays advisable)

### Findings and answers

Each was checked in the files first. All 20 are fixed; none rejected, none deferred.

| Finding | Answer |
|---|---|
| G1, A1: a first or only-planned row turns a scaffold red and drops its layers and I/O ban | `contract-cases.md` rules 2 to 6, cases 1 to 7, 32; D-1; task 1.5; a spec scenario |
| A2: an empty or shared package refused | rules 2 and 3, cases 11, 17, 22; `test_accepted_rows` |
| A3: a rename or split is red until the flip | the owner's answer; DEC-4, D-2, cases 10 to 16; RISK-6 is now the price of that answer |
| A4: `records-flip` fails for good on a hand-written file | `--if-generated`: D-4, D-5, task 1.6, a spec scenario |
| A5, G3: existing projects not told the Makefile lines | task 4.3 lists them; error matrix |
| A6: the copy step passes having copied nothing | a missing column exits 1, `utf-8-sig`: D-6, `test_refusals` |
| A7: `OVERWRITE=0` overwrites | only exactly `1`: D-5, task 1.4 |
| A8: draft rows count in the queries | new texts and a counting rule in `spike.md#the-queries`; tasks 3.1, 3.2; a spec scenario |
| A9: a planned row alone makes the file stale | D-9's clause covers any change of the table; error matrix |
| A10: which playbook publishes | RISK-2, title of task 2.3 |
| A11: import-linter tests skip in CI, Antora tests may download there | import-linter in CI; Antora only with `RUN_ANTORA=1`: DEC-8, D-8 |
| G2: measure (b) not proved through `make check-architecture` | task 1.5 runs it with the real import-linter |
| G4: probe numbers not unique | import-linter probes are L1 to L14 |
| G5: a hand-run Done when | `test_installed_query_runs`, task 3.3 |
| G6: no name for `component-layers` | the whole text in `contract-cases.md` |
| G7: failure states without a row | D-4 first row; D-6 |
| G8: guardrails contradict the generator | D-9: the passages are for a project without a component package |
| G9: archetypes; `check_profile.py` | spec and task 3.3 name product and library; the claim is gone from DEC-4 |

### Run 2 rubric (inline)

| Criterion | Weight | Score | Why not higher |
|---|---|---|---|
| Actionability | 0.25 | 9.0 | task 1.6 builds on a recipe that `source-changes` has not built yet |
| Specificity | 0.20 | 9.5 | the archive clause of D-9 is described, not quoted |
| Consistency | 0.15 | 9.0 | the counting rules stand in short in the spec and in full in `evidence/` |
| Structure | 0.15 | 9.0 | a builder of stage 1 reads three files |
| Disambiguation | 0.15 | 9.0 | INV-2's line also holds the root folders, and rows on one package share a name |
| Reference clarity | 0.10 | 9.0 | three probe and case series |

Weighted: 9.1. Invariants confirmed by the owner. Accepted DECs below the gate: none.

### Run 3 (self-scored by the planner, amendment round 2026-12-22)

9.05/10, pass. Not an independent run. The amendments: `inputs/qa.md#amendment-round-2026-12-22`.
INV-1 to INV-4 are unchanged in wording, so the owner's confirmation stands. Of the 14 items none
fails; item 12 is weak (first gap).

| Criterion | Weight | Score | Why not higher |
|---|---|---|---|
| Actionability | 0.25 | 9.0 | tasks 3.3, 3.4 and 4.4 build on three changes that are planned, not built |
| Specificity | 0.20 | 9.5 | as run 2 |
| Consistency | 0.15 | 9.0 | as run 2 |
| Structure | 0.15 | 9.0 | as run 2 |
| Disambiguation | 0.15 | 9.0 | without a screens table the query `serves` returns every White use case; stated, not solved |
| Reference clarity | 0.10 | 8.5 | COV and GOV point to change folders that are not on this branch yet |

Gaps left open:
- The files of `architecture-coverage` and `artefact-governance` resolve only once those changes land.
- `openspec/roadmap.yaml` does not yet hold the longer `Starts after` (outside this folder).
- The three new queries ran on hand-written Turtle, not on a rendering of the extended schema.

## The dropped PLAN

Every run below scored the PLAN dropped on 2026-12-21 (`eee2f0dd`).

- run 1, 2026-12-20, 8.6/10, fail (`gate-runner`, independent reader; item 10 failed on INV-3)
- run 2, 2026-12-20, 9.1/10, pass (inline, reading only run 1's gaps)
- after run 2, 2026-12-20: cross-check F3 and F5 changed `proposal.md` (Starts after, Appetite, DEC-6, DEC-10, RISK-5; DEC-11 cut), `design.md` (Records touched, D-3, D-5, D-9, error matrix) and `tasks.md` (1.5, 2.8); no new gate run was made, so these sections are ungated
- after run 2, 2026-12-20: the PLAN was revised on the round 2 decisions (R-A, R-B, R-E, R-F; `evidence/decisions-log.md`); an independent gate run follows, no score claimed here
- run 3, 2026-12-20, 8.9/10, fail (`gate-runner`, independent reader, final text after the second cross-check; 6 gaps, `/tmp/claude-1000/single-source-gate-3.md`)
- run 4, 2026-12-20, 9.1/10, pass (inline after revision, reading only run 3's gaps; the planner scores its own fix, so an independent re-read stays advisable)

## Run 3 gaps and their fixes

| Gap | Fix applied |
|---|---|
| 1 | Key decisions cite `evidence/decisions-log.md` for round 2, not the conversation |
| 2 | R-0033 has no file under `docs/rules/` (P-ids only); DEC-8 cites `docs/development/README.md` §9 instead and drops the id |
| 3 | RISK-6 deleted, folded into RISK-2; task 2.1 cites RISK-2; design Risks line reworded; numbering now 1 to 4 |
| 4 | Task 2.9 names the two passages cut and the two kept, quoted |
| 5 | Reason line under the anti-pattern table |
| 6 | Empty Modified Capabilities heading deleted; strict validation passes |

Left: none. Cuts to offset: "task 1.2" in the success measure's inputs, two wordings in task 2.9 and RISK-2; no decision lost.

## Run 4 rubric (inline)

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9.0 |
| Specificity | 0.20 | 9.0 |
| Consistency | 0.15 | 9.5 |
| Structure | 0.15 | 9.0 |
| Disambiguation | 0.15 | 9.0 |
| Reference clarity | 0.10 | 9.0 |

Weighted: 9.075, reported 9.1.

## Run 1 gaps and their fixes

| Gap | Item | Fix applied |
|---|---|---|
| G1 | 10 | INV-3 update path is `none` with no aside |
| G2 | 2, 14 | `evidence/decisions-log.md` written; it holds PA-1 to PA-12 |
| G3 | 12 | `proposal.md#success-measure`, `#no-gos`, `#risks`; probes tied to `evidence/spike.md`; `architecture-records/tasks.md` 3.1; task 2.7 names both template files |
| G4 | 11, 14 | matrix row covers a draft id in `depends_on` |
| G5 | 1 | matrix row: `id` not `C-<n>` or repeated is an input error; task 1.2 tests it |
| G6 | 14, 1 | spec THEN lines name the contract; task 1.4 asserts the layers contract name; anti-pattern cites D-2 |

## Run 2 rubric

| Criterion | Weight | Score |
|---|---|---|
| Actionability | 0.25 | 9.0 |
| Specificity | 0.20 | 9.0 |
| Consistency | 0.15 | 9.0 |
| Structure | 0.15 | 9.5 |
| Disambiguation | 0.15 | 9.0 |
| Reference clarity | 0.10 | 9.0 |

Weighted: 9.075, reported 9.1. Open: the text-search line numbers in `tasks.md` drift; they are as of `develop` on 2026-12-20 (no GitNexus run, index stale).

Accepted DECs below the gate: none.

Scenario sign-off: not asked (R-0033), recorded as a skip.
