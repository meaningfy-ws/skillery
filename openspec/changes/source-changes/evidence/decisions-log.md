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
