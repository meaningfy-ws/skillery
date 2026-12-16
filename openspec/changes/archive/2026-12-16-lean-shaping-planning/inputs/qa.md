# Q&A record: lean-shaping-planning

Secondary, never groomed. Seed: `seeds/planning-artefact-analysis-2026-12-16.md`. Two rounds on
2026-12-16, the owner present. Owner's brief: "shape lean-shaping-planning; this epic must address
both epic shaping and epic planning … how to make super efficient and lean epics".

Read at intake: the seed; `skills/epic-planning` (SKILL.md 16,797 bytes, references); `clarity-gate`
and its checklist; `agents/epic-planner.md`, `plan-attacker.md`, `gate-runner.md`; the template
source `skills/project-setup/assets/openspec-schema/meaningfy/`; `epic-delivery` SKILL.md lines 133
and 168 (Delivery decisions in `design.md`); `tools/repo_lint/lint.py` `design_budget`;
`openspec/specs/epic-shape/spec.md`; rules P-0003, P-0006, P-0010, P-0011.

## Round 1

## Q: Appetite and scope
- Asked because: the change spans two skills, three agents, the templates, the lint and one
  `epic-delivery` rule; active changes could be migrated or left.
- Answer: LARGE, plus rewriting the open changes to the new shape.
- → DEC-1, DEC-12

## Q: One session for shaping and planning
- Asked because: `agents/epic-planner.md` says "two sessions, never both in one" (`stage-sessions`
  DEC-10, D-36: the context grew), while `openspec/specs/epic-shape` says the PLAN is derived and
  gated while shaping.
- Answer: one session at every appetite; the agent asks the owner to compact at the boundary; a
  fresh session or the bot only when the owner leaves.
- → DEC-2

## Q: How to bound the size
- Asked because: only `design.md` has a budget; designs land just under it and the overflow moves
  to `proposal.md` and `tasks.md`.
- Answer: one lint-checked budget on proposal + design + tasks: TINY 6, SMALL 14, MEDIUM 22, LARGE
  32, VERY LARGE 44 KB; `inputs/` and `evidence/` excluded; existing changes grandfathered (until
  the migration, by DEC-12).
- → DEC-3

## Q: Gate changes
- Asked because: the gate's minimums and the six-path invariant cells reward padding.
- Answer: all four: necessity item 14 with a surplus question for `plan-attacker`; minimums become
  rows naming this change's risks, fewer with a reason; a write path that cannot break an
  invariant is written `none`; a mechanical plan lint before gate run 1.
- → DEC-4, DEC-5

## Round 2

## Q: Decisions taken by recommendation
- Asked because: six choices follow from the seed and need the owner's yes.
- Answer: accept all: (a) history and delivery decisions to `evidence/decisions-log.md`; (b)
  skeletons, Why before Appetite, the bet in 15 lines; (c) short `D-n` citations resolved by the
  lint; (d) a parked EPIC drops its PLAN; (e) `epic-planning` SKILL.md ends under 16,797 bytes;
  (f) later EPICs of an initiative compact rather than start fresh.
- → DEC-6 to DEC-11, DEC-2

## Q: Invariants
- Answer: confirm all three, each with a test on every write path.
  - INV-1: after the migration every active change fits its whole-change budget, and
    `.design-budget-exempt` is gone. Holds: a LARGE change at 31 KB. Breaks: one at 33 KB.
  - INV-2: a migrated change keeps every DEC, no-go, scenario and task acceptance of its earlier
    version. Holds: the fact checklist lists each as kept or merged. Breaks: a no-go disappears.
  - INV-3: no shaped `proposal.md`, `design.md` or `tasks.md` holds a history marker (`STATUS`,
    `superseded`, `Amended`, `As delivered`). Holds: the re-shaped DEC is rewritten in place.
    Breaks: "DEC-5 (superseded by DEC-18)" stays listed.

## Q: What the EPIC must prove
- Answer: all four. (1) This EPIC, shaped and planned in one session, fits LARGE 32 KB and passes
  the gate at 9 or above. (2) The plan lint fails on a STATUS banner, a superseded DEC, an
  unresolved `D-n` and an over-budget change. (3) Each migrated change passes `openspec validate
  --strict` and its fact checklist. (4) `@manual`: the agent asks for `/compact` at the
  shape-to-plan boundary. The speed measure was offered and not chosen.

## Q: Risks
- Answer: accept as mitigated.
  - RISK-1: the migration collides with sessions working on those changes. Migrate a change only
    when its worktree is clean and no live session holds it; one PR per change.
  - RISK-2: shorter docs lose a fact a builder needs. The fact checklist (INV-2) and the gate.
  - RISK-3: budgets make prose cramped rather than scoped. History and duplicates are cut first;
    the budgets are reviewed after three EPICs.
  - RISK-4: the gate scores short PLANs lower. Item 14 and the new minimums land together.

## Closing round (planning)

## Q: Scenario sign-off, migration edge cases, planning decisions
- Asked because: the gate passed (run 2, 9.2/10); `epic-planning` step 8 closes with one round.
- Answer: scenarios signed off. A change that cannot fit its budget without losing a fact stops
  for the owner (split, cut scope, raise appetite). Clean-up (tasks 4.2, 4.3) waits for an empty
  pending list. D-11, D-12 and RISK-5 accepted; merge on local gates (P-0009); no external library.
- → design error matrix, D-2, D-11, D-12
