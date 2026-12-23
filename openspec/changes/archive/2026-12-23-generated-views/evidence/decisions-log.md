# Decisions log: generated-views

## Shaping and planning

- 2026-12-20 · intake · two handover seeds and the session brief recorded as pointers and the brief's section · the repository is public; handover text is not published
- 2026-12-20 · spike · collector copy, Asciidoctor on Markdown, import-linter behaviours probed (`evidence/spike.md`) · settle DEC-2 and D-1 to D-3 on evidence
- 2026-12-20 · round 1 · answered: Q1 to Q7 option A, confirmations 1 to 6 · main session defaults, shown to the owner (`inputs/qa.md`)
- 2026-12-20 · DEC-3 · rule extended to HTML comments beyond the answer's "links or tables" · spike probe 9 shows comments render raw; flagged to the owner at the close
- 2026-12-20 · D-2 · draft rows excluded from generation · a draft package is not yet decided; flagged at the close
- 2026-12-20 · PA-1 · empty `depends_on` means imports no other component; D-1 step 6 aligned with the worked example · the two readings disagreed
- 2026-12-20 · PA-2 · `allow_indirect_imports = True` in each generated `forbidden` contract; task 1.4 proves a three-link chain · `depends_on` lists direct imports; transitive edges would fail otherwise
- 2026-12-20 · PA-3 · the marker-without-rows line names the recovery · write mode is a no-op in that state
- 2026-12-20 · PA-4 · error-matrix row and D-9: a shared top-level module is a component row · `exhaustive` with no `exhaustive_ignores` (DEC-4)
- 2026-12-20 · PA-5 · task 2.5 asserts each page title and nav text · the spec titles pages by the first heading
- 2026-12-20 · PA-6 · D-6 folder pattern, exit 1; a folder without `spec.md` skipped; task 2.1 test · xref names
- 2026-12-20 · PA-7 · error-matrix row for a failing copy step; task 2.5 done only when run, not skipped, in the stage check · CI may lack `npx`
- 2026-12-20 · PA-8 · RISK-1 and the matrix name a use case's Asciidoctor warning failing the build · DEC-9
- 2026-12-20 · PA-9 · resolved by fact: `architecture-records` task 3.1 writes a two-line descriptor without `nav`; D-7 cites it · no nav to replace
- 2026-12-20 · PA-10 · no change: `use-case-requirements` tasks name `use-case-template-white.md` and `-blue.md`; `Starts after` covers it · checked in its worktree
- 2026-12-20 · PA-11 · matrix row: a first write over a hand file with `ignore_imports` overwrites it, the diff shows it · DEC-4, DEC-6 accept the guard finding; no refusal mode (YAGNI)
- 2026-12-20 · PA-12 · no change: with component rows D-3 puts domains at `<root>.<name>.domain`; a flat project records no rows and keeps its hand file; `depends_on` is space-separated (`architecture-records` D-3) · checked
- 2026-12-20 · gate run 1 · 8.6, fail; G1 to G6 fixed (`evidence/clarity-gate.md`) · item 10 on INV-3
- 2026-12-20 · gate run 2 · 9.1, pass · run 1's gaps closed
- 2026-12-20 · closing round · sent to the main session with the final report · this session is a subagent
- 2026-12-20 · PA surplus · old 1.2 folded into 1.1; `make bundles` dropped from 2.9 · one test, no bundle edit

## Revision after the cross-check (2026-12-20)

Resolutions are main session defaults, shown to the owner (`/tmp/claude-1000/single-source-cross-check.md`), not the owner's answers.

