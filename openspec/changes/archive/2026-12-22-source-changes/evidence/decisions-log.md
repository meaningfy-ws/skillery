# Decisions log: source-changes

- 2026-12-20, shaping: round 1 (Q-1 to Q-10) answered by main session defaults, shown to the owner
  (`inputs/qa.md`); DEC-1 to DEC-13 recorded in `proposal.md`.
- 2026-12-20, readiness check: passed inline; every DEC traced to a Q, the success measure has a
  baseline and a target, the demo is runnable on a fixture repository.
- 2026-12-20, DEC-13: the spec delta stays inline at LARGE, a deviation from the split rule; one
  capability, nine requirements at shaping, eleven after round 2.
- 2026-12-20, appetite: LARGE kept over MEDIUM; proposal, design and tasks measure 27,895 bytes,
  above MEDIUM's 22,528 (30,608 after the gate revision), with 11 tasks over three scripts and two
  skills at shaping; after round 2, 13 tasks and about 32,400 bytes.
- 2026-12-20, plan attack (`plan-attacker`): 11 counterexamples, all folded in. Source findings lift
  only from the branch's own lines (D-1, D-3); `wording only` needs the ADR id, the base is parsed
  lazily and only its columns compared (D-2); the flip decodes `utf-8-sig`, uses `newline=""` and an
  anchored archive match (D-4); INV-1 restated for a flipped row's quoting; the shaping-order and
  repair-PR rows added to the error matrix; the spec excludes record tables from ride-along; task
  1.2 split into 1.2 and 1.3, the archived-lines task merged into 1.1.
- 2026-12-20, gate run 1 (`gate-runner`) 8.7, 7 gaps, revised: INV-1 and INV-2 path cells,
  DEC-5 and DEC-6 shortened to links (DEC-6 now excludes record tables), paths for the schema, the
  branch convention and the claimed phrases, the Q-10 DEC range, a git-failure error row, RISK-5 and
  RISK-6 moved to Open Questions, task size units. The proposal's Success measure and Demo stay: the
  EPIC requires them.
- 2026-12-20, scenario sign-off: skipped (R-0033).
- 2026-12-20, PLAN revised after the initiative cross-check (`/tmp/claude-1000/single-source-cross-check.md`);
  each resolution is a main session default, shown to the owner, not the owner's answer.
  F2: D-6 and the spec exempt `use-cases.csv` as they exempt `architecture/use-cases/`; DEC-6 says
  so. F4: `integrity-guard` has no task fixing the archive match, so it is this EPIC's: new D-10
  (the third K4 glob matches only `openspec/changes/<x>/specs/...` with `<x>` not `archive`), task
  1.4 test-first, a spec requirement, DEC-4 cites D-10; RISK-4, its error row and the no-go line no
  longer assume `integrity-guard` fixes it; `inputs/qa.md` F-3 is left as recorded (secondary).
  F6: `check_records.py` dropped from the Starts-after shared-files clause. F8: D-6 fails any path
  under the pages folder, ride-along or not; task 3.1 and two spec rows. F9: DEC-1 and the outline
  read "planned once read back, draft until then". Consistent with `generated-views` starting after
  this EPIC and making `records-flip` run `architecture-derive` (no edit needed here).
