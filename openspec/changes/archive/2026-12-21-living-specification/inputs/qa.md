# Shaping record: living-specification (2026-12-20)

Secondary input, never groomed. Shaped by a planner subagent, which cannot ask the owner: round 1
goes to the main session, which asks the owner and returns the answers.

## Input set

- `seeds/handover-living-specification.md` and `seeds/handover-modelling-architecture.md`: pointers
  to the two handovers, read in full outside the repository; the sections used are named there.
- `seeds/session-brief.md`: the main session's triage, verbatim.
- Parent: the pseudo-EPIC `requirements-analysis-and-change-derivation` (worktree
  `.worktrees/requirements-analysis-and-change-derivation`, not yet on `develop`): `proposal.md`,
  `derivations.md` (row "LS 1, LS 11, LS 6 (the four questions), MA 8 (ride-along rule)").
- Method: `skills/epic-planning/SKILL.md` and its four references; `clarity-gate`, `bdd-gherkin`,
  `live-conversation`; `AGENTS.md`; `docs/development/README.md` (§2 principle 5, §3, §9);
  `docs/development/creating-skills.md`; `skill-budget.yaml`; `bundles.yaml`; `tests/ownership.yaml`;
  `tests/scenarios/README.md`; `docs/rules/` (P-0003, P-0006, P-0010, P-0014).
- Precedent: `openspec/changes/archive/2026-12-20-shape-kinds/` (`proposal.md`, `inputs/qa.md`,
  `inputs/seeds/`).
- Skills read for what they already own: `spec-stewardship` (whole), `technical-writing` (body to
  line 40), `test-strategy` (Verification and validation), `epic-delivery` line 19,
  `clarity-gate` (lightweight check), `conceptual-modelling` (validation, terminology-management),
  `project-setup` (`references/agentic-setup.md` on memory, hand-over table),
  `skill-orchestration/references/meaningfy-building.md`.

## Facts found while reading (they correct or complete the brief)

- **F-1 The parent exists.** `derivations.md` of the pseudo-EPIC records this EPIC's packages and
  that `architecture-records` and `use-case-requirements` start after `living-specification`. The
  proposal cites it on its Parents line.
- **F-2 Bundle requires decide who may delegate to the skill.** `meaningfy-building` requires
  `meaningfy-architecture`; `meaningfy-architecture` and `meaningfy-core` require nothing. Placed in
  `meaningfy-building`, the skill can be named on a `**Delegates:**` line by `epic-planning` and
  `spec-stewardship` only; `architecture`, `conceptual-modelling` (architecture bundle) and
  `technical-writing` (core) may name it on their Related line only, and a person who installs
  `meaningfy-architecture` alone does not get it. Placed in `meaningfy-architecture`, every
  building and architecture skill may delegate to it, and every installer of either bundle has it.
- **F-3 Two of the brief's rules are owned elsewhere.** "Agents verify, people validate" is
  `test-strategy`'s (*Verification and validation*), repeated in `epic-delivery` line 19.
  "Planned versus present marked" and "single source" are items of `clarity-gate`'s lightweight
  check; "terms are cited, not restated" is `conceptual-modelling`'s terminology management. The
  new skill cites these, it does not restate them.
- **F-4 The memory contradiction is one line, not two skills.** `project-setup`
  (`references/agentic-setup.md` line 24 and its hand-over row) already defines `MEMORY.md` as a
  pointer index of at most 200 lines that loses to `openspec/specs/`, with `openspec/config.yaml`'s
  `context:` as the orientation index of record; `spec-stewardship` line 70 agrees. Only
  `technical-writing` line 19 differs: it treats `MEMORY.md` as the source of a project's terms.
  The fix is that one line, in `meaningfy-core` (16,512 bytes of headroom).
- **F-5 Headroom** (body plus references, frontmatter excluded, counted by the planner; to be
  re-measured by `prose_budget` in phase B): `epic-planning` 152 bytes, `project-setup` 111,
  `architecture` 41, `skill-orchestration` 5,851, `conceptual-modelling` 11,734,
  `technical-writing` 16,512, `spec-stewardship` 18,611, `live-conversation` 20,860.
- **F-6 The fit test as handed over names things with no home today.** Question 1 names a trust
  boundary (MA 6, deferred) and a component record (MA 4, `architecture-records`). The ride-along
  rule says "declared under Protected changes", a section `shape-kinds` made a no-go (its DEC-5).
  "Breaking" has no classifying script (MA 3, deferred). Present tense binds the skill to phrase
  the test in what exists today: drivers, ADRs, the C4 views, the model, contracts.
