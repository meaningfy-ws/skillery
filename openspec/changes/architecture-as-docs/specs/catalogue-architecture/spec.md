## MODIFIED Requirements

### Requirement: Use cases are catalogued one file each

Each use case the catalogue serves SHALL be one file `architecture/use-cases/<white-name-kebab>/spec.md`, a
White use case in the Cockburn convention of the `architecture` skill, with one row in `use-cases.csv`
and its catalogue facts in `catalogue.yaml` beside it. Validation SHALL fail otherwise.

#### Scenario: Adding a use case

- **WHEN** a contributor adds `architecture/use-cases/<white-name-kebab>/spec.md`, a valid
  `catalogue.yaml` beside it and its row in `use-cases.csv`
- **THEN** validation passes and the regenerated views list it under its area, with no other file
  edited by hand

#### Scenario: A use case naming a skill that does not exist

- **WHEN** a use case's `served_by.skills` names `offer-writer` and no such skill exists
- **THEN** validation fails, naming the use case and the unknown skill

### Requirement: A use-case body follows the template

A use case file of the catalogue SHALL have the form that the spec `use-case-requirements` and the
`architecture` skill's reference `use-cases-cockburn.md` state, and `make check-specs` SHALL check it.
It SHALL also state its Artefacts, Evidence, Feedback Loop, Slices and Open Points (the last opening
with a confidence rating). Validation SHALL fail otherwise.

#### Scenario: A use case without its evidence

- **WHEN** a use case does not state its Evidence
- **THEN** validation fails, naming the use case and the missing part

#### Scenario: A scenario without an id

- **WHEN** a scenario of a use case file in the catalogue has no scenario id
- **THEN** `make check-specs` prints one line naming the file, and exits 1

### Requirement: The use-case view is generated

The catalogue map generator SHALL generate two views from the use-case files and the `catalogue.yaml`
beside each. The user view SHALL show
each use case's trigger, success guarantee and start command, grouped by audience and area. The gap
map, under the development pages, SHALL show each use case by area with its status and, where set, the
follow-on change that closes it. Drift between the files and a view SHALL fail validation.

#### Scenario: A stale view

- **WHEN** a use case's `status` changes and the gap map is not regenerated
- **THEN** validation fails and names the regeneration command

#### Scenario: A business user looks for what to ask for

- **WHEN** a business user opens the user view
- **THEN** each use case shows when to use it, what the user gets and how to start it, under its
  audience

### Requirement: Documentation has three doors

The README's documentation section SHALL route by intention through three doors: Install (setup per
CLI), Use (the use-case view to the agent or skill and its Quick Start) and Develop (the method and
the catalogue architecture). Every link in the three doors SHALL resolve.

#### Scenario: A colleague who wants to use the catalogue

- **WHEN** a colleague opens the README to find help for writing a proposal
- **THEN** the Use door leads to the user view of the use cases, where the proposals use case shows how
  to start the skills or agent that serve it

### Requirement: Every skill and agent serves a use case

Every skill under `skills/` and every agent under `agents/` SHALL be named in the `served_by` of at
least one use case in `architecture/use-cases/`. Validation SHALL fail for a skill or agent that no use
case names.

#### Scenario: A new skill without a use case

- **WHEN** a contributor adds `skills/offer-writing/` and no use case names it in `served_by`
- **THEN** validation fails, naming the skill and telling the contributor to add it to a use case

#### Scenario: A repository without a use-case catalogue

- **WHEN** a repository that uses the method checks has no `architecture/use-cases/` directory
- **THEN** the coverage check reports nothing

### Requirement: Future features are listed in one file

`openspec/roadmap.yaml` SHALL list every feature still to be built in the catalogue. Every use case whose
`status` is `partial` or `missing` SHALL name in `change` a change that appears in that file. Validation
SHALL fail otherwise.

#### Scenario: A use case waiting for a feature

- **WHEN** UC-W17 has status `missing` and change `add-visual-design`
- **THEN** `openspec/roadmap.yaml` lists `add-visual-design`

#### Scenario: A change that the roadmap does not list

- **WHEN** a `partial` use case names a `change` that is not in `openspec/roadmap.yaml`
- **THEN** the lint fails, naming the use case and the change

## ADDED Requirements

### Requirement: Use cases are catalogued one file each, catalogue facts

The file `architecture/use-cases/<white-name-kebab>/catalogue.yaml` SHALL hold the catalogue facts of
the use case beside it: `served_by`, `area` and `status`, and optionally `change`. The use case file SHALL
carry no frontmatter. `area` SHALL be a term of the `area` facet, and every name in `served_by` SHALL
exist in the catalogue. Validation SHALL fail otherwise.

#### Scenario: An area outside the facet

- **WHEN** a `catalogue.yaml` names an `area` that `facets.yaml` does not list
- **THEN** validation fails, naming the use case and the area
