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
