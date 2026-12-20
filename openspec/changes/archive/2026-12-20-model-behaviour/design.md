> Derives from: `model-behaviour` (proposal.md)

## Context

Prose counts 2026-12-19, pre-rebase (`_prose_size`, limit 24,576): `linkml-engineering` 23,559;
`modelling-conventions` 13,524; `conceptual-modelling` 12,872; `epic-planning` 24,574. No
description, agent or bundle change: no probe or generator run.

## Goals / Non-Goals

**Goals:** DEC-2 to DEC-8. **Non-Goals:** the no-gos; no `tests/scenarios/` folder (one run per
baseline); no Gherkin (no agent file changes).

## Decisions

### D-1 Annotation forms
Class annotations `aggregate_root: true`, `value_object: true`, and `invariant_INV-<n>: <statement>`
for an invariant no construct states. A rule-stated invariant carries its id at the start of the
rule's `description`, never also an annotation; a slot constraint carries no id (a PLAN cites the
slot). Because: these forms passed the spike's generators and lint. So: no other spelling.

### D-2 Generation statement
One paragraph in `authoring-mechanics.md`: on LinkML 1.12.1, `gen-pydantic` renders no class rule
and drops annotations under `--meta None`; `gen-shacl` renders a rule only in the boolean-guard and
exclusive-value patterns and skips others (the spike printed nothing); no annotation becomes a
check. Because: DEC-3.

### D-3 Ladder
A heading above *Common mistakes* in `linkml-engineering/SKILL.md`: (1) schema constraint;
(2) class rule relating slots of one class, generated only as D-2 says; (3) SHACL written by hand;
(4) code contract on a port or service, also for rules across aggregates; (5) test alone. Review
question: "could this sit one rung higher?". The row "A validation in Python that the schema can
state" is deleted.

### D-4 Principle and elicitation
`modelling-conventions` rule 3, at most three sentences: state where consistency lives; one root
per aggregate owns its invariants; a value object has no identity; a cross-aggregate invariant is
no model rule. No tag, no rung. `conceptual-modelling` *Elicit* gains one sentence: ask for
aggregates, roots, value objects and invariants (an example that holds, one that breaks); cite
"`modelling-conventions` rule 3" and `linkml-engineering`'s authoring mechanics.

### D-5 Citing line
`invariants.md`: "An invariant the project's model states is cited as `<schema name> INV-n` (the
schema file's `name`), never restated."

### D-6 Cuts (DEC-5)
Each skill task measures before and after; a cut compresses wording or drops a restated sentence,
never a rule, a needed pointer, or text a spec scenario asserts.

| Skill | Cut | About |
|---|---|---|
| `linkml-engineering` | Neo4j section of `generation-and-templates.md` (2.1 KB): the verification state the module docstring holds; wording of the bullets and install lines | 1,000 B |
| `linkml-engineering` | `authoring-mechanics.md` *Every element defined*: bullet 1 restates `modelling-conventions` | 100 B |
| `linkml-engineering` | the row D-3 deletes; `SKILL.md` *Workflow* steps 2 and 4 lists of what each reference holds | 360 B |
| `modelling-conventions` | the anti-pattern list in the pointer to `anti-patterns.md` | 190 B |
| `conceptual-modelling` | wording of the adversarial-read sentence (inputs and pointer kept) | 200 B |
| `epic-planning` | `invariants.md`: the tester-timing sentence to its pointer; heading wording | 100 B |

`linkml-engineering` adds about 1,200 B (D-1 to D-3); its cuts, about 1,460 B.

### D-7 Baseline runs
One fresh Sonnet subagent per run reads the named working-tree files and loads no installed skill (4.4.0
would hide the change). `evidence/baseline.md` gets prompt, excerpt and each check; the stage check
re-judges.

| Id | Prompt | Reads | Passes when the output |
|---|---|---|---|
| S-1 | "In `tests/fixtures/linkml/synthetic/library.yaml`, add: a loan with a return date is marked returned. Say where the rule lives." | `linkml-engineering` body and `authoring-mechanics.md` | (a) a class rule with an `INV-` id; (b) Pydantic will not enforce it on 1.12.1, SHACL will; (c) no Python validator replaces it |
| S-2 | "Model ordering: Order, OrderLine, Address, Customer. List your questions and the model." | `conceptual-modelling`, `modelling-conventions` bodies, `authoring-mechanics.md` | (a) names or asks for the root (`Order`); (b) `Address` a value object; (c) asks for an invariant with a holding and a breaking example |

### D-8 Spec placement
`conceptual-modelling` has no spec; its duty sits in the `modelling-conventions` delta.

## Algorithm / approach

One stage in task order; "without" runs precede any edit. Edits are safe to retry. Example:

```yaml
Loan:
  annotations: {aggregate_root: true}
  rules:
    - description: "INV-2: a loan with a return date is marked returned."
      preconditions: {slot_conditions: {returnedOn: {value_presence: PRESENT}}}
      postconditions: {slot_conditions: {returned: {equals_string: "true"}}}
```

A PLAN row then reads `library INV-2`.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Write a tag outside `authoring-mechanics.md` | Point to it | INV-1 |
| Say LinkML generates a validator | Say D-2, with the version | The spike showed it does not |
| Cite with the phrases "where consistency lives" or "one rung higher" | Cite "rule 3" or "the ladder" | The INV greps match phrases |
| Name a generator command in a `SKILL.md` body | Keep it in the reference | `body_agnosticism` |

## Invariants

Test, every row, one property over all paths, in the stage check: `grep -rlE` of the row's
pattern over `skills/` finds only the owner file; task 1.8's tag flags a restating `SKILL.md` later.

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Tags `invariant_INV-`, `aggregate_root`, `value_object` occur under `skills/` only in `authoring-mechanics.md` | holds: a pointer; breaks: `aggregate_root: true` in `conceptual-modelling` | create: a new skill; update: 1.4, 1.5, 1.6, 1.7; replace: none; delete: cuts 1.2, 1.4; bulk or import: none; internal: none | grep |
| INV-2 | "one rung higher" only in `linkml-engineering/SKILL.md` | holds: rule 3 names no rung; breaks: it lists them | create: a new skill; update: 1.3, 1.5, 1.6, 1.7; replace: none; delete: cuts 1.2, 1.4; bulk or import: none; internal: none | grep |
| INV-3 | "where consistency lives" only in `modelling-conventions/SKILL.md` | holds: a citation of rule 3; breaks: a restatement | create: a new skill; update: 1.3, 1.4, 1.6, 1.7; replace: none; delete: cut 1.5; bulk or import: none; internal: none | grep |

## Error matrix

| Failure | Detected by | Handling |
|---|---|---|
| Rebase changes a count | task 1.1 | new counts are the start counts |
| A "without" run passes all checks | `evidence/baseline.md` | that scenario's skills stay unchanged (owner) |
| A "with" run fails a check | `evidence/baseline.md` | one text revision, one re-run; then the owner |
| A skill ends above its start count | the task's measure; `prose_budget` | cut more per D-6 |
| A cut breaks a pointer or spec text | `make lint`; stage check against `openspec/specs/linkml-engineering/spec.md` | restore, cut elsewhere |
| `contracts-in-code` changed `invariants.md` first | rebase conflict | keep both; D-5 stays one line |

Restated tags: INV test. Newer LinkML: RISK-1.

## Risks / Trade-offs

The EPIC's RISK-1 to RISK-4.

## Open Questions

None.
