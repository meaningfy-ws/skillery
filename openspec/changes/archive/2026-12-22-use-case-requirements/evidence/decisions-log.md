# Decisions log: use-case-requirements

- 2026-12-20 · intake · seeds: session brief verbatim; two handovers as pointers only (owner decision, text not published)
- 2026-12-20 · spike · probes 1 to 8 on OpenSpec 1.4.1 and 2.4.1 (`evidence/spike.md`)
- 2026-12-20 · round 1 · answered by the main session, defaults shown to the owner (`inputs/qa.md`) · DEC-1 to DEC-11
- 2026-12-20 · readiness check · pass
- 2026-12-20 · plan attack · `plan-attacker`, 12 counterexamples:
  - PA-1 the README render creates `openspec/specs` before the link · fixed: D-4 order
  - PA-2 the use case folder may not exist when linked · fixed: D-4 `mkdir -p`; DEC-5
  - PA-3 `--no-docs` not covered · fixed: D-4, INV-2
  - PA-4 the dry run untested · fixed: task 2.5, spec scenario
  - PA-5 a retargeted link not caught · fixed: D-5 watches `openspec/specs`
  - PA-6 a README in the folder flagged · fixed: D-5 `/*/spec.md`
  - PA-7 2.4.1 not run in the fixture · accepted: RISK-8
  - PA-8 a new capability through the archive untested · fixed: spike probe 9, task 1.5
  - PA-9 INV-1's tests cannot fail · fixed: task 1.1 red cases
  - PA-10 RENAMED and MODIFIED from two changes · fixed: error matrix, the second rebases
  - PA-11 byte claim unmeasured · fixed: task 1.6 measures on the rebased file; RISK-3
  - PA-12 task 1.1 held two behaviours; mixed test module · fixed: tasks 1.1 to 1.5, D-6 two files
- 2026-12-20 · gate run 1 · `gate-runner` 8.8/10, 9 gaps · revised: delete cell, spec scenarios, `extra_globs`, PA paths, proposal DEC-2 and DEC-3 point to D-1 and D-2
- 2026-12-20 · gate run 2 · 9.2/10 pass
- 2026-12-20 · cross-check revision (PLAN-level; the bet holds) · resolutions are main session defaults, shown to the owner, not the owner's answers (`/tmp/claude-1000/single-source-cross-check.md`):
  - F1 `--no-docs` keeps `architecture/use-cases/` only · MODIFIED delta `specs/architecture-records/spec.md` "The folder renders where the pages did"; D-4; task 2.4 changes `architecture-records`' `--no-docs` test; Modified Capabilities
  - F2 a use case's typed fields had two homes · DEC-12 (the file keeps Level, primary actor, Refines; the row keeps standing and `file`; not chosen: the metadata line leaving the file); D-1, D-3, D-7; tasks 1.3, 1.5, 1.6, new 2.7 (changelog now 2.8); MODIFIED "Records are rows of one table per kind" and, because `refines` leaves the table, "Ids and relations"; RISK-6 widened to the row
  - F10 DEC-10 and task 2.2: the behaviour row of `living-specification`'s table of homes, offset inside its 6,144-byte body
  - F11a DEC-3 no longer claims `source-changes` and `generated-views` cite its form
  - byte offsets: What Changes points to `tasks.md`; Why, outline and costs tightened; path aliases `U`, `T` in `tasks.md`; repeated Keep lines folded into the header; RISK-5 dropped (moot: `architecture-records` DEC-1 places the folder outside any Antora module); RISK-9 merged into RISK-6; one anti-pattern row dropped (DEC-6 states it); total 22,528 of 22,528
