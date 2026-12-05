<!-- STATUS: EPIC shaped 2026-11-13 from the owner's conversation (inputs/seed.md, inputs/qa.md).
     EPIC C of four: A test-strategy → B harden-checks-and-tests → C (this) → D
     generic-task-test-profiles. Readiness-checked 2026-11-13, the fixes folded in. PLAN first
     derived 2026-11-13; DEC-5's recording place confirmed then (Q-8), no other DEC changed. PLAN
     rewritten 2026-11-14 against A as delivered and B's gated PLAN (inputs/planning-record.md).
     Revised 2026-11-15 and 2026-11-16 after the gate, not gated again.
     RE-SHAPED 2026-12-03 by owner decision (inputs/reshape-2026-12-03.md): cut to stages 1
     (documentation) and 2 (shaping); stages 3 to 5 left, their gap rows recorded `accepted`;
     appetite VERY LARGE → MEDIUM; #143 taken whole, its `clarity-gate` item included; stage 2
     ships first and waits for nothing from B. New DEC-9 to DEC-12; DEC-1, DEC-3, DEC-4 and DEC-7
     amended in place, marked. The owner's answers the same day: DEC-12 amended (strict gate
     item), DEC-13 (the order across B and C). Gate run 11 (independent scorer): 8.3, fail; its
     gaps and the owner's answers on D-24 (confirmed) and D-30 (rejected) folded into the PLAN
     for the second and last run (evidence/clarity-gate.md). PLAN re-derived the same day (design D-48 to D-55), attacked
     inline, not gated yet: an independent scorer runs the gate next. Delivery has not started;
     task 0.1 (sign-off of 2026-11-14) stands for the scenarios that did not change. -->

# EPIC: activity test profiles

