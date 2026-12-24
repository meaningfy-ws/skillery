# catalogue-architecture Specification

## Purpose
How the catalogue describes what it serves and how its parts fit: one file per use case, a generated gap map, foundation skills instead of cross-skill paths, and documentation entered through three doors (Install, Use, Develop).
## Requirements
### Requirement: Use cases are catalogued one file each

Each use case the catalogue serves SHALL be one file `use-cases/<id>-<slug>.md`, a White use case in the
Cockburn convention of the `architecture` skill, with frontmatter `id` (`UC-W<n>`, matching the file
name), `title`, `primary_actor`, `trigger`, `success_guarantee`, `area`, `served_by` and `status`,
and optionally `change`. `area` SHALL be a term of
the `area` facet, and every name in `served_by` SHALL exist in the catalogue. Validation SHALL fail otherwise.

#### Scenario: Adding a use case

- **WHEN** a contributor adds `use-cases/UC-W22-<slug>.md` with valid frontmatter
- **THEN** validation passes and the regenerated `docs/modules/ROOT/pages/development/use-case-gap-map.adoc` lists it under its area, with no
  other file edited by hand

#### Scenario: A use case naming a skill that does not exist

- **WHEN** a use case's `served_by.skills` names `offer-writer` and no such skill exists
- **THEN** validation fails, naming the use case and the unknown skill

### Requirement: A use-case body follows the template

Each use case the catalogue serves SHALL have a body holding every section of
`docs/modules/ROOT/pages/development/use-case-template.adoc` in its order: Brief Description, Stakeholders and Interests,
Preconditions, Minimal Guarantees, Main Success Scenario, Extensions, Out of Scope, Artefacts,
Evidence, Feedback Loop, Slices and Open Points (the last opening with a confidence rating).
Validation SHALL fail otherwise.

#### Scenario: A use case without its evidence

- **WHEN** a use case has no `## Evidence` section
- **THEN** validation fails, naming the use case and the missing section

### Requirement: The use-case view is generated

`docs/modules/ROOT/pages/development/use-case-gap-map.adoc` SHALL be generated from the use-case files by the catalogue map generator, showing
each use case by area with its status and, where set, the follow-on change that closes it. Drift between
the files and the view SHALL fail validation.

#### Scenario: A stale view

- **WHEN** a use case's `status` changes and `docs/modules/ROOT/pages/development/use-case-gap-map.adoc` is not regenerated
- **THEN** validation fails and names the regeneration command

### Requirement: Shared resources live in foundation skills, cited by name

A resource used by more than one skill SHALL live in a foundation skill that holds the resource and no
method, placed in a bundle that every bundle using it
contains or requires. No file under `skills/<a>/` SHALL link to a path under `skills/<b>/`; a skill
SHALL cite another skill by name. A workflow file is an asset of its host skill under
`assets/workflows/` and SHALL name other skills only by name.

#### Scenario: A cross-skill path

- **WHEN** `skills/explanatory-writing/SKILL.md` links to `../executive-communication/references/company-voice.md`
- **THEN** validation fails, naming both skills and the link

#### Scenario: A core-only install

- **WHEN** a user installs only `meaningfy-core`
- **THEN** every resource that `explanatory-writing` cites is installed with it

### Requirement: A mod reads skill assets through its bundle's links

A mod SHALL read a skill asset only
through the links `make bundles` renders into its bundle, never through a path into another bundle.

#### Scenario: The mod reads a workflow file

- **WHEN** navigator loads the epic-delivery workflow
- **THEN** it reads it under its own bundle's `data/workflows/`, a link `make bundles` rendered to `skills/epic-delivery/assets/workflows/`

### Requirement: Documentation has three doors

The README's documentation section SHALL route by intention through three doors: Install (setup per
CLI), Use (the use-case view to the agent or skill and its Quick Start) and Develop (the method and
the catalogue architecture). Every link in the three doors SHALL resolve.

#### Scenario: A colleague who wants to use the catalogue

- **WHEN** a colleague opens the README to find help for writing a proposal
- **THEN** the Use door leads to `docs/modules/ROOT/pages/use-cases/index.adoc`, where the proposals use case names the skills or
  agent that serve it

### Requirement: Every skill and agent serves a use case

Every skill under `skills/` and every agent under `agents/` SHALL be named in the `served_by` of at
least one use case in `use-cases/`. Validation SHALL fail for a skill or agent that no use case names.

#### Scenario: A new skill without a use case

- **WHEN** a contributor adds `skills/offer-writing/` and no use case names it in `served_by`
- **THEN** validation fails, naming the skill and telling the contributor to add it to a use case

#### Scenario: A repository without a use-case catalogue

- **WHEN** a repository that uses the method checks has no `use-cases/` directory
- **THEN** the coverage check reports nothing

### Requirement: Future features are listed in one file

`docs/modules/ROOT/pages/future-features.adoc` SHALL list every feature still to be built in the catalogue, each with its
use cases, bundle, the agents and skills to build, the material it needs, whether that material is in
hand, and its change. Every use case whose `status` is `partial` or `missing` SHALL name in `change`
a change that appears in that file.

#### Scenario: A use case waiting for a feature

- **WHEN** UC-W17 has status `missing` and change `add-visual-design`
- **THEN** `docs/modules/ROOT/pages/future-features.adoc` has a row for `add-visual-design` listing UC-W17

