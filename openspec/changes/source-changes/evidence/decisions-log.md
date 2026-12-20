# Decisions log: source-changes

- 2026-12-20, shaping: round 1 (Q-1 to Q-10) answered by main session defaults, shown to the owner
  (`inputs/qa.md`); DEC-1 to DEC-13 recorded in `proposal.md`.
- 2026-12-20, readiness check: passed inline; every DEC traced to a Q, the success measure has a
  baseline and a target, the demo is runnable on a fixture repository.
- 2026-12-20, DEC-13: the spec delta stays inline at LARGE, a deviation from the split rule; one
  capability, nine requirements.
- 2026-12-20, appetite: LARGE kept over MEDIUM; proposal, design and tasks measure 27,895 bytes,
  above MEDIUM's 22,528 (30,608 after the gate revision), with 11 tasks over three scripts and two
  skills.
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
