## MODIFIED Requirements

### Requirement: The EPIC and PLAN templates speak plain language
The `meaningfy` schema's instructions and its `proposal`, `design` and `tasks` templates SHALL state
their guidance in common, precise words, without method jargon such as "golden thread", "spine",
"altitude", "bet", "Shape-Up" or lists of acronyms; their files and headings SHALL stay as they are (DEC-12),
except that the `design` template gains the headings `## Invariants` (activity-test-profiles DEC-5)
and `## Records touched` (shape-kinds DEC-5), and the `proposal` template gains `## Kind`,
`## Success measure` and `## Demo` (shape-kinds DEC-1, DEC-3). `epic-planning` SHALL have no second
EPIC template (DEC-13). The templates SHALL be edited in `project-setup`'s copy only; the repository's
`openspec/schemas/meaningfy/` SHALL be the copy `make bundles` writes.

#### Scenario: The parent citation is asked for in plain words
- **WHEN** a reader opens the `design` or `tasks` template
- **THEN** it asks them to name the EPIC the plan derives from, without the term "golden thread"

#### Scenario: The proposal template's three new headings
- **WHEN** the proposal template is compared with the one before shape-kinds
- **THEN** its `##` headings are identical except for `## Kind` after `## Appetite`, and
  `## Success measure` and `## Demo` after `## Solution outline`

#### Scenario: The design template's new headings
- **WHEN** the design template is compared with the one before activity-test-profiles
- **THEN** its `##` headings are identical except for `## Invariants`, placed before `## Error matrix`,
  and `## Records touched`, placed first

#### Scenario: The generated copy follows its source
- **WHEN** the template in `project-setup`'s copy changes and `make bundles` runs
- **THEN** `openspec/schemas/meaningfy/` equals it, and a hand edit of that copy fails `make lint`
  as a stale copy

## ADDED Requirements

### Requirement: A shape names one kind
Every EPIC SHALL name one kind as the first word under `## Kind`: `architecture`, `modelling`,
`development` or `general`. The kinds SHALL be listed once, in the kinds table of `epic-planning`'s
`references/plan-shapes.md`, and the lint SHALL read them from there. A lint check SHALL fail each
active change whose `proposal.md` has no `## Kind`, an empty one, or a first word that is not a
kind; no list SHALL exempt a change; archived changes SHALL be skipped. The EPIC readiness check SHALL
fail a shape with no kind.

#### Scenario: A proposal with no kind fails the lint
- **WHEN** an active change's `proposal.md` has no `## Kind` section, or one with no text
- **THEN** `make lint` reports the change and fails

#### Scenario: An unknown kind fails the lint
- **WHEN** the first word under `## Kind` is `research`
- **THEN** `make lint` reports the unknown kind, lists the known kinds and fails

#### Scenario: Each known kind passes
- **WHEN** the first word under `## Kind` is `architecture`, `modelling`, `development` or `general`,
  bare or in backticks, followed by text or not
- **THEN** the check reports nothing for that change

#### Scenario: The readiness check refuses a shape with no kind
- **WHEN** the planner runs the EPIC readiness check on a proposal with no kind
- **THEN** the check fails and the planner asks the developer for the kind

### Requirement: Each kind says how its work is proven done
The kinds table SHALL give, for each kind, what the PLAN states going in, when the work is done and
who runs it. The `architecture` and `modelling` rows SHALL cite the paragraph of `architecture` and
`conceptual-modelling` that states it; the `development` and `general` rows SHALL state it. A
`general` shape's done-when SHALL be the check its author writes under `## Demo`.

#### Scenario: A modelling shape's proof is found from its kind
- **WHEN** a reader looks up `modelling` in the kinds table
- **THEN** it leads to `conceptual-modelling`'s paragraph naming the competency questions, the domain
  expert's review and `conceptual-modeller`

### Requirement: The shape states its success measure and its demo
Every EPIC SHALL state under `## Success measure` what is measured, from which inputs, against which
baseline, and what must not be used to reach it, and under `## Demo` what the person the work is for
will see or do at acceptance. The EPIC readiness check SHALL judge both; the lint SHALL NOT.

#### Scenario: A measure without a baseline is caught at readiness
- **WHEN** a proposal's success measure names no baseline
- **THEN** the readiness check fails it and the planner asks the developer
