# living-specification Specification

## Purpose

Where a fact of a project lives and how it becomes true: one source the owner reads, one home per
kind of fact, cite never restate, the four lifetimes, the three statuses of a statement, the
read-back and the fit test.
## Requirements
### Requirement: One home for the rules of a living specification
`living-specification` in `meaningfy-architecture` SHALL own: one source the owner reads, one home
per kind of fact, cite never restate, the four lifetimes (story, shape, change, source), the three
statuses of a statement (draft, planned, present), the read-back, the need test, the fit test and the
ride-along rule. It SHALL cite `test-strategy`, `clarity-gate` and `conceptual-modelling` for the rules they own
and SHALL NOT restate them; no other skill SHALL restate a rule it owns (DEC-1, DEC-2).

#### Scenario: A neighbour needs the fit test
- **WHEN** `epic-planning`'s seed intake tells the planner to test a new requirement for fit
- **THEN** it cites `living-specification` and lists none of the four questions

#### Scenario: The rule on verification and validation
- **WHEN** a reader looks in `living-specification` for who verifies and who validates
- **THEN** it finds a citation of `test-strategy` and no restatement of the rule

### Requirement: The table of homes states what is true today
The skill's table of homes SHALL name, for each kind of fact, the home it has today and the skill that
owns that home. The skill SHALL NOT name a merge of deltas other than the spec deltas, an
orientation-index generator or page types (DEC-3, INV-2).

#### Scenario: Words the skill leaves to other skills
- **WHEN** the skill's text is searched for `openspec/architecture`, `specs-project`, `make index`, `docs-generate` or `pages-owed`
- **THEN** the search finds nothing

### Requirement: Homes of use cases and SHALL statements
Use cases SHALL be named at their home
`architecture/use-cases/`, owned by `architecture`, with `openspec/specs/` as the generated copy
OpenSpec reads; SHALL statements of a project that keeps no use case for them SHALL stay named at
`openspec/specs/`, owned by `spec-stewardship`.

#### Scenario: Where required behaviour lives
- **WHEN** a reader asks where a project's required behaviour lives
- **THEN** the table answers `architecture/use-cases/`, owned by `architecture`, for a use case, each named by a `use-cases.csv` row and reached by OpenSpec through `openspec/specs/`
- **AND** `openspec/specs/`, owned by `spec-stewardship`, for SHALL statements that no row names as a use case

### Requirement: A derived artefact is draft until read back
An artefact an agent derived from the owner's story SHALL be draft until its reader has read it, and
the reading SHALL be recorded as one line `read-back: <artefact or ids> · <reader> · <date>` in the
inputs of the change that derived it; for the model, the domain-expert review of
`conceptual-modelling` SHALL count as the reading. A PLAN SHALL NOT cite a draft artefact under
Records touched (DEC-6).

#### Scenario: Use cases not yet read
- **WHEN** an agent derived three use cases and the deriving change's `inputs/qa.md` holds no `read-back:` line for them
- **THEN** they are draft and the planner asks for the read-back before a PLAN cites them

#### Scenario: Use cases read back
- **WHEN** the deriving change's `inputs/qa.md` holds `read-back: UC-W1, UC-W2, UC-W3 · the owner · 2026-12-21`
- **THEN** a PLAN may cite the three use cases under Records touched

### Requirement: Every new requirement is tested for fit at intake
Before eliciting, the planner SHALL answer four questions in order, stopping at the first yes: (1) a
driver or ADR contradicted, or a new container or external system: architecture shape first; (2) a
new or changed concept, or a broken invariant or contract: modelling shape (architecture for a
contract); (3) only an optional field or slot: development shape, ride-along if `TINY` or `SMALL`,
else modelling first; (4) otherwise development (DEC-4).

#### Scenario: A new external system
- **WHEN** a new requirement needs a new external payment system
- **THEN** the `fit:` line names question 1 and an architecture shape first

#### Scenario: An optional field
- **WHEN** a new requirement adds an optional nickname field to Customer
- **THEN** the `fit:` line names question 3 and a development shape with a ride-along

#### Scenario: An optional field in a MEDIUM shape
- **WHEN** a `MEDIUM` shape's new requirement adds an optional field
- **THEN** the `fit:` line names question 3 and a modelling shape first

#### Scenario: Behaviour only
- **WHEN** a new requirement changes only the wording of a confirmation screen
- **THEN** the `fit:` line names question 4 and a development shape

#### Scenario: A project with no architecture records
- **WHEN** the project holds no drivers, ADRs or C4 views and the requirement changes behaviour only
- **THEN** the `fit:` line reads question 4, a development shape, `consulted: none`

### Requirement: The fit answer is recorded
The answer and the identifiers consulted SHALL be recorded in `inputs/qa.md` as
`fit: <question> · <shape> · consulted: <ids> | none` (DEC-4).

#### Scenario: A fit line
- **WHEN** the planner has answered the fit questions for a requirement
- **THEN** `inputs/qa.md` holds one `fit:` line naming the question, the shape and what was consulted, or `none`

### Requirement: A small additive change may ride along
A development shape SHALL carry a model or contract change as a ride-along only when the shape is
`TINY` or `SMALL` and the change adds an optional field, slot or contract field, removes nothing,
narrows no range and makes no slot required; it SHALL declare the change under What Changes in
`proposal.md`, marked ride-along, with no **BREAKING** mark. Any other model or contract change SHALL
get its own modelling or architecture shape first (DEC-5).

#### Scenario: A required slot
- **WHEN** a `SMALL` development shape needs a new required slot
- **THEN** the change cannot ride along and the planner names the modelling shape it needs first