- 2026-12-20, PLAN revised on the round 2 decisions (`/tmp/claude-1000/single-source-round-2.md`),
  owner, 2026-12-20: go on the main session's round 2 proposal. Proposal, design, tasks and spec
  rewritten as one PLAN.
  R-B: DEC-1 rewritten (planned row of the same id beside the present row; new record a planned row
  alone; uniqueness cited from `architecture-records`); the costs "present text only in history"
  and "the source shows the new text during a build" deleted, the cut-change cost kept; DEC-3 and
  D-2 widened from present ADRs to present rows of every table; DEC-5 and D-4 rewritten (new row,
  replacing row, other change's row, ADR with `supersedes`); INV-1, worked example, demo, spec.
  R-C: new DEC-14; D-2 `read-back void` and `readers changed`; tasks 1.4, 1.5; two spec requirements.
  R-A: D-6 and the spec drop the `architecture/use-cases/` exemption, keep `use-cases.csv`; D-1, the
  spec and task 1.1 drop the use case K4 clause; `use-case-requirements` DEC-6 no longer cited.
  R-D: RISK-6 deleted; D-9 says CI installs LinkML through `architecture-records`.
  R-E: D-9, tasks and the success measure use copies of `tests/fixtures/architecture-records/`.
  R-G: D-10, old task 1.4 and the archived-delta requirement removed; RISK-4 and its error row
  removed (the direct fix PR of 2026-12-20 lands first, stated in DEC-4 and Context); tasks 1.4 and
  1.5 are new tasks.
  R-H: `**Precondition:**` line under Starts after.
  Planner choices, not the owner's words: meaning cells = every column but `status`, `realised_by`,
  `read_by`, `read_on`; rows keyed by id and class; the archive PR compares a present row with the
  base's planned row of an archived change; `present record rewritten` covers every table, removal
  only in `decisions.csv`; `read-back void` is lifted by no line, only a later ISO `read_on`, and a
  `read_on` that is no date counts as not later; `readers changed` lifts only with the path and the
  word `readers`; the replacing record takes the present row's place; a repeated id stops the step
  with exit 2; two changes planning one id wait for each other; tests copy the fixture and never
  edit it; `pages/decisions/adr-0003.adoc` replaces `pages/adr/0003.adoc` in the spec outline.
- 2026-12-20, second cross-check (`/tmp/claude-1000/single-source-cross-check-2.md`), findings 1,
  2, 3, 6, 7, 9, 13 applied as main session choices following from round 2: the worked example and
  the flip scenario use DR-8 (the fixture has DR-7); the fixture is `tests/fixtures/sample-project/`,
  copied into `tmp_path` (a project root), its task number no longer cited; `check_records.py
  <architecture-dir> <schema>`; `READERS` is `architecture/readers.txt` and the error-matrix row on
  the unknown readers path and `file` cell is deleted; "fix PR #767" replaces "the direct fix PR of
  2026-12-20" (also in design Context); spec scenarios edit DR-3's and DR-2's `title`.
- 2026-12-21, re-shape to the handovers (EPIC-level for DEC-9): owner ruling, 2026-12-21: where an
  EPIC differs from the handovers it follows them. DEC-9 rewritten: the model lives in
  `architecture/model/` (LS L228, L234, L264, L532), replacing "the model stays in `model/`"; the
  move was a no-go and is now scope. Planner choices: D-10 (scaffold path, `MODEL_DIR ?=
  architecture/model` in `Makefile.tmpl`, the skill texts that name `model/`, a `grep` sweep for
  any other hit); tasks 3.4 to 3.8 (stage 4, changelog stage 5); RISK-5 (a repository still on
  `model/` is unwatched; `check-setup` shows it). D-1 `SOURCE = ("architecture/",)`; DEC-2 and
  the spec now say the model and use cases are inside it. D-6 skips `architecture/use-cases/`
  (`use-case-requirements` DEC-1: use cases change with spec deltas) and gives the modelling shape
  under `architecture/model/`. DEC-4 adds the use case files an archive touches. Task 3.3 loses
  its `model/` test (now 3.4). `conformance-and-drift` archived added to Starts after, for
  `check-setup` and the manifest. Appetite `LARGE` to `VERY LARGE` (the migration; 32,347 bytes
  before). Open for the owner: where an external model consumed at a pinned version sits. Not
  re-gated: the revised PLAN has not been through `plan-attacker` or `clarity-gate`.
- 2026-12-21, parked form: `design.md` and `tasks.md` removed under the owner's rule P-0017 (an
  EPIC whose `Starts after:` names an EPIC not yet archived carries no PLAN); the PLAN is derived
  again when `architecture-records`, `use-case-requirements` and `conformance-and-drift` are
  archived; the dropped PLAN is at `10294e05`; the proposal's citations of D-1 to D-4, D-6, D-8,
  D-10, `design.md` and "stage 1" reworded. Owner decision, 2026-12-21.
