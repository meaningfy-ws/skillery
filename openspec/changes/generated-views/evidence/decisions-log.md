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
