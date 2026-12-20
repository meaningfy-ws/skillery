## MODIFIED Requirements

### Requirement: The table of homes states what is true today
The skill's table of homes SHALL name, for each kind of fact, the home it has today and the skill that
owns that home. The skill SHALL NOT name a source-folder path, generated spec files, a merge of deltas
other than the spec deltas, an orientation-index generator or page types (DEC-3, INV-2). Use cases
SHALL be named as the specs in `openspec/specs/` that a `use-cases.csv` row names, not as a home of
their own.

#### Scenario: Where required behaviour lives
- **WHEN** a reader asks where a project's requirement statements live
- **THEN** the table answers `openspec/specs/`, owned by `spec-stewardship`, use cases being the specs a `use-cases.csv` row names, and the `architecture` row names no use cases

#### Scenario: A planned framework part
- **WHEN** the skill's text is searched for `openspec/architecture`, `specs-project`, `make index`, `docs-generate` or `pages-owed`
- **THEN** the search finds nothing