- 2026-12-22, re-shape against the merged code (portfolio review): the owner overrode P-0017 for this
  round, so the EPIC is no longer parked. No DEC changed its decision; DEC-4, DEC-8, DEC-9, DEC-10,
  DEC-13 and DEC-14 are corrected to the code as built; new section "Assumed from
  `use-case-requirements` (not built)" (A-1 to A-6); new MODIFIED delta `test-integrity-guard`. Rows
  and reasons: `inputs/portfolio-review-2026-12-22.md`. The gate runs 1 to 4 scored the dropped
  PLAN, not the one still to be written.
- 2026-12-22, PLAN derived again (`design.md`, `tasks.md`; the dropped one is at `710ba65b^`) under the
  owner's override of P-0017, against the merged code and the PLAN of `use-case-requirements`.
  Proposal: A-1 to A-6 restated from that PLAN, the link alternative dropped; DEC-4 adds the use case
  copy, DEC-5 the place after `make specs-absorb CHANGE=<id>` and before `make specs-project`, where the
  step replaces the hand edit of that PLAN's D-7 step 5 (revised since, see the alignment entry below); no DEC changed its decision. Shared files
  corrected: `mutation-on-changed-code` also edits `check_test_integrity.py` and its test, so the
  "Shared files" row of `inputs/portfolio-review-2026-12-22.md` is out of date; `product-discovery`
  and `roadmap-dates` added. The spec delta gains one scenario (a late archive step) and three
  narrower wordings.
- 2026-12-22, planner choices, not the owner's words: the source rule runs before every other guard
  rule (D-1); the record comparison accepts any archived change, not only one archived on the
  branch, so a forgotten step can be repaired (D-2); a lifting line's id is not the record's own,
  since an ADR id has the form of a decision id (D-2); `readers` counts only outside the path, which
  contains it (D-2); an archived folder is the branch's own when absent at the merge base (D-3); the
  claimed-row rule is a new function and `check()` stays as it is (D-5, D-11); a replacing row lands
  as planned before the pull request that flips it (error matrix); INV-3's update and replace paths
  have their own tests.
- 2026-12-22, impact: GitNexus rates `main` and `check` of `check_records.py` CRITICAL (28 and 23
  dependants). The listed processes belong to scripts that do not import it; a clash on the name
  `main` is inferred, not proven. Handled as D-11: task 2.2 edits `main` alone.
- 2026-12-22, assumptions waiting for the owner: (a) no project with read-back records is named, so
  the precondition is open and blocks delivery, not planning; (b) an external model at a pinned
  version is out of scope; (c) generated files under `architecture/model/generated/` are watched.
- 2026-12-22, aligned to the revised PLAN of `use-case-requirements` (its D-4, D-7, D-9): A-2 holds
  the six archive steps; `records-flip` replaces only the hand setting of planned rows to present,
  the row of a removed use case is still deleted by hand; A-4 the row rule; A-5 the truth wording.
  Its scenario "The skill states the row rule and the archive steps" names that hand edit, so this
  change owes a MODIFIED delta on `use-case-requirements`; its text is copied from an unbuilt delta
  and is copied again when that change is archived. No DEC changed its decision.
- 2026-12-22, planner choice, not the owner's words: a documentation-only project now has use cases
  and their archive steps, so `flip_records.py` is rendered wherever `openspec/` is (D-7), not for
  code archetypes only. Not: a second, by-hand order in the skill for those projects.
- 2026-12-22, owner: INV-1 to INV-3 confirmed as written (`inputs/qa.md`, Q-11).
- 2026-12-22, revised once on gate run 5 (8.8, 10 gaps) and the plan attack (12 findings); the answers
  one by one are in `clarity-gate.md`. Verified by running throwaway prototypes, not the scripts to
  be built: the row comparison on every row of the spec outline (33 of 33) and on copies of the
  fixture tables; the flip on 20,000 generated tables (untouched records keep their bytes, twice
  equals once); the id match with the guard's own `holds()`, the own lines with its own `added()`;
  the ride-along form on six lines.
