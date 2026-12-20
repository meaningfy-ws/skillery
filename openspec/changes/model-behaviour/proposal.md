# EPIC: model behaviour

**Parents:** handover MA 1 (reduced) and MA 2 (ladder only), `inputs/seeds/`
**Starts after:** none. `shape-kinds` lands first where both edit `epic-planning` and `conceptual-modelling`; this EPIC rebases.

## Why

A Meaningfy LinkML model states structure only. No skill lets a modeller mark which class owns
consistency (aggregate root), which is a value object, or what must hold inside one aggregate (an
invariant). So each PLAN invents a home for its invariants, and a builder guesses whether a rule
belongs in the schema, SHACL, Python or a test. `contracts-in-code` needs that home and an id.

## Appetite

**SMALL.** Three modelling skills and one `epic-planning` line; no skill grows (DEC-5). A
generator template, fixture gate or lifecycle is overrun.

## Kind

general

## Solution outline

A modeller marks aggregates, value objects and invariants (with ids) in the schema, knowing what
each generator does with them (`evidence/spike.md`: on LinkML 1.12.1 no Pydantic validator, SHACL
for two rule patterns only); a reviewer asks of any rule "could this sit one rung higher?"; a PLAN
cites a model invariant instead of restating it.

## Key decisions

- **DEC-1** The spike ran in planning, outside the repo, at the `project-setup` pin (1.12.1); no
  spike code is kept.
- **DEC-2** The ladder is rule text in `linkml-engineering/SKILL.md` and absorbs the mistakes row
  it extends.
- **DEC-3** The annotations are adopted although generation is absent or partial; the skill states
  which targets render a rule, proven on 1.12.1. Owner's answer (Q-2). Not: a stub template, which
  has no consumer yet.
- **DEC-4** Model invariant ids are numbered within their schema; a PLAN cites
  `<schema name> INV-n` and does not restate the rule; one line in `invariants.md`.
- **DEC-5** No changed skill grows: each byte added is offset by a cut in the same skill, never by
  deleting a rule; no `over_budget` entry.
- **DEC-6** An invariant across two aggregates is not a model rule; one line says so.
- **DEC-7** The provisional banner of `conceptual-modelling` stays.
- **DEC-8** Two baseline scenarios, each run once without and once with the change; the run
  without is the recorded failure.

## Risks

- **RISK-1** A LinkML release changes what renders. Mitigated: the text names 1.12.1.
- **RISK-2** `shape-kinds` edits the same files first. Accepted: rebase, re-measure budgets.
- **RISK-3** `contracts-in-code` never lands; annotations stay documentation. Accepted.
- **RISK-4** `contracts-in-code` edits `invariants.md` too and homes an invariant in "a model
  validator", which LinkML 1.12.1 does not generate. Mitigated: model side only here; the
  cross-check names one owner of the aggregate rule.

## Rabbit-holes

- Bending rules into the two SHACL patterns to get generation: name the patterns, stop.

## No-gos

- No lifecycles, data classification, fixture gate, model versioning or generator template.
- No change to `quality-gates.md`, the `project-setup` Makefile, the PLAN template or any
  `description`.
- No lifting of the provisional banner.

---

## What Changes

- `linkml-engineering`: `SKILL.md` (ladder), `references/authoring-mechanics.md` (annotations).
- `modelling-conventions/SKILL.md`; `conceptual-modelling/SKILL.md`;
  `epic-planning/references/invariants.md`.
- `tests/ownership.yaml` (three owner tags); `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `linkml-engineering`: the ladder; the annotations.
- `modelling-conventions`: the principle and its elicitation.
- `epic-shape`: a PLAN cites a model invariant.

## Impact

- The skills above; `contracts-in-code` (RISK-4).
