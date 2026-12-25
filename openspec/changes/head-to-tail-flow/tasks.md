> Derives from: the EPIC `head-to-tail-flow` in `proposal.md`

Stage 1 reads neither `prototype-first-workflow` nor `low-code-realisation`. **Stages 2 to 4 start
only when both are merged and archived**; the EPIC's `Starts after:` still governs when delivery
begins. No release is needed: the walks run on a pinned `develop` commit (D-1). Impact: stages 1, 2
and 4 change no code; fix tasks carry their own impact lines. One PR per stage. `EV` is
`openspec/changes/head-to-tail-flow/evidence`.

## 1. Stage 1: the fixed case

- [x] 1.1 Write and commit the case · D-2 · D-3 · D-4 · DEC-8 · small 30
  Files: `EV/cases.md`
  Steps: copy D-2's table, D-3's answers and D-4's three checks; name no style, phase or skill in the story.
  Keep: unchanged after this commit. Done when: all three are in the file.

## 2. Stage 2: the baseline walk and the fix plan (riskiest: 2.1)

- [x] 2.1 Pin the commit, run the baseline walk and measure it · D-1 · D-3 · D-4 · D-5 · D-6 · DEC-2 · DEC-5 · DEC-9
  Files: `EV/measure.md`, `EV/walk-baseline.md`
  Steps: pick D-1's pin and check it lists both `openspec/changes/archive/*-<id>` folders; run D-1
  with D-3's operator and D-5's counter; write `measure.md` (pin, model, CLI version, commands, the
  measures per segment) and `walk-baseline.md` (each turn: segment, what was asked, what was answered).
  Keep: `cases.md`. Done when: the walk has one of D-4's end states and every measure has a number.
- [x] 2.2 Record the breaks · D-8 · DEC-1 · DEC-3 · RISK-4
  Files: `EV/breaks.md`
  Steps: one row per break of `walk-baseline.md` and of the low-code trial, each with one outcome.
  Keep: no row without evidence. Done when: every non-zero count of `measure.md` has its rows.
- [x] 2.3 Plan the fixes and gate them · D-9 · DEC-6 · DEC-7
  Files: `openspec/changes/head-to-tail-flow/tasks.md`, `openspec/changes/head-to-tail-flow/specs/development-styles/spec.md`, `EV/clarity-gate.md`
  Steps: append the `3.<n>` tasks and roadmap lines; complete the delta spec; gate the added tasks.
  Keep: stages 1, 2 and 4. Done when: every `fix` break is in a task, `openspec validate
  head-to-tail-flow --strict` passes and the gate run is logged at 9 or more.

## 3. Stage 3: the fixes

The tasks `3.<n>` come from `EV/breaks.md`.

`FEATURE` is `tests/features/head-to-tail-flow.feature` and `TEXT` is `tests/test_head_to_tail_text.py`;
3.1 creates both and `make test` runs `TEXT`. Tasks 3.1, 3.2, 3.3, 3.4, 3.5, 3.7 and 3.8 add to both;
3.6 and 3.9 add to neither. 3.1 to 3.8 run in order.
Each scenario carries `# Proved by: tests/test_head_to_tail_text.py`, and its test compares the file's
text with whitespace collapsed. An edit is an `Old` block, found exactly once in the named file, and
the `New` block that replaces it, line for line as quoted, the task's two-space indent aside; an empty
`New` block removes the old lines.

- [x] 3.1 Discovery asks nothing already told or confirmed · D-8 · D-9 · B-1 · B-2 · D-16 · D-17 · INV-1 · small 5
  Files: `skills/product-discovery/SKILL.md`, `FEATURE`, `TEXT`
  Steps: scenarios "a told topic is not asked in the round" and "a confirmed claim is not asked again
  before the fate question"; the tests assert both `New` blocks are in the skill and "with only what
  they do not answer" and "note which rows they read and agree with" are not. Then the two edits.
  Old, `skills/product-discovery/SKILL.md`:
  ```text
  send one message, asked and worded as `live-conversation` says, with only what they do not answer:
  ```
  New:
  ```text
  send one message, asked and worded as `live-conversation` says, with only what neither they nor the
  person's messages so far answer (a told topic, or half of one, goes into the read-back as a claim):
  ```
  Old, `skills/product-discovery/SKILL.md`:
  ```text
  1. Show what each row records (screen row, use case text, ADR text) as `living-specification`'s
     *Read-back* says; note which rows they read and agree with.
  ```
  New:
  ```text
  1. Show what each row records (screen row, use case text, ADR text) as `living-specification`'s
     *Read-back* says. A row whose content the read-back or an accepted screen, with the choices made
     on it, confirmed is agreed: do not ask about it again. Ask only about what a text says that
     neither confirmed, in the same message as step 2's question.
     Their answer to the message that shows the rows counts as the reading.
  ```
  Impact: none, prose.
  Keep: both promotion approvals (item 3), the showing of each row, the round's table, the description.
  Done when: the two tests fail before the edit and pass after; `make lint` and `make test` pass.
