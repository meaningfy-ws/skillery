## ADDED Requirements

### Requirement: The site shows each use case as written
A scaffolded project's documentation build SHALL publish one page and one navigation entry per `architecture/use-cases/<name>/spec.md`, built from that file's text at build time, and SHALL commit no generated page.

#### Scenario: Each use case folder has a page
- **GIVEN** a project with two use case folders
- **WHEN** the documentation site is built
- **THEN** it holds one page per folder, titled by the file's first heading, and one navigation entry per page

#### Scenario: A project with no use cases builds
- **GIVEN** a project whose use case folder is empty or absent
- **WHEN** the documentation site is built
- **THEN** the build succeeds with no use case page

#### Scenario: A removed use case still linked fails the build
- **GIVEN** a page that links a use case page
- **WHEN** that use case folder is removed and the site is built with `make build-docs`
- **THEN** the build fails naming the link

#### Scenario: The templates warn against constructs shown raw
- **WHEN** the White and Blue use case templates are read
- **THEN** each says to use no Markdown links, tables or HTML comments and to cite identifiers

### Requirement: The import contracts are generated from the components table
When `components.csv` holds a present or planned row, `derive_importlinter.py` SHALL write the whole `.importlinter` from it: an exhaustive layers contract over the root package listing every present or planned component, one forbidden contract per present component whose `depends_on` omits another present component, naming those, the per-component layers and the domain I/O ban. Without such a row it SHALL leave `.importlinter` untouched. `make records-flip` SHALL run the generator after the flip when `components.csv` exists.

#### Scenario: The archive flip regenerates the contracts
- **GIVEN** a planned component row whose change is archived
- **WHEN** `make records-flip` runs for that change
- **THEN** `.importlinter` gives the component its forbidden contract and `make check-architecture` reports no stale file

#### Scenario: A forbidden import fails
- **GIVEN** a present component whose `depends_on` omits another present component it imports
- **WHEN** `make check-architecture` runs after `make architecture-derive`
- **THEN** it fails naming the importing component's contract `<id>-depends-on`

#### Scenario: A module no component claims fails
- **GIVEN** a top-level module of the root package that no present or planned row names
- **WHEN** `make check-architecture` runs after `make architecture-derive`
- **THEN** it fails naming the exhaustive layers contract

#### Scenario: The rows that reach the file
- **GIVEN** one present, one planned and one draft component row
- **WHEN** the generator runs
- **THEN** the present package is listed in the layers contract with its own forbidden contract, the planned package is listed as optional with none, and the draft package is absent

#### Scenario: No component rows leaves the hand-owned file
- **GIVEN** a project with no `components.csv`, or one with only draft rows
- **WHEN** `make architecture-derive` runs
- **THEN** `.importlinter` is unchanged and nothing is printed

#### Scenario: A package outside the root package is refused
- **WHEN** a row's `package` is not the root package plus one name
- **THEN** the generator prints the table, the row's id and `package`, writes nothing, and exits 1

### Requirement: A stale import contract file fails the architecture check
`make check-architecture` SHALL fail when `.importlinter` differs from what the generator would write from `components.csv`, and SHALL print one line naming the file and `make architecture-derive`.

#### Scenario: The table changed and the file was not regenerated
- **GIVEN** a generated `.importlinter`
- **WHEN** a row is added to `components.csv` and `make check-architecture` runs
- **THEN** it fails with the stale line before running import-linter

#### Scenario: The generated file was edited by hand
- **WHEN** a line of a generated `.importlinter` is edited and `make check-architecture` runs
- **THEN** it fails with the stale line

#### Scenario: The last component row was removed
- **GIVEN** a generated `.importlinter` and a `components.csv` with no present or planned row
- **WHEN** `make check-architecture` runs
- **THEN** it fails naming the generated file with no rows behind it
