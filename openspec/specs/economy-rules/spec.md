# economy-rules Specification

## Purpose

The catalogue of the token-economy requirements (`skills/guardrails/assets/requirements.yaml`): one id per rule, one entry per fact, with the data test that keeps it checkable, and where each rule sits in the `guardrails` sections. Created by archiving change economy-rules.

## Requirements

### Requirement: Every economy rule and requirement has one owner and an id
Each token-economy rule and requirement SHALL be stated once, under a stable id, in the catalogue
artefact that owns it: the text of the meta principle, MP-1..MP-4, R1 and R2 in
`skills/guardrails/SKILL.md`, and the ids, one-line statements and the four skill types in
`skills/guardrails/assets/requirements.yaml` (X-1). A doc that explains them SHALL point to that
owner by id and SHALL NOT restate the rule (DEC-1, DEC-17).

#### Scenario: A check cites a requirement
- **WHEN** a lint check, a quality check or an EPIC enforces a token-economy requirement
- **THEN** it cites the requirement's id, and the id resolves to exactly one entry in `requirements.yaml`

#### Scenario: The handbook doc restates a rule
- **WHEN** `docs/modules/ROOT/pages/development/token-economy.adoc` gives the text of R1 instead of pointing to `guardrails`
- **THEN** the catalogue test fails on the doc, and review rejects it under the single-source rule of `AGENTS.md`

#### Scenario: The doc cites an unknown id
- **WHEN** `docs/modules/ROOT/pages/development/token-economy.adoc` cites `SK-13`
- **THEN** the catalogue test fails, naming the id

### Requirement: A catalogue entry says where it came from
Each entry of `requirements.yaml` SHALL carry `id`, `family`, a one-line `statement`, `level` (the
handbook's scope), `enforcement` (the intended mechanisms) and `source` (handbook, proposed,
assigned or audit); an entry whose source is `proposed` or `assigned` SHALL carry a `note` naming
its basis in the seeds.

#### Scenario: A proposed requirement
- **WHEN** `BU-1` is read from the catalogue
- **THEN** its `source` is `proposed` and its `note` reads "proposed by the lead from" the handbook's *What a complete bundle ships* passage

### Requirement: Catalogue ids keep the handbook's names
Ids SHALL keep the handbook's names (X-3); an id the handbook does not give
SHALL NOT be created without `source: assigned`, and a requirement the seeds do not state with its
text SHALL be marked `proposed`, the lead's proposal for the owner to accept or reject (X-13). The
file SHALL hold no check level and no enforced flag: those are lint-contract's registry's (X-4)
(DEC-4, DEC-5).

#### Scenario: A duplicated id
- **WHEN** two entries carry `SK-5`
- **THEN** `tests/test_requirements_catalogue.py` fails, naming the id

#### Scenario: A citation of an id with no entry
- **WHEN** `docs/modules/ROOT/pages/development/token-economy.adoc` cites `BU-6`, which has no entry
- **THEN** `tests/test_requirements_catalogue.py` fails on the dangling citation, naming `BU-6`

### Requirement: The four skill types are defined in the catalogue
`requirements.yaml` SHALL define exactly four skill types (methodology, practice, policy,
template), each with what it answers, how it is loaded and what it holds. No facet, frontmatter
field or skill SHALL be changed by this definition; adopting the types is `skill-types`' (X-5, DEC-6).

#### Scenario: A fifth type
- **WHEN** a contributor adds an "evidence" type to the catalogue
- **THEN** `tests/test_requirements_catalogue.py` fails on the count of types

### Requirement: The rules sit in the guardrails sections they govern
`guardrails` SHALL state R1 in §1 (decision bounds), with its clause that a model spend is always
escalated: the lead proposes it, the owner accepts or rejects it, and nothing is spent until it is
accepted (X-12, X-19); R2 as §5's bullet on the opponent of a unit of
work, and the meta principle with MP-1..MP-4 at the opening of §6 (session hygiene), each id-led;
each section's "Enforced by" line SHALL name the catalogue.

#### Scenario: A session wants to spend on a model
- **WHEN** a lead needs a paid model run, such as a scenario run
- **THEN** it proposes the spend to the owner and spends nothing until the owner accepts it

#### Scenario: An id missing from guardrails
- **WHEN** `R2` is in the catalogue and not in `guardrails/SKILL.md`
- **THEN** `tests/test_requirements_catalogue.py` fails, naming `R2`

### Requirement: Guardrails keeps its section numbers and prose budget
No section SHALL be renumbered, and
`guardrails` SHALL stay within its prose budget or carry a recorded exception that names this EPIC
(DEC-7, DEC-8).

#### Scenario: A skill cites guardrails §5
- **WHEN** a skill points to "guardrails §5" for the fresh opponent of a unit of work
- **THEN** §5 holds R2 in that place, and the pointer still resolves

### Requirement: Skillery's method states the iteration contract
`docs/modules/ROOT/pages/development/index.adoc` SHALL state, as a principle, that every session has one goal and names
its goal, inputs, done condition, stop, output and next trigger; its Definition of Done SHALL ask
that each session type a change describes states those six fields, and that where `tests/scenarios/`
holds a scenario for a changed skill the pull request records its result, or without an EPIC
its trial; paid runs need the owner's acceptance first (X-12, DEC-14).

#### Scenario: A change describes a new session type
- **WHEN** a pull request adds a session type to a skill without its next trigger
- **THEN** the Definition of Done is not met

#### Scenario: A skill with a scenario changes
- **WHEN** a pull request changes a skill that has a scenario under `tests/scenarios/`
- **THEN** the pull request records the scenario's result, or its trial when it has no EPIC, and any run on a paid model cites the owner's acceptance of the proposed spend
