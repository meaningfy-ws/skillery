# Acceptance report: model-behaviour

## 1. In short

A Meaningfy data model (written in LinkML, a schema language) could state structure only. Nothing told
a modeller how to mark which class owns consistency (the aggregate root), which is a value object
(a thing with no identity of its own), or what must always hold inside one aggregate (an invariant).
Each plan then invented its own home for such rules, and builders guessed whether a rule belonged in
the schema, in SHACL (a validation language for graph data), in Python or in a test. Now the skills
give one ladder of five places for a rule, three class annotations with ids, and the plain statement
of what the generators do with them. A plan cites a model invariant instead of copying it.

## 2. What was done

One build stage, all nine tasks, in one pull request: [#718](https://github.com/meaningfy-ws/skillery/pull/718)
(merged). It recorded the baselines, made the cuts that keep each skill within its size, wrote the
annotations and generation statement, the ladder, the new rule 3 of `modelling-conventions`, the
question about aggregates in `conceptual-modelling`, the citing line in `epic-planning`, three
ownership tags and a changelog line, then re-ran the baselines. Review found no critical finding; six
lower findings were rejected under the floor and are listed in
[#719](https://github.com/meaningfy-ws/skillery/issues/719).

## 3. How it was done

A spike in planning showed what LinkML 1.12.1 really generates. The skills state only that, with the
version. Each added byte was offset by a cut in the same skill. Two scenarios were run by a fresh
Sonnet agent without the change (the recorded failure) and again with it.

## 4. Decisions to vet

- **D-1** (delivery): the stage review's one Major and five Minor findings were left unfixed, as the
  floor says only Critical is fixed; the Major is a wording fix for a later pass (#719). Recommend
  accepting.
- **DEC-3** (planning, owner answered): annotations are adopted although LinkML 1.12.1 generates no
  check from them. Consequence: until `contracts-in-code` lands they are documentation. Recommend
  accepting.

## 5. Demo and assessment

The EPIC is SMALL and changes method text, not a use case, so no running-system demo is offered. The
acceptance evidence is the two baseline scenarios in `evidence/baseline.md`, run once without and once
with the change (fresh Sonnet agent, no installed skill, working-tree files only):

- **S-1** (add "a loan with a return date is marked returned"): without, it failed two of three checks
  (no `INV-` id; nothing said on Pydantic or SHACL). With, it passes all three: a class rule opened by
  `INV-1`, "Pydantic does not enforce it on 1.12.1, SHACL does", no Python validator. **Pass.**
- **S-2** (model Order, OrderLine, Address, Customer): without, it failed two of three (the root check
  borderline). With, it passes all three: `Order` named a root, `Address` a value object, an invariant
  asked for with a holding and a breaking example. **Pass.**

One caveat: with the change, S-2 also marked `OrderLine` a value object, which is arguable; no check
covers it. Each scenario was run once, so this shows the change works, not how often.

## 6. Measurements

The PLAN defines no numeric success measure; its targets are these, measured today:

| Target | Result |
|---|---|
| Each changed skill ends at or below its start count (limit 24,576) | `linkml-engineering` 23,543 (start 23,559); `modelling-conventions` 13,514 (13,524); `conceptual-modelling` 12,843 (12,855); `epic-planning` 24,539 (24,547). **Pass** |
| INV-1: tags appear only in `authoring-mechanics.md` | one file. **Pass** |
| INV-2: "one rung higher" only in `linkml-engineering/SKILL.md` | one file. **Pass** |
| INV-3: "where consistency lives" only in `modelling-conventions/SKILL.md` | one file. **Pass** |
| `make lint` | exit 0 |
| Both baseline scenarios pass with the change | 2 of 2. **Pass** |

`make validate` and `openspec validate --strict` were not run in this close; `make lint` was.

## 7. Left open

- The Major finding of #719, a wording fix.
- RISK-1: a newer LinkML may render more; the text names 1.12.1.
- RISK-3: if `contracts-in-code` never lands, the annotations stay documentation.
- `contracts-in-code` also edits `invariants.md` (RISK-4); the two must name one owner of the
  aggregate rule.

## 8. Your answer

Reply `accept model-behaviour` or `reject model-behaviour: <what is wrong>`.
