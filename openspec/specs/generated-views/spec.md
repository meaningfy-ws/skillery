# generated-views Specification

## Purpose

A scaffolded project's views are built from its records and use case files: the site's use case pages, the generated `.importlinter` with its freshness check, and the queries over the records' RDF.

## Requirements

### Requirement: The site shows each use case as written
A scaffolded project's documentation build SHALL publish one page and one navigation entry per distinct `architecture/use-cases/<name>/spec.md` that a `use-cases.csv` row's `file` names and that exists, built from that file's text at build time, and SHALL commit no generated page. `make build-docs` SHALL fail when a page links a page, or includes a record table, that does not exist.

#### Scenario: Each use case file has a page
- **GIVEN** a project whose `use-cases.csv` names two existing use case files
- **WHEN** the documentation site is built
- **THEN** it holds one page per file, titled by the file's first heading, and one navigation entry per page
- **AND** the site's other navigation entries are still there

#### Scenario: The published site is built with its toolchain
- **WHEN** a scaffolded project's documentation workflow runs
- **THEN** it installs the documentation toolchain before it builds the site

#### Scenario: A project with no use cases builds
- **GIVEN** a project whose `use-cases.csv` is absent or has no row
- **WHEN** the documentation site is built
- **THEN** the build succeeds with no use case page

#### Scenario: A present use case whose file is missing fails
- **GIVEN** a present `use-cases.csv` row whose `file` does not exist
- **WHEN** the documentation site is built
- **THEN** the build fails naming the row

#### Scenario: A removed use case still linked fails the build
- **GIVEN** a page that links a use case page
- **WHEN** that use case's row and file are removed and the site is built with `make build-docs`
- **THEN** the build fails naming the link

#### Scenario: An included table that is missing fails the build
- **GIVEN** a page that includes a record table
- **WHEN** the table's file is removed and the site is built with `make build-docs`
- **THEN** the build fails naming the table, and with the table present with its header only it passes

#### Scenario: The templates warn against constructs shown raw
- **WHEN** the White and Blue use case templates are read
- **THEN** each says to use no Markdown links, tables or HTML comments and to cite identifiers

### Requirement: The import contracts are generated from the components table
When a present or planned row of `components.csv` has a package, `derive_importlinter.py` SHALL write the whole `.importlinter` from the table: an exhaustive contract over the root package naming each such package once beside the scaffold's layer folders, one forbidden contract per package, the order of the scaffold's layer folders, the layers inside each component, and the domain I/O ban.

#### Scenario: The first component leaves a scaffolded project green
- **GIVEN** a freshly scaffolded project whose first component row, present or planned, has a package
- **WHEN** `make architecture-derive OVERWRITE=1` and then `make check-architecture` run
- **THEN** the check passes, and it still fails when the project's `domain` folder imports its `services` folder

#### Scenario: A forbidden import fails
- **GIVEN** a component that imports another component none of its present or planned rows lists
- **WHEN** `make check-architecture` runs after `make architecture-derive`
- **THEN** it fails naming the importing package's contract `<name>-depends-on`

#### Scenario: A module no component claims fails
- **GIVEN** a top-level module of the root package that is no component's package and no layer folder of the scaffold
- **WHEN** `make check-architecture` runs after `make architecture-derive`
- **THEN** it fails naming the contract `components`

#### Scenario: The domain I/O ban stays whole
- **GIVEN** a component row with a package
- **WHEN** `.importlinter` is generated
- **THEN** its `domain-no-io` contract forbids every module that contract forbids in the scaffold's own `.importlinter`, in the root's `domain` and in each component's, and `check_contracts.py` passes the file

### Requirement: The component rows decide what the contracts allow
A forbidden contract SHALL name the packages that none of its component's present or planned rows lists in `depends_on`. A package that may not exist yet, or no longer, SHALL NOT fail the check by its absence. A planned row without a package SHALL take the package of the present row of its id; any other row without a package, and every draft row, SHALL be left out. A package that is not the root package plus one name SHALL be refused.

#### Scenario: A component being changed may use its new dependency
- **GIVEN** a present component row and a planned row of the same id that adds a dependency
- **WHEN** the component imports that dependency and `make check-architecture` runs after `make architecture-derive`
- **THEN** it passes

#### Scenario: A component being moved passes before and after the move
- **GIVEN** a present component row and a planned row of the same id with another package
- **WHEN** `make check-architecture` runs after `make architecture-derive`, once with the old package and once with the new one
- **THEN** it passes both times

#### Scenario: The rows that reach the file
- **GIVEN** one present, one planned and one draft component row, with distinct ids and packages
- **WHEN** the generator runs
- **THEN** the present package is named as one that must exist, the planned package as optional, and the draft package is absent

#### Scenario: A package outside the root package is refused
- **WHEN** a present or planned row has a `package` that is not the root package plus one name
- **THEN** the generator prints the table, the row's id and `package`, writes nothing, and exits 1

### Requirement: A hand-owned import contract file is replaced only on request
Without a row that counts, the generator SHALL leave `.importlinter` untouched. It SHALL NOT replace a `.importlinter` that lacks its generated marker unless given the explicit overwrite flag. `make records-flip` SHALL run the generator after the flip in a project that holds it.