- 2026-12-20 · F3 · `Starts after` gains `source-changes` archived; shared list keeps only unordered EPICs · `records-flip` is its recipe
- 2026-12-20 · F3 · D-5: `records-flip` runs `architecture-derive` when `components.csv` exists; task 1.5 tests it; spec scenario added; matrix row for a derive failing after a flip · a component flip changed the text and left the file stale
- 2026-12-20 · F3 · DEC-6, DEC-10, task 2.8: the realising change's decision line names `.importlinter`, one clause in `spec-stewardship`'s *Records at archive*, offset by a cut there · the regenerated file is a guard finding
- 2026-12-20 · F3 · RISK-5 accepted: an edited component row is planned until the flip, out of every forbidden contract; a forbidden import then fails only on `develop` after the archive · no delta format (`source-changes` DEC-1)
- 2026-12-20 · F5 · D-3 and D-9: only the generator checks the `<root>.<name>` form · `architecture-records` sets no pattern for `package`
- 2026-12-20 · byte offset · cut: DEC-11 (inline delta is the MEDIUM default), the What Changes list, a duplicated anti-pattern, the Context versions (cited from the proposal), text-search line numbers, the task-size legend and rebase note, two restated matrix handlings; 1.6 folded into 1.5 (same files) · total stays 22,528

## Revision on round 2 decisions (2026-12-20)

R-A, R-B, R-E, R-F: owner, 2026-12-20: go on the main session's round 2 proposal (`/tmp/claude-1000/single-source-round-2.md`). Lines marked "planner choice" are detail added to make a decision buildable, not the owner's words.

- 2026-12-20 · R-A · DEC-2, D-6, D-7, INV-3, spec: the copy step reads `use-cases.csv` and copies each distinct `file` in `openspec/specs/<folder>/spec.md`; folder pattern and DEC-3's template rule kept · the use case stays where OpenSpec reads it
- 2026-12-20 · R-A · RISK-6 and task 2.1 (first of stage 2): the spike copied only from inside `architecture/`, a start path; a copy from `openspec/specs/`, outside the start paths, is unproven; on failure stage 2 stops and the lead brings it to the owner as a scope change · evidence gap stated
- 2026-12-20 · R-A · planner choice: one page per distinct file (two rows naming one file); an absent file skipped, but on a present row an error, exit 1; a `file` not of the form `openspec/specs/<folder>/spec.md` an error; script arguments `<use-cases.csv> <repo root> <out>` · a planned use case's file lands only at its archive
- 2026-12-20 · R-B · DEC-4, D-1, D-2, INV-2, error matrix, worked example, spec: contracts from present rows; a planned row beside a present row of its id ignored; a lone planned row stays an optional layer name; repeated id is an error only on two present or two not-present rows · RISK-5 deleted
- 2026-12-20 · R-F · DEC-4, D-4, D-5, error matrix, task 1.3, task 1.5, spec: a hand-written `.importlinter` (no marker) refuses write and check, exit 1, one line; `--overwrite` writes · PA-11's accepted overwrite withdrawn
- 2026-12-20 · R-F · planner choice: the flag is `--overwrite`, reached as `make architecture-derive OVERWRITE=1`; check mode also gives the hand-written line · one recovery line for both modes
- 2026-12-20 · R-E · success measure, tasks 1.4 and 2.6: acceptance extends `tests/fixtures/architecture-records` (`architecture-records` task 1.2); the own fixture `tests/fixtures/generated-views/` dropped, unit rows become test constants · planner choice: 1.4 adds C-3, C-4 and sets packages to D-3's form under root `fixture` where they differ
- 2026-12-20 · byte offset · cut: Why and DEC-1 tightened, outline shortened, one anti-pattern, three matrix rows restated by D-4 or D-8, Keep lines restating a step, "red; write" per task (one header line) · total 22,522 of 22,528

## Revision after the second cross-check (2026-12-20)

Main session choices that follow from round 2 (`/tmp/claude-1000/single-source-cross-check-2.md`), not the owner's words.

