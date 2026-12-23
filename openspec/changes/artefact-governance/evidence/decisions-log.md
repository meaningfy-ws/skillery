# Decisions log: artefact-governance

## Shaping and planning

2026-12-22 · shaping · DEC-1 to DEC-10 recorded; round 1 sent to the lead · owner's words O-1 to O-4 in `inputs/qa.md`
2026-12-22 · DEC-4, DEC-8 · from assumed to owner · round 1, Q1 and Q3
2026-12-22 · DEC-11 · added; the page read-back moves from the no-gos into the EPIC · owner, Q6, against the shaper's recommendation
2026-12-22 · no-go on contract files outside `architecture/` · now an amendment to `source-changes` · owner, Q4
2026-12-22 · DEC-3 · the registry lives in the scaffold's templates, not in `living-specification` · a bundle ships `skills/` only and a project gets its files from `scaffold.sh`; found while planning
2026-12-22 · DEC-6 · the use case rule sits in `project_specs.py`, under `make check-specs` · the shape left it to the PLAN; the rules already exist there or in a test
2026-12-22 · DEC-12 · spec deltas written inline at LARGE · the planner is a subagent and cannot start another
2026-12-22 · Impact · `make check-setup` does not see a workflow without the lane; the shape said it did · read of `check_setup.py` and `setup_manifest.py`
2026-12-22 · success measure · eight states, not seven, and two files added to the fixture · DEC-11; the fixture's rows name files it does not hold
2026-12-22 · spikes · run while planning, so the PLAN has no spike stage · `evidence/spike.md`
2026-12-22 · D-1, D-2 · confirmer resolved from `read_back`, not from the phase's opponent; five `read_back` words; `OTHER_CHECKS` in place of a word match; a source's path resolved; `tables` in place of a typed list; row `readers` added; `integrity-guard` off `decision-pages` until AM-2 · gate G3, G8, G9; attack 3, 5, 8
2026-12-22 · D-3 · `MODEL_SCHEMA`, `PYDANTIC_FLAGS`, `model-extra`, four states · gate G4, G5; attack 4, 12
2026-12-22 · attack 12, a deleted `generated/` passes · kept · DEC-5 passes a project that generates nothing, and the two look the same
2026-12-22 · D-4 · planned rows but decisions may lack their file; a moved file; containment; web addresses · attack 1, 13
2026-12-22 · D-6 · the record moves from line 1 of the page to `openspec/architecture-read-back.txt`, one state per table; a missing page fails; an unattended lead stops · gate G2; attack 2, 10, 15
2026-12-22 · D-7 · the job runs on pull requests only · gate G6; attack 11; O-4 asks that a pull request cannot merge
2026-12-22 · D-8 · any case of the two words; superseded and rejected · attack 14
2026-12-22 · D-10 · the hash of the registry in `setup_manifest.py` cut, and the refusal of `page-read` with nothing to read · attack, Surplus and 9
2026-12-22 · hand-overs · AM-1 to AM-6 in `evidence/amendments.md` · attack 6
2026-12-22 · size · proposal, design and tasks measured 35,844 bytes before gate run 1, 39,200 after it and 38,973 after round 2, over LARGE (32,768) and under the ceiling of 39,321; no split, the page read-back stays · owner, O-6 in `inputs/qa.md`; the `change_budget` finding of `make lint` is accepted until the lead changes the lint
2026-12-22 · INV-1 to INV-6 · confirmed as restated after gate run 1 · owner, round 2
2026-12-22 · D-1, D-3, D-4, D-6, D-8, DEC-11's place, the file part of DEC-6, the phases of OQ-2 · from assumed to owner · round 2, OQ-1 to OQ-8, every recommendation accepted
2026-12-22 · gate run 2 · pass, 9.1/10, self-scored · the invariants clause passes on the owner's confirmation; `evidence/clarity-gate.md`

## Delivery decisions

