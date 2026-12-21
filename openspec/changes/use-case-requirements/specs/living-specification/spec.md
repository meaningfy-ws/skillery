## MODIFIED Requirements

### Requirement: The table of homes states what is true today
The skill's table of homes SHALL name, for each kind of fact, the home it has today and the skill that
owns that home. The skill SHALL NOT name a merge of deltas other than the spec deltas, an
orientation-index generator or page types (DEC-3, INV-2). Use cases SHALL be named at their home
`architecture/use-cases/`, owned by `architecture`, with `openspec/specs/` as the view OpenSpec
reads.

#### Scenario: Where required behaviour lives
- **WHEN** a reader asks where a project's requirement statements live
- **THEN** the table answers `architecture/use-cases/`, owned by `architecture`, each use case named by a `use-cases.csv` row and reached by OpenSpec through `openspec/specs/`

#### Scenario: A planned framework part
- **WHEN** the skill's text is searched for `openspec/architecture`, `specs-project`, `make index`, `docs-generate` or `pages-owed`
- **THEN** the search finds nothing