- **F-7 The ride-along rule was a no-go of `shape-kinds`** ("no ride-along rule"); it was out of
  that EPIC's scope, not refused. This EPIC adds it.
- **F-8 The standing rules R-0005, R-0033, R-0002, R-0014** named in the brief are not in this
  repository's `docs/rules/` (which holds P-0001 to P-0015); they are taken as the owner's standing
  rules relayed by the main session. P-0006: when the owner asks for subagents, they shape, plan and
  run both gate runs at any appetite.
- **F-9 Proof of a new skill.** Principle 5 and §9 ask a behavioural baseline for a new skill (the
  same scenarios without and with it). A scenario run under `tests/scenarios/` costs model spend
  and needs the owner's dated acceptance (X-12); §3 asks acceptance by a trial run on real work.
- **F-10 Registration** needs a row in `skills/skill-orchestration/references/<bundle>.md`
  (`orchestration_coverage`), the README "What's inside" cell and count, two probes in
  `tests/trigger_probes.yaml`, `make skill-inventory`, `make bundles`.

## Round 1 (sent 2026-12-20, answered the same day)

Every answer below is a main session default, shown to the owner; none is the owner's own answer.

## Q1: Appetite and kind
- Asked because: one new small skill, one line in `technical-writing`, one pointer each in
  `seed-intake.md` and `architecture`; the planner's recommendation needs confirming.
- Answer: option A, MEDIUM, kind general (main session default, shown to the owner).

## Q2: Which bundle holds `living-specification`
- Asked because: F-2. Bundle requires decide which skills may delegate to it and who installs it.
- Answer: option A, `meaningfy-architecture`, on F-2; this departs from the handover and from the
  session brief, which both named `meaningfy-building`, and is listed for the owner at the close
  (main session default, shown to the owner).
- → DEC-2

## Q3: Today's homes or the target homes
- Asked because: `spec-stewardship` calls `openspec/specs/` the truth for behaviour; the handover's
  target makes use cases the truth.
- Answer: option A, today's homes only, each row citing its owning skill; `spec-stewardship` is not
  edited (main session default, shown to the owner).
- → DEC-3

## Q4: Where a ride-along change is declared
- Asked because: F-6; the handover's `Protected changes` section is a no-go.
- Answer: option A, in `proposal.md` under What Changes, marked ride-along, with no BREAKING mark;
  the planner judges breaking by the handover's rule (main session default, shown to the owner).
- → DEC-5

## Q5: Where a read-back is recorded
- Asked because: LS 11 asks who read a derived artefact and when; a field in the record collides
  with `architecture-records`.
- Answer: option A, one line in the deriving change's `inputs/qa.md` (artefact, reader, date); for
  the model, `conceptual-modelling`'s domain-expert review counts; the read-by field in a record is
  `architecture-records`' (main session default, shown to the owner).
- → DEC-6

## Q6: Whether this EPIC edits `skills/architecture/SKILL.md`
- Asked because: 41 bytes of headroom; two sibling EPICs edit it.
- Answer: option A, one pointer sentence at the derive step, offset by a cut in the same skill
  (main session default, shown to the owner).
- → DEC-7

## Q7: The replacement of `technical-writing` line 19
- Asked because: F-4, the recorded failure case; the skill is in `meaningfy-core` and serves
  projects with no spine.
- Answer: option A, "read the project's glossary and existing docs first" (main session default,
  shown to the owner).
- → DEC-8

## Q8: How the new skill is proven
- Asked because: F-9; a scenario run costs model spend.
- Answer: option A, probes, an adversarial cold read before and after, and a trial run at the next
  real shaping; no paid scenario run without the owner's dated acceptance (main session default,
  shown to the owner).
- → DEC-9

## Q9: Risks from outside the EPIC
- Asked because: the risk question of step 2.
- Answer: option A, RISK-1 to RISK-3 accepted as mitigated (main session default, shown to the
  owner).
- → RISK-1, RISK-2, RISK-3

## Confirmations 1 to 5
- Answer: confirmed as written: what the skill owns (citing `test-strategy`, `clarity-gate` and
  `conceptual-modelling` for the rules they own, F-3), the fit test's present-tense wording, the
  no-go list, INV-1 to INV-3, and the scenarios; the owner's scenario sign-off is skipped by
  standing rule (main session default, shown to the owner).
- → DEC-1, DEC-4, INV-1 to INV-3