- [x] 3.2 The architecture page cites the purpose and the out of scope list · D-8 · D-9 · B-3 · B-4 · small 4
  Files: `skills/architecture/references/architecture-index-page.md`, `FEATURE`, `TEXT`
  Steps: scenario "the architecture page does not write a recorded fact again"; the test asserts the
  first `New` block is in the page reference and "Out of scope as a short list" is not. Then the two
  edits; the second keeps the reference within the prose budget.
  Old, `skills/architecture/references/architecture-index-page.md`:
  ```text
  1. **Summary.** What this version delivers and what changed from the earlier plan, each change
     linked to its ADR.
  2. **Scope.** In scope as a table: service, what the user can do, use cases. Out of scope as a
     short list, with where it goes later.
  ```
  New:
  ```text
  1. **Summary.** The use cases delivered, by id, not the purpose again; what changed from the
     earlier plan, each change linked to its ADR.
  2. **Scope.** In scope as a table: service, what the user can do, use cases. Out of scope: one line
     naming the change whose story file or No-gos lists it, then only what no record holds yet.
  ```
  Old, `skills/architecture/references/architecture-index-page.md`:
  ```text
  Both check the architecture before code depends on it.
  When they run in a delivery is `epic-delivery`'s.
  ```
  New:
  ```text
  When they run in a delivery is `epic-delivery`'s.
  ```
  Impact: none, prose.
  Keep: items 3 to 11 and the status sentence of item 7.
  Done when: the test fails before the edit and passes after; `make lint` and `make test` pass.
- [x] 3.3 The scaffolded page prompts for the same · D-8 · D-9 · B-3 · B-4 · small 4
  Files: `skills/project-setup/assets/templates/architecture/modules/architecture/pages/index.adoc`,
  `FEATURE`, `TEXT`
  Steps: scenario "a scaffolded architecture page asks for no recorded fact again"; the test asserts
  both `New` blocks are in the template and "what this iteration delivers" and "capabilities
  deliberately left out" are not. Then the two edits.
  Old, `skills/project-setup/assets/templates/architecture/modules/architecture/pages/index.adoc`:
  ```text
  // Three to five sentences: what this iteration delivers and the few choices that shape it, each
  // linked to its decision record.
  ```
  New:
  ```text
  // The use cases delivered, by id, not the purpose again; what changed from the earlier plan, each
  // change linked to its decision record.
  ```
  Old, `skills/project-setup/assets/templates/architecture/modules/architecture/pages/index.adoc`:
  ```text
  *Out of scope* (later iterations): capabilities deliberately left out, or left to other systems.
  ```
  New:
  ```text
  *Out of scope*: one line naming the change whose story file or No-gos lists it, then only what no
  record holds yet.
  ```
  Impact: none, prose. No test, check script or other template reads the old text.
  Keep: every heading, table and include.
  Done when: the test fails before the edit and passes after; `make lint` and `make test` pass.
- [x] 3.4 Shaping asks and writes nothing already recorded · D-8 · D-9 · B-5 · B-7 · D-17 · INV-1 · small 3
  Files: `skills/epic-planning/SKILL.md`, `FEATURE`, `TEXT`
  Steps: scenarios "shaping does not ask what is already answered" and "a recorded no-go is cited";
  the tests assert "Never ask what a seed, story file, record row or the person already answers: take
  it." and "one already recorded is cited by its file, not rewritten" are in the skill. Then the two
  edits.
  Old, `skills/epic-planning/SKILL.md`:
  ```text
  **before** writing the EPIC. Rounds
  ```
  New:
  ```text
  **before** writing the EPIC.
     Never ask what a seed, story file, record row or the person already answers: take it. Rounds
  ```
  Old, `skills/epic-planning/SKILL.md`:
  ```text
  **no-gos** (mandatory)
  ```
  New:
  ```text
  **no-gos** (mandatory; one already recorded is cited by its file, not rewritten)
  ```
  Impact: none, prose.
  Keep: the round caps, the three interviews of step 2, the description.
  Done when: the two tests fail before the edit and pass after; `make lint` and `make test` pass.
- [x] 3.5 A waiting message of shaping says what comes next · D-8 · D-9 · B-6 · D-18 · small 2
  Files: `skills/epic-planning/SKILL.md`, `FEATURE`, `TEXT`
  Steps: scenario "a waiting message of shaping says what comes next"; the test asserts the added
  sentence is in the skill. Then the edit.
  Old, `skills/epic-planning/SKILL.md`:
  ```text
  in the form of `live-conversation`.
  ```
  New:
  ```text
  in the form of `live-conversation`.
     Each message that waits for the person says where the work stands, what comes next and the options.
  ```
  Impact: none, prose.
  Keep: as 3.4.
  Done when: the test fails before the edit and passes after; `make lint` and `make test` pass.