#### Scenario: The archive flip regenerates the contracts
- **GIVEN** a generated `.importlinter` and a planned component row whose change is archived
- **WHEN** `make records-flip` runs for that change
- **THEN** `.importlinter` names the component's package as one that must exist, and `make check-architecture` reports no stale file

#### Scenario: The archive flip keeps a hand-written file
- **GIVEN** a `.importlinter` without the generated marker and a planned component row whose change is archived
- **WHEN** `make records-flip` runs for that change
- **THEN** it exits 0 with the row present and the file unchanged

#### Scenario: No component rows leaves the hand-owned file
- **GIVEN** a project with no `components.csv`, or one whose rows are drafts or have no package
- **WHEN** `make architecture-derive` runs
- **THEN** `.importlinter` is unchanged and nothing is printed

#### Scenario: A hand-written file is not overwritten
- **GIVEN** a present component row and a `.importlinter` without the generated marker
- **WHEN** `make architecture-derive` runs
- **THEN** it exits non-zero with one line saying to move the rules into `components.csv` and rerun with `OVERWRITE=1`, and the file is unchanged

#### Scenario: The overwrite flag replaces a hand-written file
- **GIVEN** a present component row and a `.importlinter` without the generated marker
- **WHEN** `make architecture-derive OVERWRITE=1` runs
- **THEN** `.importlinter` holds the generated text, and any value of `OVERWRITE` other than `1` leaves the file unchanged

### Requirement: A stale import contract file fails the architecture check
`make check-architecture` SHALL fail when `.importlinter` differs from what the generator would write from `components.csv`, and SHALL print one line naming the file and `make architecture-derive`.

#### Scenario: The table changed and the file was not regenerated
- **GIVEN** a generated `.importlinter`
- **WHEN** a present or planned row with a package is added to `components.csv` and `make check-architecture` runs
- **THEN** it fails with the stale line before running import-linter

#### Scenario: The generated file was edited by hand
- **WHEN** a line of a generated `.importlinter` is edited and `make check-architecture` runs
- **THEN** it fails with the stale line

#### Scenario: The last component row was removed
- **GIVEN** a generated `.importlinter` and a `components.csv` with no present or planned row that has a package
- **WHEN** `make check-architecture` runs
- **THEN** it fails naming the generated file with no rows behind it

### Requirement: The architecture check names a layer folder without a row
When a generated `.importlinter` is current, `make check-architecture` SHALL print one line naming each layer folder of the scaffold that exists in the root package and that no row of `components.csv` has as its package. The line SHALL NOT fail the check.

#### Scenario: A layer folder without a row
- **GIVEN** a generated `.importlinter` that is current, and a `domain` folder in the root package that no component row has as its package
- **WHEN** `make check-architecture` runs
- **THEN** it prints a line naming the `domain` folder, and passes

#### Scenario: A project without component rows
- **GIVEN** a freshly scaffolded project whose `components.csv` has no row
- **WHEN** `make check-architecture` runs
- **THEN** it prints no line about a missing row

### Requirement: The records' relations are answered by queries
A project scaffolded with code, product or library, SHALL hold one SPARQL query file in `scripts/quality/` for each of seven questions over the file `make records-rdf` writes: decisions no driver shapes, White use cases no Blue one refines, the components depending on each component, superseded decisions, contracts no rule guards, threats nothing mitigates, and White use cases no screen serves. The queries SHALL need no change to the rendering or the record schema.

#### Scenario: A decision no driver shapes
- **GIVEN** a rendered record set with one decision that no driver's `shapes` names
- **WHEN** the query runs
- **THEN** it returns exactly that decision

#### Scenario: A White use case nothing refines
- **GIVEN** a rendered record set with one White use case that no Blue row's `refines` names
- **WHEN** the query runs
- **THEN** it returns exactly that use case, and no Blue one

#### Scenario: Components that depend through another
- **GIVEN** C-3 whose `depends_on` names C-2, and C-2 whose `depends_on` names C-1
- **WHEN** the query runs
- **THEN** C-2 and C-3 are returned as depending on C-1, and C-3 as depending on C-2

#### Scenario: A superseded decision
- **GIVEN** a decision whose `supersedes` names an earlier one
- **WHEN** the query runs
- **THEN** it returns exactly the earlier decision

#### Scenario: A contract no rule guards
- **GIVEN** a present contract whose `guarded_by` is empty or names only a draft rule
- **WHEN** the query runs
- **THEN** it returns exactly that contract

#### Scenario: A threat nothing mitigates
- **GIVEN** a present threat, a present risk and a present debt, each with an empty `mitigated_by`
- **WHEN** the query runs
- **THEN** it returns exactly the threat

#### Scenario: A White use case no screen serves
- **GIVEN** one White use case whose Blue one a screen's `serves` names, and one that no screen reaches
- **WHEN** the query runs
- **THEN** it returns exactly the second

### Requirement: Only built or planned records count in the queries
A draft row SHALL never count, and every record a query returns SHALL be present. A planned driver, Blue use case, rule, decision, contract or screen closes a gap; a planned component or decision adds no dependent and supersedes nothing. A chain of dependencies through a draft or planned component SHALL NOT count; the components query MAY omit a chain of three or more steps when another chain between the same two components runs through such a component.

#### Scenario: A draft row does not close a gap
- **GIVEN** a present decision that only a draft driver's `shapes` names
- **WHEN** the query runs
- **THEN** it returns that decision, and no longer does once the driver is planned
