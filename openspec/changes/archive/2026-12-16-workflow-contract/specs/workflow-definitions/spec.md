## ADDED Requirements

### Requirement: The workflow schema is defined once in core
The shape of a workflow file SHALL be defined by one JSON Schema written in YAML,
`skills/guardrails/assets/schemas/workflow.schema.yaml`, and checked with the `jsonschema` package. `make validate` SHALL fail when a default
workflow file or a repository override in `docs/navigator/` does not validate against it (DEC-2,
DEC-11).

#### Scenario: A default file with an unknown key
- **WHEN** a default workflow file has a phase key the schema does not declare
- **THEN** `make validate` fails, naming the file, the JSON path and `SY-2`

### Requirement: The navigator validator is pinned to the schema
The navigator validator SHALL give the same verdict as the schema on every shape case of
`tests/fixtures/workflow-schema-cases.json`, and its accepted keys and enums SHALL equal those of
`tests/fixtures/workflow-schema-keys.json`, which SHALL equal the schema's. Rules the schema cannot state (lens groups, gate references, regular expressions, globs)
SHALL stay the navigator's (DEC-2).

#### Scenario: Schema and navigator drift apart
- **WHEN** the schema gains a phase key that the navigator validator does not accept
- **THEN** the pin test fails, naming the key

#### Scenario: An override with gates but no extends
- **WHEN** a repository override is `{name, gates}`, without `extends`
- **THEN** the schema and the navigator both reject it (DEC-21)

#### Scenario: A full repository workflow without extends
- **WHEN** a repository file defines a whole new workflow (`name`, `title`, `owner`, `activate`,
  `phases`) with no `extends`
- **THEN** the schema and the navigator both accept it

### Requirement: Every workflow phase states its iteration contract
Every phase of a default workflow file SHALL state `loads`, `proponent`, `opponent`, `model` and
`next`; its goal and done condition SHALL be its `criteria.succeeds`. A `next` trigger SHALL be one
of `continue`, `developer`, `merge`, `ci`, `schedule`, `webhook` or `none` (DEC-3 to DEC-8, DEC-13).

#### Scenario: A phase without an opponent
- **WHEN** the lint runs on a default workflow file in which one phase names no opponent
- **THEN** the lint reports the file, the phase and `SK-5`, as a note while the check is advisory
  and as a failure once it is blocking

### Requirement: Every workflow reference resolves
Each `loads` entry SHALL name a skill or a file inside one; `proponent` and an opponent role SHALL
be roles of `role-inventory.json`; each `next` phase SHALL exist; a `none_yet` opponent SHALL name
a change folder or an epic id of `openspec/roadmap.yaml` (DEC-3, DEC-5, DEC-20).

#### Scenario: A role that does not exist
- **WHEN** a phase's opponent names the role `tester`, which `role-inventory.json` does not hold
- **THEN** the lint reports the file, the phase, the reference and `SK-4`

### Requirement: A phase loads only what its bundle installs
A `loads` skill SHALL sit in the bundle of the workflow's owning skill, in `meaningfy-core`, in a
bundle that bundle requires, or be an external of `dependencies.yaml` whose `bundle`, if any, is
one of those, so installing the bundle installs what its phases load (SK-4, DEC-19).

#### Scenario: A phase loads a skill of a bundle not required
- **WHEN** a phase of `sales.workflow.json` loads `cosmic-python` (`meaningfy-building`) and
  `meaningfy-sales` does not require `meaningfy-building`
- **THEN** the lint reports the file, the phase, the skill, its bundle and `SK-4`

### Requirement: Repository overrides need not carry the phase contract
In a repository override the keys of the phase contract and `decisions` SHALL be optional, and the
navigator SHALL check only their shape (DEC-6).

#### Scenario: A repository override without the new keys
- **WHEN** a repository's own workflow file has phases with no `loads`, `next` or `opponent`
- **THEN** the navigator loads it with no error

### Requirement: Every workflow states its decision policy
Every default workflow file SHALL carry `decisions.escalate`, a non-empty list of what waits for the
owner (scope change, breaking change to a public interface, and the workflow's irreversible steps);
everything else is decided by recommendation and recorded (R1, DEC-9).

#### Scenario: A workflow without a decision policy
- **WHEN** a default workflow file has no `decisions`
- **THEN** the lint reports the file and `SK-6`

### Requirement: Identical review entries are written once
A review entry MAY be `{"same_as": "<appetite>"}`; the navigator SHALL expand it to a copy of the
named full entry after any `extends` merge and before validation, so every reader sees one full
entry per appetite. An alias that names another alias or an entry absent from the file's resulting
`reviews` SHALL be an error (DEC-10).

#### Scenario: VERY LARGE reuses LARGE
- **WHEN** `epic-delivery.workflow.json` has `"VERY LARGE": {"same_as": "LARGE"}`
- **THEN** the navigator's review set for a VERY LARGE change equals the LARGE entry, and the six
  appetites stay listed

#### Scenario: An alias of an alias
- **WHEN** `"HUGE": {"same_as": "VERY LARGE"}` and `VERY LARGE` is itself an alias
- **THEN** the navigator reports the file and `reviews.HUGE` as an error and keeps the default

#### Scenario: An override aliases an entry it does not carry
- **WHEN** a repository override sets `"reviews": {"VERY LARGE": {"same_as": "LARGE"}}` with no
  `LARGE` of its own
- **THEN** the navigator reports the file and `reviews.VERY LARGE` as an error, because the shallow
  merge replaces the whole `reviews` object, and keeps the default