**Parents:** EPIC A [`test-strategy`](../archive/2026-11-14-test-strategy/proposal.md) (the matrix whose gap rows this
EPIC closes) and EPIC B [`harden-checks-and-tests`](../archive/2026-12-05-harden-checks-and-tests/proposal.md) (the
`quality/` folder this EPIC extends); the owner's requests of 2026-11-13
(`inputs/seed.md`, `inputs/qa.md`) and the re-shape of 2026-12-03
(`inputs/reshape-2026-12-03.md`); issue [#143](https://github.com/meaningfy-ws/skillery/issues/143).

## Appetite

**MEDIUM**, in two stages that each ship alone: shaping (stage 2) first, then documentation
(stage 1), with B's stages between them (DEC-13). Each stage adds one check where a failure backs it: the invariants and their write paths
in shaping, the docs checks in documentation if the survey finds a failure. Neighbours are touched
lightly; no boundary moves and nothing migrates (DEC-10). If a stage starts inventing checks
without a failure behind them, it has overrun: stop and record the gap as accepted.

## Why

`test-strategy`'s matrix shows, family by family, which questions nothing answers. Two families have
a recorded reason to act. In shaping, a PLAN passed the gate at 9.25 with an invariant held in two
stores and covered two of its three write paths; the tester found the third after the whole stage
was built (#143). The interview never asks which invariants must hold, the PLAN has no place to list
their write paths, and the gate does not ask for them. In documentation, nothing checks prose style
or file names, and two candidate tools were agreed. The other families have no recorded failure, so
their gaps are recorded as accepted, not filled.

## Solution outline

Each stage runs the same three steps.

1. **Survey the failures.** Collect real failures for the family: issues, review findings, the
   owner's examples. Each failure is written down with what would have caught it.
2. **Fill or accept.** For a gap with a failure behind it, add one technique or tool, in the skill
   that owns the activity. For a gap with none, record it as accepted, with the reason. Outcome: no
   row of the family is left as a plain gap.
3. **Show it catches the failure.** A fixture or worked example shows the new check catching the
   failure it cites.

What each stage brings, still subject to step 1:

- **Shaping (#143):** the interview asks which invariants must hold; the PLAN lists them in a
  `## Invariants` section with every write path that can break each one and the test that proves
  it on that path; the gate does not pass a PLAN whose invariant lacks that list. The adversarial
  tester already reads that section (`epic-delivery`).
- **Documentation:** Vale with hand-picked external styles; ls-lint for docs folder and file names.

## Key decisions

- **DEC-1**: One EPIC, five stages by family group, in the order documentation, shaping, DevOps,
  architecture and modelling, UI — the most used first, UI last because its skills are mostly
  external; rejected: three EPICs by nearness; one EPIC per family (Q-1, Q-4).
  *Amended 2026-12-03 by DEC-9 and DEC-11: two stages, shaping first.*
- **DEC-2**: A gap is filled only where a recorded failure exists, with one technique or tool per
  gap; otherwise its matrix row takes the status `accepted` and states why (the status A's PLAN
  D-2 defines) — rejected: filling every gap;
  re-using existing techniques only (Q-2).
- **DEC-3**: The failures come from a survey at each stage's start, kept in the change's
  `evidence/` folder — rejected: one survey up front; the owner listing them during shaping (Q-5).
  *Amended 2026-12-03 by DEC-9: the rows of the families that left are accepted by the owner's
  decision, without a survey, and the reason says so.*
- **DEC-4**: Tools in scope: Vale (external styles the owner hand-picks, no Meaningfy-own rules at
  first) and ls-lint for docs trees. Their configurations and source manifests live in `quality/`
  beside B's, under B's rules for external sources (its DEC-6) and for where `quality/`'s own tests
  run (its DEC-12) — rejected: formal methods (TLA+, Alloy) as optional architecture spikes (Q-3;
  B's DEC-6, DEC-7). *Amended 2026-12-03 by DEC-9: ls-lint and checkmake for the stacks
  repositories left with stage 3.*
- **DEC-5**: The shaping interview gains the invariants question and the invariants reach the
  tester as its properties (Q-3). They are recorded in the EPIC's PLAN, beside the error matrix,
  through the PLAN template *(proposed at shaping; confirmed by the owner 2026-11-13, Q-8: a new
  `## Invariants` section of `design.md`)*. The tester's brief is not edited here — rejected:
  the tester derives its own properties.
- **DEC-6**: Each technique lives in the skill that owns the activity; `test-strategy` gains only
  matrix rows (A's DEC-5, DEC-8) — rejected: techniques written into `test-strategy`.
- **DEC-7**: C proves four things (Q-6): every check a stage adds cites its failure and is shown
  catching it; after each stage the family's rows are `exists` or `accepted`; a shaped EPIC's
  invariants are traceable to the tester's stated properties; Vale and ls-lint each run once on a
  real docs tree, with the findings recorded. That run is part of the stage's survey: its findings
  are failure evidence, and adopting a tool still needs one (Q-5). *Amended 2026-12-03 by DEC-9:
  the checkmake and stacks runs left with stage 3.*
- **DEC-8**: Mitigated risks (Q-7): checks that slow daily work (a new check is mandatory only
  where its stage says so, and each states its cost); external styles and tools that change or
  relicense (pinned in `quality/` manifests). The two reader risks of Q-7 belong to D (its DEC-7).
- **DEC-9** *(re-shape, owner, 2026-12-03)*: C keeps stage 1 (documentation) and stage 2
  (shaping); stages 3 (DevOps), 4 (architecture and modelling) and 5 (UI) leave. Only stage 2 has a
  recorded failure (#143); 3 to 5 have none, and DEC-2 allows no check without one. The gap rows of
  the families that left (`devops.md` `ADQ`, `architecture.md` `ROB`, `modelling.md` `RSK`) are
  recorded `accepted` by one small task of this EPIC, so no row keeps naming C; `ui.md` has no
  `gap → C` row left (`ui-testing` closed it) — rejected: keeping 3 to 5 as accept-only stages (a
  survey and an owner round each, for no failure); leaving the rows as `gap → C` (they would name
  an EPIC that no longer fills them).
- **DEC-10** *(re-shape, owner, 2026-12-03)*: Appetite MEDIUM, from VERY LARGE: two stages, each
  one check backed by a failure, neighbours touched lightly. Not LARGE: no boundary moves between
  owners and nothing migrates (PLANs that exist are not migrated, design D-2).
- **DEC-11** *(re-shape, 2026-12-03)*: Stage 2 ships first and waits for nothing from B. The half
  that was to wait, the invariants reaching the tester, is already delivered: the tester's brief
  and its condition read the PLAN's `## Invariants` section (`epic-delivery`, archived changes
  `2026-11-16-delivery-process-and-tools`, `2026-11-17-test-suite-care`,
  `2026-11-22-tester-after-riskiest-task`). Stage 1 needs only B's `quality/` tool side, which is
  on `develop` — rejected: splitting stage 2 and holding its tester half for B's stage 2 (nothing
  is left to hold). *Amended 2026-12-03 by DEC-13: the order across B and C is the owner's; stage
  1 now waits for B's stage 2.*
- **DEC-12** *(re-shape, owner, 2026-12-03)*: #143 is taken whole: besides the interview question
  and the PLAN section, the `clarity-gate` checklist asks, for every invariant, for every write
  path and the test that proves it there, and a PLAN without that list does not pass; `epic-planning`'s
  PLAN derivation mirrors it. `clarity-gate` joins the Impact — rejected: leaving the gate item
  with #143 (the earlier design D-3; it left the failure half closed). *Amended 2026-12-03 by the
  owner (Q3): the item is strict; no accepted-gap `DEC-` waives it, so `epic-planning` step 8's
  accepted-gap route does not apply to it.*
- **DEC-13** *(owner, 2026-12-03)*: Delivery order across B and C: the #417 fix (a direct PR on
  `epic-planning`), then C stage 2 (#143), the rest of B's stage 1, B's stage 2 (#389), C stage 1,
  B's stage 3. Amends DEC-11's order: stage 1 now waits for B's stage 2. C stage 2 lands after the
  #417 fix, which edits the same `epic-planning` steps — rejected: stage 1 straight after stage 2.

## Rabbit-holes

- **A survey that finds nothing.** That is a result, not a failed stage: record the accepted gaps
  and move on.
- **Vale noise.** External styles flag house terms and technical words. Start report-only on a real
  docs tree, then pick the rules that earn their place.
- **Invariants as boilerplate.** "The system stays consistent" is not an invariant. The interview
  asks for ones a property test could state, with an example each.
- **A gate that reads text, not code.** The gate cannot see a write path the PLAN never names; it
  can see that a kind of path (create, update, replace, delete, bulk or import, internal) was not
  addressed. The list asks for every kind, each a path with its test or "none" (design D-51).
- **More tests per invariant.** One test per path, an example or one property over the paths,
  never both, as EPIC B's stopping rule (#389) asks.

## No-gos

- No formal methods (TLA+, Alloy; and CrossHair, as in B's No-gos); parked (#213).
- No check without a recorded failure behind it.
- No Meaningfy-own Vale rules at first; no copying of external style text into skillery. The
  rules the developer marks are judged against Meaningfy's voice, never against the external
  skill `technical-documentation` (design D-39).
- No change to `test-strategy`'s questions, stances or matrix shape (A); only its rows.
- No software checks (B) and no profiles for offers, contracts, posts or messages (D).
- No new agent, and no edit of `epic-delivery` or the tester's brief (B's and R3's).
- No DevOps, architecture, modelling or UI checks (DEC-9); no change in the stacks repositories.
- No migration of existing PLANs to the new section.

---

## What Changes

- `epic-planning`, the PLAN template and its schema: the invariants question in the test-scenario
  interview, the `## Invariants` section with its write paths, and its rules in PLAN derivation.
- `clarity-gate`: the checklist asks for every invariant's write paths and their tests (DEC-12).
- `technical-writing`: the documentation checks the survey supports, with their moments: Vale, and
  the docs stage's stale, unproven and unsafe page checks; ls-lint was not adopted (design D-65).
- `quality/`: Vale's configuration with its source manifest.
- `test-strategy`: the documentation and shaping gap rows become `exists` or `accepted`; the
  `devops.md`, `architecture.md` and `modelling.md` gap rows become `accepted` (DEC-9).
- Repo rules: no description changes, so no probe; no agent's behaviour changes, so no agent
  scenario is owed.

## Capabilities

### New Capabilities
<!-- None: every change lands in an existing capability. -->

### Modified Capabilities
- `test-strategy`: the documentation and shaping rows, the rows of the families that left, and
  the closed-family rule.
- `epic-shape`: the interview asks for invariants, the PLAN records them with their write paths,
  and the gate checks them (DEC-5, DEC-12).
- `documentation-workflow`: the documentation checks and their moments (conditional, stage 1).
- `quality-checks` (from B): Vale's pinned styles (stage 1; the docs naming configuration was not
  adopted, design D-65).

## Impact

- Skills: `epic-planning`, `clarity-gate`, `technical-writing`, `test-strategy`; the PLAN template
  in `project-setup` (template and section list only).
- Repo: `quality/`, `tests/test_quality.py`, `tests/test_test_strategy.py`, `tests/ownership.yaml`,
  `dependencies.yaml` if Vale is adopted.
- Order: DEC-13 (design D-55). C is archived after B while a `quality-checks` requirement is left
  in it.
- Delivered by PR #421 (stage 2, shaping) and PR #428 (stage 1, documentation); stages 3 to 5
  withdrawn by the re-shape (design D-48); closed and archived by this change's last PR.
- Follow-ups: #212 (Meaningfy-own Vale rules) stays, named by stage 1's PR. The owner closes #216
  (moot: stage 3 left) and #213 (parked). #143 is closed by stage 2's PR.