- 2026-12-20 · finding 2 · fixture path `tests/fixtures/sample-project/` in the success measure and the tasks header · the fixture `architecture-records` defines
- 2026-12-20 · finding 3 · `E` = `F/architecture/modules/architecture/examples` defined once in the tasks header; tasks 1.4 and 2.6 write `E/components.csv`, `E/use-cases.csv` · F is a project root
- 2026-12-20 · finding 5 · task 1.4: C-4 planned by `add-rate-limit`; C-3's reader on `F/architecture/readers.txt` · a planned row names a change folder in F; a reader must be on the list
- 2026-12-20 · finding 14 · second spike appended to `evidence/spike.md` (probes 10, 11); Context and D-6 cite it; D-6's stop clause cut; RISK-6 and task 2.1 shrink to a git URL, 2.1 building from a `file://` URL as stage 2's first build check · the copy from `openspec/specs/` is proven from the worktree and from git objects
- 2026-12-20 · bytes · total 22,345 of 22,528; nothing else cut
- 2026-12-20 · gate run 3 · 8.9, fail, 6 gaps fixed (`evidence/clarity-gate.md`); RISK-6 folded into RISK-2; R-0033 replaced by `docs/development/README.md` §9 (no file under `docs/rules/`) · planner choice: task 2.9's cuts are the `spec-stewardship` clause "; archive blocks on invalid deltas" and the guardrails' grooming clause on optional names and new contracts
- 2026-12-20 · gate run 4 · 9.1 inline, pass · total 22,523 of 22,528
- 2026-12-21 · knock-on of the owner ruling of 2026-12-21 (`use-case-requirements` DEC-1: use cases live in `architecture/use-cases/`) · PLAN-level, the bet holds: DEC-2, D-6, task 2.1 (test renamed `test_collector_reads_use_cases`) and the spec requirement copy from `architecture/use-cases/<folder>/spec.md`; the Why line and RISK-2 no longer name a path · total 22,474 of 22,528 · not re-gated
- 2026-12-21 · parked form · `design.md` and `tasks.md` removed under the owner's rule P-0017 (an EPIC whose `Starts after:` names an EPIC not yet archived carries no PLAN); the PLAN is derived again when the predecessors are archived; the dropped PLAN is at `eee2f0dd`; the proposal's citations of its D-5, its tasks 2.1 and 2.6, and `use-case-requirements` D-1 reworded · owner decision, 2026-12-21
- 2026-12-21 · DEC-11 new, DEC-1 widened · the wider RDF query set over the architecture records (MA 7) moves here; `architecture-records` keeps the rendering and one query test (its DEC-16, task 2.6); appetite MEDIUM to LARGE, as the dropped PLAN used 22,474 of 22,528 bytes without it · owner approval, 2026-12-21
- 2026-12-22 · re-shape · parked form lifted, P-0017 overridden for this round; DEC-3, DEC-4, DEC-8 to DEC-11 made true against today's repository; measure (c), A-1 to A-9 and RISK-5 new; one spec requirement and one scenario added · owner decision, 2026-12-22; each change and its fact in `inputs/portfolio-review-2026-12-22.md`
- 2026-12-22 · DEC-11 · the query list (one per relation) is a planner choice, assumed, not the owner's words · the owner moved the set here without naming its queries

## PLAN derived again (2026-12-22)

Every line is a planner choice or a fact found by a spike; none is the owner's words.

- 2026-12-22 · third spike · `evidence/spike.md`, probes 12 to 20, import-linter 11 to 14, the query texts · the dropped PLAN had never been built on a scaffolded site
- 2026-12-22 · D-6, D-7 · the copy step writes no `antora.yml`; `docs/antora.yml` lists the navigation file and holds the collector block · probe 12: the dropped design deleted the site's own navigation
- 2026-12-22 · RISK-2 · remote git URL proved by probe 16; the `file://` build dropped, Antora refuses it (probe 15) · the tests build the worktree
- 2026-12-22 · D-7, task 2.3, one spec scenario · `ci/docs.yaml.tmpl` gains `make install-antora` · assumed in scope: without it the use case pages are never published (probe 19); question for the owner
- 2026-12-22 · D-1 · a contract's name holds its id; no row title is written into the file · import-linter prints the name only; a title may hold `%`
- 2026-12-22 · D-4 · write mode on a marked file with no kept row also exits 1 · a silent no-op on a stale file
- 2026-12-22 · D-10 · the four query files lie directly in `scripts/quality/`; no make target · `make check-setup` compares only files there
- 2026-12-22 · D-8, measure (c), A-8 removed · tests seed copies of the fixture and never edit it · convention of `source-changes` D-9; `product-discovery` leaves the shared-files list for the fixture
- 2026-12-22 · note on `use-case-requirements` DEC-13 · "projection or link" replaced: `openspec/specs/` is generated from the use cases · its projection spike passed
- 2026-12-22 · RISK-6 · red architecture check from a new import until the archive flip · assumed accepted; follows from R-B; question for the owner
- 2026-12-22 · alignment · three changed rows of the `source-changes` contract table read again: A-5 reworded; "Watched folder" added to the relied-on table, no effect, the pages go to `build/`; tier row `fit` not used here · `source-changes` revised after its gate
- 2026-12-22 · INV-1 to INV-4 · proposed, not confirmed by the owner; row order is an ordinary test, not an invariant · question for the owner

