## RENAMED Requirements

- FROM: `### Requirement: The offer ladder has one owner and one set of names`
- TO: `### Requirement: The general commercial rules have one owner`

## MODIFIED Requirements

### Requirement: The general commercial rules have one owner
`semantic-consulting-coach/references/engagement-lifecycle.md` SHALL own the general commercial
rules; every other catalogue file SHALL cite it. The names of a package's stages (for example
discovery workshop, Proof of Value, Scaling) SHALL come from that package's document, and no text by
which a skill or an agent advises, frames or writes an offer SHALL present one package's ladder as
the company's only offer. The Odoo pipelines with their stage texts and tags, worked examples, and the documents under
`docs/practice/` that describe the roles in today's package, MAY name its stages. The former
Light/Deep names SHALL NOT be used. Presale SHALL remain the only free stage.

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