- [x] 3.6 Make room in the architecture prose · D-8 · D-9 · B-8 · B-9 · B-10 · small 0
  Files: `skills/architecture/SKILL.md`, `skills/architecture/references/business-requirements-to-architecture.md`
  Steps: split from 3.7 and 3.8, which would otherwise pass 3 files. No new test: deletions of text
  stated twice, held by the existing tests and lint. The three edits remove two sentences of
  `## Traceability` (*Before you hand over*, row 1, holds them), two names of `**Related:**` (*It does
  not own* names both) and row 2 of *Before you hand over* (the intro and *Diagrams* both say one C4
  question per diagram). After the edits run `make skill-inventory`: the shorter `**Related:**` changes
  the generated `architecture/modules/architecture/pages/catalogue-map.adoc`.
  Old, `skills/architecture/references/business-requirements-to-architecture.md`:
  ```text
  A decision you cannot trace is unjustified: add the requirement or remove the decision. A
  requirement you cannot trace to a decision is not architectural, or is a gap. Record explicit
  non-drivers (choices left for later) so they are not mistaken for gaps.
  ```
  New:
  ```text
  Record explicit non-drivers (choices left for later) so they are not mistaken for gaps.
  ```
  Old, `skills/architecture/SKILL.md`:
  ```text
  `conceptual-modelling`, `linkml-engineering`, `epic-delivery`
  ```
  New:
  ```text
  `epic-delivery`
  ```
  Old, `skills/architecture/SKILL.md`:
  ```text
  | Does each diagram answer exactly one C4 question in its level's notation? | Mixed levels | Split it per the checklist |
  ```
  New:
  ```text
  ```
  Impact: none, prose.
  Keep: every other sentence.
  Done when: `wc -c` gives 8894 for `SKILL.md` and 2406 for the reference; `make lint` and `make test`
  pass.
- [x] 3.7 Every module and HTTP server gets its row · D-8 · D-9 · B-8 · B-9 · B-10 · DEC-4 · INV-3 · D-23 · small 4
  Files: `skills/architecture/references/architecture-index-page.md`, `FEATURE`, `TEXT`
  Steps: scenario "every module and HTTP server has a row, an empty package and the start command
  included"; the test asserts the `**Rows.**` paragraph is in the page reference. Then the edit.
  Old, `skills/architecture/references/architecture-index-page.md`:
  ```text
  ## Consumer needs (a library)
  ```
  New:
  ```text
  **Rows.** A change plans each missing row: `components.csv`, one per module or package directly in
  the product package (empty ones and `__main__.py` too, the latter with no `package`);
  `contracts.csv`, one per HTTP server (no specification: `file` empty, `guarded_by` still due).

  ## Consumer needs (a library)
  ```
  Impact: none, prose.
  Keep: the empty `commons` scaffold package stays and gets a row, so the scaffold, the check scripts
  and `derive_importlinter.py` are unchanged.
  Done when: the test fails before the edit and passes after; `make lint` (the architecture prose
  budget, 24576 bytes) and `make test` pass.
- [x] 3.8 A change that adds a module or a server meets the row rule · D-8 · D-9 · B-8 · B-9 · B-10 · INV-3 · small 1
  Files: `skills/architecture/SKILL.md`, `FEATURE`, `TEXT`
  Steps: scenario "the records rule points to the rows a change plans"; the test asserts the added
  sentence is in the `**Records.**` paragraph. Then the edit.
  Old, `skills/architecture/SKILL.md`:
  ```text
  `read_by` is a person on `architecture/readers.txt`, never an agent.
  ```
  New:
  ```text
  `read_by` is a person on `architecture/readers.txt`, never an agent. Read `references/architecture-index-page.md` when adding a module or server: it adds the *Rows* rule.
  ```
  Impact: none, prose.
  Keep: the `**Records.**` paragraph stays one line; `SKILL.md` at most 9063 bytes.
  Done when: the test fails before the edit and passes after; `wc -c` gives 8996 for `SKILL.md`;
  `make lint` (the architecture prose budget, 24576 bytes) and `make test` pass.
- [x] 3.9 CHANGELOG lines for the fixes · D-9 · small 6
  Files: `CHANGELOG.md`
  Steps: under `## [Unreleased]`, in its `### Fixed` list (create it if absent), one line each for 3.1,
  3.2, 3.3, 3.4 and 3.5, and one for 3.7 with 3.8: the skill and what a person now sees. No test: no
  behaviour changes.
  Impact: none, prose.
  Keep: the other entries. Done when: six new lines, each naming its skill; `make lint` passes.

## 4. Stage 4: the second walk and the close