- 2026-12-20 · round 2 revision (EPIC-level for DEC-1; `/tmp/claude-1000/single-source-round-2.md`) · owner, 2026-12-20: go on the main session's round 2 proposal (R-A, R-E); the detail below marked "planner" is a planner choice, not the owner's words:
  - R-A superseded DEC-1 (`openspec/specs` a relative link to `architecture/use-cases/`; Not: projection) · rewritten: the use case is `openspec/specs/<white-name-kebab>/spec.md`, an ordinary folder; Not: the link, a generated second file
  - R-A superseded DEC-6 (the guard watches the link's target) · planner: id kept for "the guard needs no change", since `K4_GLOBS`' `openspec/specs/*` already matches (`source-changes` design cites DEC-6)
  - R-A superseded DEC-10 (two truths, with and without the link) · rewritten: a spec a `use-cases.csv` row names is a use case; planner: the archive adding a use case adds its row and grooms the placeholder title and Purpose
  - R-A removed: old D-4 (scaffold link), D-5 (guard pattern), D-7 (`refines` out of `records.yaml`, now `architecture-records`' own), INV-2 (the link), RISK-2 (Windows link), tasks for the scaffold link, dry run, guard and `refines`, the `specs/architecture-records/` MODIFIED deltas (all three: `--no-docs`, row, relations); PA-1 to PA-6 are moot; spike probe 8 and the link parts of `evidence/spike.md` are moot
  - R-A DEC-4, DEC-5 reworded (no folder path from `architecture-records`; the row needs the tables); DEC-12 kept
  - R-E planner: `F` is the fixture project of `architecture-records` task 1.2, extended with `openspec/specs/process-request/spec.md`, the two rows' `file` cells and the change `add-rate-limit`; the old `tests/fixtures/use-case-project` is dropped; no planned `UC-W1` row for a MODIFIED delta (left to `source-changes`); the archived Blue use case is `UC-B1.2` because F already holds `UC-B1.1`
  - planner: new INV-2 (every use case id has its row; every present row's file holds it), D-4 `inv2_violations`, tasks 1.2 and 1.3, RISK-10 (another EPIC changes F's rows: wanted failure); tasks renumbered (no sibling cites them); D-6 became D-4
- 2026-12-20 · cross-check 2 revision (PLAN-level; `/tmp/claude-1000/single-source-cross-check-2.md`) · main session choices following from round 2:
  - finding 2: F is `tests/fixtures/sample-project/` (D-4, tasks header)
  - finding 3: `E` = `F/architecture/modules/architecture/examples` defined once in the tasks header; `E/use-cases.csv` in tasks 1.3, 1.5 and D-4
  - finding 4: a change adding a use case adds its planned row; its archive grooms the placeholder title and Purpose (DEC-10, spec "Stewardship names the use cases among the specs", task 2.2); ", and its row" cut from the error matrix
  - finding 5: task 1.5's row has a reader on `F/architecture/readers.txt`; Done when adds `architecture-records`' tests on F
  - finding 8: D-4: a MODIFIED delta changes the file, not the row (`source-changes` DEC-1); `UC-W1` gets no planned row
  - finding 10: MODIFIED delta `specs/living-specification/spec.md` "The table of homes states what is true today"; Modified Capabilities line; task 2.2 cuts "use cases" from the `architecture` row
  - finding 12: D-3 says "`SKILL.md`'s Use cases step", not a line number
- 2026-12-21 · re-shape to the handovers (EPIC-level for DEC-1) · owner ruling, 2026-12-21: where an EPIC differs from `architecture-records/inputs/seeds/handover-living-specification.md` (LS 10) it follows the handover. This ruling supersedes the owner's approval of DEC-1 on 2026-12-20 (R-A):
  - DEC-1 rewritten: the home is `architecture/use-cases/<white-name-kebab>/spec.md`; `openspec/specs/` is its projection (LS L228, L531)
  - DEC-13 new: spike 0.1 first; pass builds D-5 (projection, `check-specs`, absorb after archive), fail builds D-6 (relative link, R-A's old scaffold tasks restored as 4.1 and 4.2); the lead deletes the unbuilt group and logs it
  - DEC-6 rewritten: the guard is not changed here; `source-changes` watches `architecture/`, which holds the use cases; the old guard task is not restored; RISK-11 (unwatched until then)
  - DEC-10 rewritten: stewardship names `architecture/use-cases/` and `openspec/specs/` reaching it
  - DEC-12 narrowed: Level and actor stay in the file; `refines` is the row's (`architecture-records` DEC-2), so the Blue template drops `**Refines:**`
  - spec deltas: paths to `architecture/use-cases/`; new requirement "OpenSpec reads the use cases through openspec/specs"; the `living-specification` delta no longer forbids naming a source-folder path or generated spec files
  - Appetite MEDIUM to LARGE: the projection or link and its spike are new scope; 22,527 bytes before
  - open point for the owner: LS names `architecture/` at the root (L228, L531) and `openspec/architecture/` in its skills table (L462-463); this PLAN follows the root
  - not re-gated: the revised PLAN has not been through `plan-attacker` or `clarity-gate`
- 2026-12-21 · parked form · `design.md` and `tasks.md` removed under the owner's rule P-0017 (an EPIC whose `Starts after:` names an EPIC not yet archived carries no PLAN); the PLAN is derived again when the predecessors are archived; the dropped PLAN is at `eee2f0dd`; the proposal's citations of D-1, D-2, D-5, D-6 and task 0.1 reworded · owner decision, 2026-12-21
- 2026-12-22 · re-shape against the built predecessors (the bet holds) · owner, 2026-12-22: "Plan all four now: override P-0017 for this round" · each change with its fact in `inputs/portfolio-review-2026-12-22.md`; the Appetite's history (MEDIUM until the ruling of 2026-12-21) leaves the proposal; the gate runs of the dropped PLAN move to `evidence/clarity-gate-dropped-plan.md`
- 2026-12-22 · PLAN derived (`design.md`, `tasks.md`) with predecessors not all archived · owner, 2026-12-22: "Plan all four now: override P-0017 for this round". The lines below are planner choices; those marked "assumed" were not asked of the owner:
  - spike of DEC-13 run while planning, not as a first task · it decides the design, so the PLAN holds one branch · verdict pass, `evidence/spike-projection.md`
  - DEC-13 rewritten to the outcome; the link branch, its scaffold tasks and "the lead follows the verdict" leave · the scope (a projection and its freshness check) is the one the proposal already named
  - D-4: the marker carries a digest, and an unsafe state writes nothing · the dropped PLAN's projection removed any folder with no source and could overwrite an unabsorbed merge
  - assumed: a hand-written spec that no row names stays untouched with a note, exit 0 · the proposal's costs say the project moves it by hand
  - assumed: a documentation-only project gets the script, the folder, the targets and the enforced check · `scaffold.sh` gives it the Standard lists
  - assumed: D-6, the scaffold's `tests/conftest.py` accepts scenario ids as tags; What Changes names the file · the rabbit-hole allows what a tagged feature needs to pass the scaffold's gates; ids stay tags; the fallback is the id at the start of the scenario's name
  - `UC-W1` is titled "A client sends a request and gets an answer", as the built fixture row; "Process a request" of the dropped PLAN is not used; the folder stays `process-request`, which the rows name
  - withdrawn the same day (see A3 below): the four scaffold templates that call `openspec/specs/` the durable truth were to stay unchanged
  - assumed: the `UC-1` cell of the architecture index page is in scope (DEC-9)
  - INV-2 and INV-3 were proposed here and confirmed by the owner later the same day (last lines). The INV-2 accepted in round 1 (Q9) was the link's, removed on 2026-12-20; INV-1 rests on that round's main session default, shown to the owner, not on the owner's answer
  - deviation: the spec deltas were written by the planner, not a subagent, at LARGE · the planner is itself a subagent and its brief kept the work in one hand
- 2026-12-22 · gate run 1 · independent reader, 8.3/10, fail, 11 gaps (G1 to G11; answers in `evidence/clarity-gate.md`)
- 2026-12-22 · plan attack · 11 findings, 3 high · each checked in the files, A1, A2 and A4 also against OpenSpec 1.4.1 (`evidence/spike-projection.md`, P11 to P16); all fixed or their remainder accepted as a risk, none rejected:
  - A1 a failed archive then an absorb looks like success · fixed: `make specs-absorb CHANGE=<id>` refuses a change that is not archived and names each scenario id a use case loses; D-4, D-7, tasks 1.6 and 2.5. The loss itself (P13) is OpenSpec's: it is named, not prevented
  - A2 the `UC-` prefix, not the row, decided what is a use case · fixed: the row decides, in the spec and D-4; an archived `UC-` spec with no row exits 1; an id-less spec from an archive stays a note
  - A3 the scaffold's `AGENTS.md`, `MEMORY.md`, `config.yaml` and changes README make the copy win · fixed: D-9, new requirement · assumed, on the lead's recommendation, the owner to confirm · two tasks (3.5, 3.6) because a task holds at most three files
  - A4 a new file breaks the form and 2.3 passed · fixed: `form_violations`; 2.3 fails before the grooming and passes after; a Blue use case in the wrong folder is caught by the checker on the fixture and by D-7 step 4 in a project (accepted: RISK-6)
  - A5 sections with no home · fixed: D-1's table
  - A6 templates not validated by OpenSpec · fixed: task 4.2, `test_templates_validate`
  - A7 INV-3 had no named test · fixed: `test_no_command_loses_text` in 1.6, with the absorb on stale, missing and orphan
  - A8 the message led to a hand edit in the use case · fixed: the merged line says "after an archive"; an absorb touches only the named change's specs
  - A9 a false statement on documentation-only projects · fixed: Impact, D-5, task 3.2
  - A10 the byte claim unmeasured · fixed: drafted and measured, 543 and 20 bytes under
  - A11 nobody makes the planned row present · fixed: D-7 step 5, task 2.2
  - surplus: both anti-pattern rows cut
- 2026-12-22 · revision for the size cap · RISK-3 (the header states it), RISK-7, RISK-8 (into RISK-1) and RISK-13 dropped; DEC-1's "nothing in `openspec/specs/` is written by hand" reads "no use case", as hand-written specs stay; the Roadmap section reads "In order."
- 2026-12-22 · gate run 2 · planner, inline · score in `evidence/clarity-gate.md`
- 2026-12-22 · INV-2 and INV-3 confirmed · owner, 2026-12-22, passed on by the lead: "Confirm both: INV-2 and INV-3 stand as written and each gets a named test." (`inputs/qa.md`) · tests: `inv2_violations` with the tests its row names; `test_no_command_loses_text`
- 2026-12-22 · INV-1 marked proposed, not confirmed · it was not in that question and rests on a main session default (Q9)
- 2026-12-22 · INV-1 confirmed · owner, 2026-12-22, passed on by the lead: "Confirm: INV-1 stands as written; gate run 2 (9.1, scored by the planner) then passes." (`inputs/qa.md`) · gate run 2 passes
- 2026-12-22 · Records touched cites `architecture-records` at its archived path, as on `develop`

## Delivery decisions

2026-12-22 · stage 1 · D-10 · `specs-absorb` writes only in the archived change's folders (D-4) and only reports missing, stale and orphan copies elsewhere, exit 0, where the state table says "same" · undo: let those three states write outside the change in `absorb` of `project_specs.py`
2026-12-22 · stage 1 · D-11 · the 500-character limit counts the requirement body before its first scenario · undo: measure the first body line only in `form_violations`
2026-12-22 · stage 1 · D-12 · a header has a `UC-` id when any heading (title, requirement or scenario) starts with `UC-` · undo: narrow `UC_HEADER` to requirement headings
2026-12-22 · stage 1 · D-13 · `--absorb ""` exits 2 with the CHANGE message (with no argument at all: usage, exit 2), so task 3.1's Makefile target must pass `"$(CHANGE)"` quoted · undo: treat an absent argument as empty in `main`
2026-12-22 · stage 1 · D-14 · review under the floor: four warnings (C1, C2, C3, D1), none Critical, not fixed, listed in https://github.com/meaningfy-ws/skillery/issues/836 · undo: fix them from the issue in a later change
2026-12-22 · stage 1 · D-15 · checker finding accepted (verdict fail, one finding): INV-3's bulk path had no test; `test_no_command_loses_text_across_folders` runs every case as folders of one project, inside and outside the change, in every mode; no code change · undo: delete that test
2026-12-22 · stage 2 · D-16 · checker finding on the small-stage count accepted: the count is 5, not 0, because the workflow file excludes only `tests/` and `docs/`; the PR body is corrected, the review skip stands (5 is at most 150) · undo: none
2026-12-22 · stage 2 · D-17 · checker finding on the security surface rejected, the line stays `no`: the only subprocess calls are in tests, with fixed argv lists, no shell and no untrusted input, and no access control, secret, trust-boundary parser or served file is touched · undo: set `yes` and run the tester
2026-12-22 · stage 3 · D-18 · `pytest_bdd_apply_tag` in the template conftest carries `optionalhook=True`: without it 15 scaffold tests fail to collect where pytest-bdd is not installed (unknown hook); the checker reproduced it; a misspelt hook name would no longer be reported, the test calls it by name · undo: drop the argument and require pytest-bdd in the scaffold
2026-12-22 · stage 3 · D-19 · checker findings F1 (`skills/project-setup/references/agentic-setup.md:25` still says the specs win) and F2 (new tests do not name the spec scenarios), both Low, rejected under the floor and listed in https://github.com/meaningfy-ws/skillery/issues/836, with the stale `scaffold_agentic` comment in `scaffold.sh:311` · undo: fix them from the issue in a later change
2026-12-22 · stage 3 · D-20 · review skipped (small stage, 79 added lines, at most 150); the checker read the stage diff and passed it, verdict pass, findings 2, accepted 0 · undo: none
2026-12-22 · stage 4 · D-21 · epic-end review (correctness 5 warnings, design 3 warnings), none Critical, all rejected under the floor and listed in https://github.com/meaningfy-ws/skillery/issues/836 · undo: fix them from the issue in a later change