2026-12-22 · D-11 · stage 1 keeps `MODEL_DIR ?= architecture/model` in `Makefile.tmpl`, as D-10 (`source-changes`) set it, where D-3's text says `model` · by recommendation, the checker finds it acceptable · D-3's wording is out of date, not its targets. Follow-up for a later stage: `linkml-engineering` and `project-setup` still describe per-module output that `check-models` does not cover (checker's note, outside the brief).
2026-12-22 · D-12 · stage 2 findings 1, 3, 4, 5, 6 of the checker rejected under the floor (none Critical); finding 2 fixed in the PR body (suppressions: 1, the E402 noqa in tests/test_use_case_form.py) · by recommendation · finding 1 (architecture-records.md line 64) is task 6.4's page; finding 5 is worth adding to 6.4 when stage 6 is briefed.
2026-12-23 · D-13 · stage 3 review (0 Critical, 1 Important, 5 Minor) rejected under the floor, no fix pass: test_message proves only one table (tests/test_check_page.py:160), test_malformed_record asserts a string every failure prints (:106), no test puts a planned row before the present row of its id (check_page.py:36), the wiring test skips without npx (tests/test_project_setup_templates.py:1673), failure() closes over a rebound name and a row and prefix are repeated (check_page.py:66-92) · by recommendation · none is Critical; kept here as follow-up lines, no issue opened.
2026-12-23 · D-14 · stage 4 review (0 Critical, 2 Major, 3 Minor) rejected under the floor, no fix pass: Major 1, `checks` of use-cases, components and specs omit `specs`, `layers` and `integrity-guard`, which also read those artefacts (artefacts.csv:5,10,19); Major 2, `fit` is cited for use-cases, use-case-files and model-files, which check_fit.py:25,50 exempts (AM-2's wording; artefacts.csv:5,6,18); the registry page has no legend for row, page, line, expert, pull-request, tables (artefacts.adoc:4-13); only a direct is_a: Record is required to have a table (tools/artefact_overview.py:163); a malformed registry raises KeyError or drops a cell without a problem line (:50-52); a second tiers.tsv parser beside check_profile.py:39-49 (:55-60) · by recommendation · none is Critical, no gate or lane behaviour changes; kept here as follow-up lines, no issue opened. Note for later: the README register row moved from task 6.4 to 4.2, and generated-views task 4.4 may find its registry rows already present.
2026-12-23 · D-15 · stage 5 review (correctness, design, tester): two Critical accepted and fixed (`check-fit` checks nothing in the detached-HEAD `artefacts` job; the scaffolded README and CONTRIBUTING say CI is only the light lint); the Important and Minor ones rejected under the floor, no follow-up issue linked, so listed here: no make test for the Script tier; an empty or header-only registry passes with exit 0 (RISK-3); malformed registry rows are dropped; `csv.Error` is not caught; `artefact_checks.py` parses `assurance-tiers.tsv` a second time beside `check_profile.py`; `registry.parents[3]` is an unnamed index · by recommendation · none of the rejected is Critical.
2026-12-23 · D-16 · stage 5 check failed with unmet=3, one fix pass: the scaffold README, CONTRIBUTING and the skill's Archetypes note say the `artefacts` job is for product and library only, not doc-only; merge under P-0009 (merge-on local-gates), overriding 'merge only on green CI' (#415) · by recommendation · unmet 2 and 3 are the hand-over and the pull request body.
2026-12-23 · D-17 · stage 6: `skills/architecture/SKILL.md` is 9,063 bytes on `develop` at the stage's start, so task 6.1's limit is that size, not 8,761 · by recommendation · D-10 asks that the change add no byte to it; undo: restore 8,761 and trim the file. Also: merge under P-0009; builders take one task each (P-0011), not one bundle; risk recorded (RISK-2, RISK-5 name task 6.4), so the last stage gets the deep review over the epic-end input; no tester (no security surface, no invariant marked tester).