- [ ] 4.1 Run the second walk and measure it · D-1 · D-4 · D-7 · DEC-5 · DEC-8
  Files: `EV/measure.md`, `EV/walk-after.md`
  Steps: build D-7's ref and `diff -r`; move the baseline folder (D-3); run as 2.1; on a failed walk,
  do D-7's one rework and one more walk. Dropped when no break is `fix`.
  Keep: `cases.md` and D-1's values. Done when: the second row and D-7's pass or fail are written.
D-7's one rework is tasks 4.3 to 4.5 (D-32), done in that order before the third walk; each has the
form of stage 3 (`FEATURE`, `TEXT`, `Old` and `New` blocks).

- [ ] 4.3 The seed of a promotion is shown, not asked about · D-7 · D-8 · D-9 · B-11 · INV-1 · small 3
  Files: `skills/product-discovery/SKILL.md`, `FEATURE`, `TEXT`
  Steps: scenario "the seed of a promotion asks nothing already confirmed"; the test asserts the `New`
  block and that "read it back, then delete" is gone. Then the edit.
  Old, `skills/product-discovery/SKILL.md`:
  ```text
     [the seed form](assets/prototype-seed.md), read it back, then delete the rest of `prototype/`, never `prototype/model/`.
  ```
  New:
  ```text
     [the seed form](assets/prototype-seed.md), then delete the rest of `prototype/`, never
     `prototype/model/`. Say in the next message what the seed holds and that all of it is confirmed;
     ask only about a point that is new.
  ```
  Impact: none, prose.
  Keep: both promotion approvals, the commit of the prototype before the deletion.
  Done when: the test fails before the edit and passes after; `make lint` passes.
- [ ] 4.4 The interviews of shaping ask only what is new · D-7 · D-8 · D-9 · B-5 · INV-1 · small 4
  Files: `skills/epic-planning/SKILL.md`, `FEATURE`, `TEXT`
  Steps: scenario "shaping states a known check and does not ask about it"; the test asserts the `New`
  block. Then the edit.
  Old, `skills/epic-planning/SKILL.md`:
  ```text
     Never ask what a seed, story file, record row or the person already answers: take it. Rounds
  ```
  New:
  ```text
     Never ask what a seed, story file, record row or the person already answers: take it. This holds
     for the interviews below too: state a known check or invariant as taken, with its source and no
     question on it, never "what is wrong or missing?" over a list of known ones, and ask only about a
     new one, by itself. Rounds
  ```
  Impact: none, prose.
  Keep: the interviews, the risk question, the round caps, the test of B-5's first fix.
  Done when: the test fails before the edit and passes after; `make lint` passes.
- [ ] 4.5 The rows rule starts from the folder's list · D-7 · D-8 · D-9 · B-9 · INV-3 · small 4
  Files: `skills/architecture/references/architecture-index-page.md`, `FEATURE`, `TEXT`
  Steps: reword the scenario and the test of task 3.7 to the `New` block. Then the edit.
  Old, `skills/architecture/references/architecture-index-page.md`:
  ```text
  **Rows.** A change plans each missing row: `components.csv`, one per module or package directly in
  the product package (empty ones and `__main__.py` too, the latter with no `package`);
  `contracts.csv`, one per HTTP server
  ```
  New:
  ```text
  **Rows.** A change plans each missing row. `components.csv`: list the product package's folder, then
  one row per module or package in it, an empty one too. The start command `__main__.py` is one of
  them: it gets its own row, with no `package`. `contracts.csv`: one per HTTP server
  ```
  Impact: none, prose.
  Keep: D-23's `guarded_by` and D-27's sentence.
  Done when: the test fails before the edit and passes after; `make lint` (the architecture prose
  budget, 24576 bytes) passes.
- [ ] 4.2 Compare and report · D-7 · D-8 · DEC-3 · DEC-7 · RISK-6 · RISK-8
  Files: `EV/acceptance-report.md`, `CHANGELOG.md`
  Steps: both rows side by side; each break with what fixed it or why not; the DEC-3 candidates not
  done; the low-code fixes named as proven by scenario only; the INV-3 update and delete paths as
  "not exercised"; where the built application and its architecture page are.
  With no `fix` break: one row, delete `specs/` and set `skip_specs: true` in `.openspec.yaml`.
  Keep: numbers as measured. Done when: `make validate` passes.

## Roadmap

- [x] 1.1
- [x] 2.1
- [x] 2.2
- [x] 2.3
- [x] 3.1
- [x] 3.2
- [x] 3.3
- [x] 3.4
- [x] 3.5
- [x] 3.6
- [x] 3.7
- [x] 3.8
- [x] 3.9
- [ ] 4.1
- [ ] 4.3
- [ ] 4.4
- [ ] 4.5
- [ ] 4.2

## Verification

`make validate` green and D-7's verdict in `EV/measure.md`.
