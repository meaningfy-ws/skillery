## RENAMED Requirements

- FROM: `### Requirement: The offer ladder has one owner and one set of names`
- TO: `### Requirement: The general commercial rules have one owner`

## MODIFIED Requirements

### Requirement: The general commercial rules have one owner
`semantic-consulting-coach/references/engagement-lifecycle.md` SHALL own the general commercial
rules; every other catalogue file SHALL cite it. A package's stage names SHALL come from its
document, and no text by which a skill or an agent advises, frames or writes an offer SHALL present
one package's ladder as the only offer. The former Light/Deep names SHALL NOT be used. Presale SHALL
remain the only free stage.

#### Scenario: A file uses a former name
- **WHEN** a file under `skills/`, `docs/`, `use-cases/` or `agents/` says "Light tier" or "Deep tier"
- **THEN** the file is out of conformance

#### Scenario: A file presents one package as the offer
- **WHEN** a skill describes the Proof of Value as Meaningfy's paid offer without naming it as one
  package's stage
- **THEN** the file is out of conformance and MUST point to the package in hand

#### Scenario: A pipeline tag names a stage
- **WHEN** a pipeline stage, its requirements text or an Odoo tag names the discovery workshop, the
  Proof of Value or Scaling
- **THEN** the file is in conformance, provided it states no duration, price or term

#### Scenario: A worked example or a practice document names a stage
- **WHEN** a worked example, or a document under `docs/practice/` that describes the roles in today's
  package, names that package's stages
- **THEN** the file is in conformance