## Revision after gate run 1 and the plan attack (2026-12-22)

The first two lines are the owner's; every other line is a planner choice. Findings and answers:
`evidence/clarity-gate.md`.

- 2026-12-22 · INV-1 to INV-4 · confirmed: "Confirm all four: INV-1 to INV-4 stand as written, each with its one property test." · owner (`inputs/qa.md`)
- 2026-12-22 · DEC-4 · "Also allow planned rows: the generated contracts also allow the imports that the change's planned row lists, so the branch stays green." · owner (`inputs/qa.md`); replaces R-B's "contracts from present rows"
- 2026-12-22 · D-1, D-2 · one rule set in `evidence/contract-cases.md`: the scaffold's six root folders stay claimed and ordered; a package that may be absent is optional and a wildcard; an empty package is not kept; a shared package adds up · proved on a real scaffold, 33 cases
- 2026-12-22 · D-2 · a table with only planned rows generates the file too · INV-1 as confirmed; the scaffold's own contracts are kept in the text, so nothing is lost
- 2026-12-22 · RISK-6 · reworded: a planned row merged before its code already loosens the contracts for every branch · follows from the owner's answer
- 2026-12-22 · D-4, D-5 · `--if-generated` for `records-flip`: a hand-written file is left alone, exit 0 · the flip has already happened; `check-architecture` still names the file
- 2026-12-22 · D-5 · `OVERWRITE` counts only as exactly `1` · INV-4
- 2026-12-22 · DEC-8, D-8 · import-linter 2.16 pinned in `requirements-quality.txt` and CI; Antora builds only with `RUN_ANTORA=1` · a generator change that breaks the contracts must fail CI; a download inside the parallel run must not
- 2026-12-22 · D-10 · draft rows never count, a planned driver or Blue use case closes a gap · the fixture's planned DR-2 shapes a present decision
- 2026-12-22 · tasks 1.4, 1.5 · swapped: the targets are wired first, then proved with the real import-linter
- 2026-12-22 · D-9 · the guardrails sentence stands before *When to add tiers* and says that the tiers, steps and contracts below are for a project without a component row · one sentence for the three passages of G8

## Amendment round (2026-12-22)

Under the owner's decision of 2026-12-22 that conflicts between open changes are fixed by small
amendments, each re-gated (`inputs/qa.md#amendment-round-2026-12-22`). How each was built in is a planner choice.