- 2026-12-22, planner choices of that revision, not the owner's words: a present row that loses
  `present` is a rewrite, in every table (DEC-3); a present row deleted outright is not, except in
  `decisions.csv`. A2 asked for the wider rule; rejected, because the proposal lets a record be
  removed under a decision line, no `wording only` line could honestly lift it, and a deletion is
  visible as such. Cost: a row deleted in one branch and added anew in a later one is two reviewed
  lines, not a rewrite. A reading is any base row with an ISO `read_on`, a draft's included, so an
  old date cannot vouch for a new text through a draft. A planned row made present by hand with the
  text that was read gives only `source changed`. `check-fit` passes
  `architecture/model/generated/`, the guard does not. The ride-along line has one fixed form, so
  the example in `living-specification` changes with it. D-11 dropped: task 2.2 edits `main` alone,
  the reason stands in the impact entry above.
- 2026-12-22, amendment round (owner's decision: `inputs/qa.md`, *Amendment round*); the source is
  `evidence/amendments.md` of each change:
  - `architecture-coverage` AM-1, taken: D-4 step 2 and task 2.1 read every `*.csv` of the folder.
  - `artefact-governance` AM-1, taken: DEC-2, D-1, D-2, task 1.2, two spec scenarios. Added: the cell is
    normalised, since `./contracts/x.yaml` never equals a git path.
  - `artefact-governance` AM-2, adapted: D-7, new task 3.4 (task 3.2 is at three files), only when the
    registry is on `develop`. The rows `use-cases`, `use-case-files` and `model-files` do not cite
    `fit`: D-6 passes them unread, so citing it would claim a check that does not run.
  - `artefact-governance` AM-3, adapted: D-10, tasks 4.3 and 4.5, new task 4.9. Not in the amendment:
    its recipes then live in `Makefile.tmpl`, so the `SCHEMA` line of task 4.5 falls away, and its
    `tests/test_model_targets.py` names the old folder.
  - Stale text: `use-case-requirements` is delivered and archived. A-1 to A-6 read again and unchanged;
    the MODIFIED delta matches its living spec but for the flip, so the recopy owed above is done.
- 2026-12-22, assumed in that round, not the owner's words: (a) a file a present row names outside
  `architecture/` is watched by the guard only, so `check-fit` passes a development change that edits
  it; (b) `check-fit` stays silent in the CI job of `artefact-governance` (`design.md`, Open
  Questions); (c) a file only a planned row names is not watched.

## Delivery decisions

- 2026-12-22 · D-1 · stage 1: `design.md` D-3 says only a source finding lifts from own lines; the D-2 table and the spec say `rewritten` and `readers changed` also lift from an own line. The builder followed the D-2 table and the spec, the more specific text. Recommendation taken, no scope change.
- 2026-12-22 · D-2 · stage 1: the checker found the surface label wrong: the diff adds `git()` calls, a subprocess. The label is now `security surface: yes`. The tester does not run: the calls reuse the guard's existing `git()` helper (an argument list, no shell, refs from `merge-base`, paths after `--`) and open no new trust boundary; the tester's attack would be a path or ref injected into the argument list, which cannot reach a shell. Recommendation taken, no scope change.
- 2026-12-22 · D-3 · stage 3: the checker found the surface label wrong: `check_fit.py` runs `git()` (a subprocess) with `BASE` from the command line. The label is now `security surface: yes`. The tester does not run: the calls reuse the guard's `git()` helper (an argument list, no shell, no write), and the branch and paths are read-only inputs. Recommendation taken, no scope change.
- 2026-12-22 · D-4 · stage 5: the checker found one unmet item: `spec-stewardship` step 5 did not say that `make records-flip` makes planned rows present, as the use-case-requirements delta requires. One fixer added the clause and its assert (commit 6cef526c); full gates re-run green. Recommendation taken, no scope change.
- 2026-12-22 · D-5 · close: docs decision at accept: no docs owed (`evidence/docs-owed.md`); the skill text was updated in stage 5 by its builder. Recommendation taken, no scope change.
- Under the floor, stage 5 reviews (none Critical): seven findings in issue #859 (comment 7958350819).
- Under the floor, stage 1 reviews (none Critical): three findings in issue #859.
- Under the floor, stage 2 reviews (none Critical): four findings in issue #859 (a repeated header cell accepted by `flip_records.py`, raised by both lenses; an `OSError` on write escaping as a traceback; one overlong docstring line in `check_records.py`).
