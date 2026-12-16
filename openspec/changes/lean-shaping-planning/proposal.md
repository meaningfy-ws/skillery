# EPIC: Lean shaping and planning

**Starts after:** none. Shares files with `branch-discipline`, `workflow-contract` and
`orca-binding` (`epic-planning`, `clarity-gate`, `epic-delivery`): all start, the second to land
rebases. **Parents:** `openspec/specs/epic-shape`, rule P-0003, `inputs/seeds/planning-artefact-analysis-2026-12-16.md`.

## Why

Our EPICs and PLANs are long, and they get longer. At LARGE, proposal, design and tasks together
measure 36 to 49 KB. Of the 470 KB read in twelve active EPICs, about 135 KB is history, facts
written three to five times, and rows written only to meet the gate's minimum counts. The
`design.md` budget has become a target: designs cluster at it, and the overflow moves into
`proposal.md` and `tasks.md`, which have no limit. Task entries are verbless lists without a
"done when", and in the proposals sampled the bet starts on line 20 or later, behind history.
Planning takes 4 to 45 active minutes, but its elapsed time runs to hours, mostly waiting.
The measurements are in the seed.

## Appetite

LARGE: two skills, three agents, the templates, the gate, one lint check and one `epic-delivery`
rule change, and the active changes migrate to the new shape.

## Solution outline

An EPIC and its PLAN hold only what a builder needs, each fact once, in a fixed shape, and they
are shaped and planned in one sitting.

1. **Current state only.** The shaped files say what holds now; history lives in
   `evidence/decisions-log.md` (DEC-6).
2. **One home per fact, one skeleton per entry.** The decision lives in the proposal and the how in
   the design. A task gives a verb, its files, its steps and a "done when" (DEC-7, DEC-8).
3. **Necessity is gated.** Every section and row traces to a seed, a decision, a scenario or a
   failure case; the attack also hunts surplus; a plan lint catches the mechanical gaps before the
   gate (DEC-4, DEC-5).
4. **One budget per change,** checked by the lint (DEC-3).
5. **One session** shapes and plans, compacting at the boundary (DEC-2).
6. **The active changes migrate** to the new shape, each keeping every fact (DEC-12).

Done when the four proofs in `inputs/qa.md#q-what-the-epic-must-prove` hold. This EPIC is the first
to be shaped and planned under its own rules.

## Key decisions

- **DEC-1** One LARGE EPIC covers both shaping and planning, including the gate, the templates,
  the lint, the delivery-log location and the migration (owner). Not: a MEDIUM, wording-only
  change, because nothing would enforce it.
- **DEC-2** One session shapes and plans at every appetite. At the shape-to-plan boundary, and
  between the EPICs of an initiative, the agent asks the owner to `/compact` with a focus line. A
  fresh session or the bot takes over only when the owner leaves (owner; the initiative part by
  recommendation). So `agents/epic-planner.md` stops saying "two sessions, never both", in line with
  `openspec/specs/epic-shape`. Fresh eyes come from `gate-runner` and `plan-attacker`.
- **DEC-3** One budget covers `proposal.md`, `design.md` and `tasks.md` together: TINY 6, SMALL 14,
  MEDIUM 22, LARGE 32, VERY LARGE 44 KB. `inputs/`, `evidence/` and `specs/` are outside it (owner).
  So the design-only budget and `.design-budget-exempt` go after the migration (DEC-12).
- **DEC-4** The gate gains item 14, *Necessary*: every section and row traces to a seed, a DEC, a
  scenario or a failure case. `plan-attacker` also reports what can be cut with no failure case lost
  (owner).
- **DEC-5** The minimum counts become rows naming this change's risks; fewer is allowed with a
  one-line reason. An invariant's write path that cannot break it is written `none`. A plan lint
  checks the mechanical items before gate run 1: history markers, superseded DECs, unresolved
  `D-n`, the budget (owner).
- **DEC-6** History leaves the shaped files: status banners, re-shape notes, superseded DECs,
  re-gate notes and `epic-delivery`'s *Delivery decisions* go to `evidence/decisions-log.md`. A
  re-shape rewrites the DEC in place and adds a log line (by recommendation).
- **DEC-7** Fixed skeletons (by recommendation):
  - a work shape opens with Why, then Appetite, and the bet can be judged from its first 15 lines;
    parents fit on one line;
  - a DEC is: decision, because, so (the consequence for the builder), with "Not:" only for an
    alternative a reviewer would propose, and its cost;
  - a task is: verb phrase, `D-n` and `DEC-n`, files (at most 3), steps (test first), what must
    not change, done when, size;
  - What Changes and Impact become pointers. OpenSpec requires both headings.
- **DEC-8** Tasks cite short ids (`D-4`), not slug anchors, and the plan lint resolves each one to a
  design heading. This replaces the `design.md#d-n` requirement in `epic-shape` (by
  recommendation).
- **DEC-9** A parked EPIC drops its `design.md` and `tasks.md` and re-derives them on resume; git
  keeps the gated version (by recommendation).
- **DEC-10** `skills/epic-planning/SKILL.md` ends under its current 16,797 bytes (P-0003). The
  skeletons go to a reference loaded when writing. Generic writing rules are cited from
  `technical-writing` and `writing-antipatterns`, not restated (by recommendation).
- **DEC-11** The writing rules this EPIC adds are these four: define a coined term at its first
  use; state a rule positively and name the exception; put three or more parallel items in a list
  or a table; order every entry problem, decision, consequence. A rule that already lives in
  `technical-writing` is cited there (by recommendation).
- **DEC-12** Every active change on `develop` that has a `proposal.md` when the migration stage
  starts is rewritten in place to the new shape, one PR per change, with a fact checklist in its
  `evidence/` (INV-2). A change is migrated only when its worktree is clean and no live session
  holds it (owner, RISK-1). Deferred changes drop their PLAN (DEC-9).

## Rabbit-holes

- OpenSpec's validator requires `## Why` and `## What Changes`, so they stay as headings; What
  Changes becomes a pointer list.
- The plan lint checks markers, ids and bytes only. No readability score, no model in the loop.
- The template source is `skills/project-setup/assets/openspec-schema/meaningfy/`, and `make bundles`
  writes the `openspec/schemas` copy. Downstream projects get the new templates at their next
  modernisation.
- A changed skill or agent description ships with trigger probes (AGENTS.md).
- The migration is the last stage: it applies rules that must already exist.
- Open for the planning decision round, from the seed: should a late amendment repeat the
  appetite check (seed §3, item 7)? Should planning run narrow checks and `make validate` once
  before the push (seed §4)?

## No-gos

- No change to the 9/10 threshold, the rubric weights, or the independent gate run 1 and attack.
- No rewrite of archived changes.
- No new agent and no new skill.
- No change to delivery's stage loop beyond where delivery decisions are written.
- No compaction or session reset done by the agent itself; it asks the owner.

---

## What Changes

- `epic-planning`, `clarity-gate`, `epic-delivery`: see the PLAN.
- `agents/epic-planner.md`, `plan-attacker.md`, `gate-runner.md`: see the PLAN.
- Templates, `tools/repo_lint` and the active changes: see the PLAN.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `epic-shape`: the one-session rule, the whole-change budget, task citations, the gate's write-path
  clause and the templates.
- `epic-delivery`: where delivery decisions are written.

## Impact

Shorter EPICs and PLANs in this repository and, after modernisation, in projects using the
`meaningfy` schema. Not breaking.