- 2026-12-22 · DEC-11, D-10 · amendment AM-2 of `architecture-coverage` taken: queries for `guarded_by` and `mitigated_by`; the re-check added `serves` · four queries become seven; the list stays assumed
- 2026-12-22 · D-10 · a draft rule or screen closes no gap, a planned one does; a screen on a Blue use case serves its White one · the counting rule of the first four; `product-discovery` lets a screen name either kind
- 2026-12-22 · tasks 3.3, 3.4 new · the former 3.3 is 3.5 · install comes after the texts
- 2026-12-22 · DEC-12, D-11, task 4.4 · amendment AM-4 of `artefact-governance` taken; one home for both rows, D-11, not D-5 and D-7; the task stands in stage 4, not after 2.4 · its lint needs the target `architecture-derive` of task 1.4, and stages 1 to 3 do not wait on each other
- 2026-12-22 · DEC-12 · `Starts after` gains `architecture-coverage`, `product-discovery` and `artefact-governance` · assumed: three tasks need their relations or registry
- 2026-12-22 · DEC-1 · a table of what was handed over and is not built, with where it goes · assumed: each returns as a new change
- 2026-12-22 · D-7, DEC-9, task 2.7, one spec scenario · an include that does not resolve fails the build · evidence: `architecture-coverage`, its spike
- 2026-12-22 · A-1 to A-4 · facts now, `use-case-requirements` is archived · read in `skills/architecture/assets/` and `tests/fixtures/sample-project/`
- 2026-12-22 · D-9, task 2.8 · the Blue template's words go in its opening comment · as built, that sentence is an HTML comment, not a placeholder

## Delivery decisions

- 2026-12-22 · D-12 · task 1.5 plan correction · contract cases 4, 5, 7 gain `orders` under "Code beside the scaffold" (the tests write it; rule 6) · contract-cases.md not edited, the tests rule
- 2026-12-22 · D-13 · task 1.6 plan correction · a doc-only scaffold has an `.importlinter` (scaffold.sh:418), so the test asserts it unchanged
- 2026-12-22 · D-14 · reviewer findings under the floor, rejected · ROOT_FOLDERS layer order has no parity test with dot-importlinter.tmpl; helper `error` shares its name with `except ... as error`; contract-cases.md and tasks.md 1.6 wording not updated (see D-12, D-13)
- 2026-12-23 · D-15 · task 4.3 plan correction · the changelog line for existing projects also names docs/stage_use_cases.py, else their docs build fails with the new descriptor · lead recommendation, stage 2 builder found it
- 2026-12-23 · D-16 · stage 2 security surface · the checker read the PR line "security surface: no" as yes (the collector runs the copy script; the script chooses published files) · accepted, tester ran, PR body corrected
- 2026-12-23 · D-17 · tester findings F1, F2 (Critical) on stage_use_cases.py · fixed in the one pass; csv.Error traceback and stderr forging rejected under the floor
- 2026-12-23 · D-18 · task 3.5 test overlays the page read · `records-rdf` depends on `check-records`, so the test lays F's `architecture/` over the scaffold's and runs `make page-read` first; `evidence/spike.md` line 164 is out of date · stands by recommendation
- 2026-12-23 · D-19 · checker findings under the floor, rejected · the `records-unserved-use-cases` test seeds no draft or planned subject row, and no draft Blue use case under a screen
- 2026-12-23 · D-19 · checker findings under the floor, rejected · the two `noqa` (F401, F811) are avoidable with `from tests import test_derive_importlinter as derive`
- 2026-12-23 · D-19 · checker findings under the floor, rejected · the tests do not cite the scenario names
- 2026-12-23 · D-20 · epic-end review, Critical: `records-dependent-components` counted a chain through a draft or planned component, against the spec · the query differs from the text in `evidence/spike.md`: it keeps a direct pair, a pair through one present component, or a pair with no unbuilt component between. Known gap: a chain of three or more steps is not listed when another chain between the same two runs through an unbuilt component (a property path cannot filter each step); it under-reports, never over-reports · undo: revert the query commit
- 2026-12-23 · D-21 · epic-end review findings under the floor, rejected · the guardrails do not name `OVERWRITE=1` for the first derive; three prose tests sit in `tests/test_derive_importlinter.py`; "the decision line" in `spec-stewardship` does not say whose
- 2026-12-23 · D-22 · archive reconciliation: the spec delta states that a chain through a draft or planned component does not count, and the gap of D-20; `proposal.md` records what was delivered and not got · the delta must be true of the code
- 2026-12-23 · D-23 · two requirements over 500 characters split into five, no change of meaning · `openspec validate --strict` fails on the warning
