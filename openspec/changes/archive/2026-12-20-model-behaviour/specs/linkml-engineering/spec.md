## ADDED Requirements

### Requirement: A constraint is stated on the highest rung that can express it
`linkml-engineering` SHALL state, once and in its `SKILL.md`, a ladder of five rungs for where a
constraint lives: a schema constraint; a class rule relating slots of one class; a SHACL shape
written by hand; a code contract on a port or service; a test alone. A constraint SHALL be stated
on the highest rung that can express it, and the skill SHALL give a reviewer the question "could
this sit one rung higher?" (`model-behaviour` DEC-2).

#### Scenario: A rule relating two slots of one class
- **WHEN** an agent is asked to add "a loan with a return date is marked returned" to a schema
- **THEN** it states the rule in the schema as a class rule, not only in a Python validator or a test

#### Scenario: A rule spanning two aggregates
- **WHEN** a rule relates an order to the stock of another aggregate
- **THEN** the skill places it on the code-contract rung, and the model states no rule for it

### Requirement: The model marks where consistency lives, with what each target does stated
`linkml-engineering`'s authoring mechanics SHALL define, once, three class annotations:
`aggregate_root`, `value_object`, and `invariant_INV-<n>` for an invariant no LinkML construct can
state; an invariant a class rule states SHALL carry its id at the start of the rule's
`description`. Ids SHALL be unique within their schema. The skill SHALL state what the generators
do with them and the LinkML version this was proven on: on 1.12.1, no Pydantic validator from a
class rule; a SHACL-SPARQL constraint only for the boolean-guard and exclusive-value patterns;
no check from an annotation (`model-behaviour` DEC-3, `evidence/spike.md`).

#### Scenario: An agent marks an aggregate
- **WHEN** a modeller asks how to mark `Loan` as the aggregate root and `Dimensions` as a value object
- **THEN** the skill gives `aggregate_root: true` and `value_object: true` as class annotations

#### Scenario: An agent is asked whether the rule will be enforced
- **WHEN** an agent writes a class rule and is asked whether the generated Pydantic enforces it
- **THEN** it answers that on LinkML 1.12.1 it does not, and that SHACL does only in the two named patterns
