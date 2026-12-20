## ADDED Requirements

### Requirement: The guard watches the source
`check_test_integrity.py` SHALL report every file added, changed or deleted under `architecture/` or
`model/` since the merge base as `source changed`, unless the use case rule already reports it; only
a decision line of the branch's own (a commit message since the merge base, or a change's
`design.md` or decisions log changed since the merge base) naming the file SHALL lift it. A row's
`realised_by` SHALL lift nothing (DEC-2).

#### Scenario: A record edited outside any change
- **WHEN** a branch changes a row of `architecture/modules/architecture/examples/drivers.csv` and no
  decision line names that path
- **THEN** the guard prints `architecture/modules/architecture/examples/drivers.csv:<line>: source
  changed: no decision line names this path` and exits 1

#### Scenario: The same edit inside a change
- **WHEN** the branch adds an open change whose `design.md` holds `D-2 architecture/modules/architecture/examples/drivers.csv`
- **THEN** the guard prints the finding `lifted by D-2` and exits 0

#### Scenario: Another change's line
- **WHEN** that `design.md` was already on the base and the branch does not change it
- **THEN** the finding is not lifted and the guard exits 1

#### Scenario: A model edit
- **WHEN** a branch changes `model/schema.yaml` and no decision line names it
- **THEN** the guard reports `source changed` for it and exits 1

### Requirement: An archived spec delta is no finding
The guard's spec rule SHALL match `openspec/changes/<x>/specs/...` only when `<x>` is not `archive`
and `specs` is the fourth path part (DEC-4).

#### Scenario: The archive copies a delta
- **WHEN** a branch adds `openspec/changes/archive/2026-12-20-add-cache/specs/cache/spec.md`
- **THEN** the guard reports no finding for that path

### Requirement: An accepted decision is never rewritten
The guard SHALL report `accepted decision rewritten: <ADR id>` for each row of the merge base's
`decisions.csv` whose status is present when that row changes or is removed, or the prose file its
`file` cell names changes, and only a decision line holding the path, the ADR id and `wording only`
SHALL lift it (DEC-3).

#### Scenario: A rewrite with an ordinary decision line
- **WHEN** a branch edits the text of present ADR-0003's prose file and a line `D-4 <that path>` exists
- **THEN** `source changed` is lifted, `accepted decision rewritten: ADR-0003` is not, and the guard exits 1

#### Scenario: A wording fix
- **WHEN** the decision line reads `D-4 <that path>: ADR-0003 wording only`
- **THEN** both findings are lifted and the guard exits 0

#### Scenario: A wording fix beside a rewrite
- **WHEN** the same branch also rewrites present ADR-0004 in `decisions.csv` and no line names ADR-0004
- **THEN** `accepted decision rewritten: ADR-0004` is not lifted and the guard exits 1

#### Scenario: A decision replaced
- **WHEN** a branch adds ADR-0007, planned, whose `supersedes` cell names ADR-0003, and leaves ADR-0003 untouched
- **THEN** the guard reports only `source changed` on `decisions.csv`, which a decision line lifts

### Requirement: An archived change's decision lines still lift
The guard SHALL read decision lines from `design.md` and `evidence/decisions-log.md` of every change
folder added under `openspec/changes/archive/` since the merge base, besides the open changes
(DEC-4).

#### Scenario: The archive commit
- **WHEN** a branch archives `add-cache`, whose archived `design.md` names `drivers.csv` in a
  decision line, and the archive step flipped a row of `drivers.csv`
- **THEN** the `drivers.csv` finding is lifted

### Requirement: The archive step makes a change's planned rows present
The archive step SHALL be `flip_records.py <change-id> <tables-dir> <changes-dir>`, run by
`make records-flip CHANGE=<id>`; it SHALL set the status of each row that is planned with `realised_by` equal to the change id to
present, leave every other row's bytes and every other cell of a flipped row unchanged, keep `realised_by`, run no command read from a
cell, print one line per flipped row and refuse a change that is not archived (DEC-5).

#### Scenario: Flip after archive
- **WHEN** `add-cache` is archived and `drivers.csv` holds DR-3 planned by `add-cache` and DR-4
  planned by `add-auth`
- **THEN** the step prints `drivers.csv: DR-3: planned -> present`, DR-3 is present, and DR-4 and
  every other row are byte-identical

#### Scenario: A second run
- **WHEN** the step runs again for `add-cache`
- **THEN** it prints nothing, changes nothing and exits 0

#### Scenario: A change still open
- **WHEN** the step runs for a change whose folder is not under `openspec/changes/archive/`
- **THEN** it prints `records-flip: add-cache is not archived`, changes nothing and exits 2

### Requirement: A planned row names an open change
`check_records.py`, given the changes folder, SHALL fail a planned row whose `realised_by` names no
folder under it other than `archive` (DEC-8).

#### Scenario: A cut or forgotten change
- **WHEN** DR-5 is planned with `realised_by` `old-idea` and no `openspec/changes/old-idea/` exists
- **THEN** the check prints `drivers.csv: DR-5: realised_by: names no open change` and exits 1

### Requirement: A development change keeps to its kind
`check_fit.py [BASE [CHANGE]]`, run by `make check-fit`, SHALL take the change from `CHANGE` or from
the branch `feature/<id>`; in an open change whose kind is development it SHALL fail each file changed
under `architecture/` outside `architecture/use-cases/` and other than `use-cases.csv`, naming an
architecture shape, and each file changed under `model/`, naming a modelling shape, unless a
ride-along line under What Changes names the file and the appetite is TINY or SMALL, which never
exempts a record table or a page; otherwise it SHALL print nothing and exit 0 (DEC-6).

#### Scenario Outline: The fit of a change
- **WHEN** change `<id>` of kind `<kind>` and appetite `<appetite>` changes `<file>` with `<declaration>`
- **THEN** the check exits `<exit>` and prints `<line>`

  | id | kind | appetite | file | declaration | exit | line |
  |---|---|---|---|---|---|---|
  | add-cache | development | SMALL | `examples/components.csv` | none | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `model/customer.yaml` | none | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `model/customer.yaml` | "`customer` schema: optional slot, ride-along" | 0 | nothing |
  | add-cache | development | MEDIUM | `model/customer.yaml` | the same ride-along | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `examples/components.csv` | "`components.csv`: ride-along" | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `architecture/use-cases/order/spec.md` | none | 0 | nothing |
  | add-cache | development | SMALL | `examples/use-cases.csv` | none | 0 | nothing |
  | add-cache | development | SMALL | `pages/adr/0003.adoc` | "`0003.adoc`: ride-along" | 1 | needs an architecture shape |
  | shape-api | general | SMALL | `examples/components.csv` | none | 0 | nothing |

#### Scenario: No open change
- **WHEN** the branch is `main` and no `CHANGE` is given
- **THEN** the check prints nothing and exits 0

### Requirement: The fit check is advisory at Standard
`tiers.tsv` SHALL hold the row `fit make check-fit off advisory enforced` (DEC-7), and
`Makefile.tmpl` SHALL define `check-fit` and `records-flip`.

#### Scenario: Levels by tier
- **WHEN** projects are scaffolded at the Script, Standard and Critical tiers
- **THEN** `check-fit` is absent from the first's gates, in `ADVISORY` of the second and in `CHECKS` of the third

### Requirement: Stewardship covers the whole source
`spec-stewardship` SHALL state that where a project keeps `architecture/`, its records, use cases and
`model/` are the source it cares for, that the archive step runs after `openspec archive`, and SHALL
cite `living-specification` for the rule of change. `living-specification` SHALL state that a change
names each source file it edits in a decision line of its `design.md`, and that a planned row turns
present when the change it names is archived (DEC-10).

#### Scenario: An archive in a project with records
- **WHEN** a lead archives a change per `spec-stewardship` in a project with `architecture/`
- **THEN** the procedure runs `make records-flip CHANGE=<id>` after `openspec archive` and before
  `make fix-spec-links`

### Requirement: The model stays where it is
The model SHALL stay in `model/`; no template, target or skill SHALL move it (DEC-9).

#### Scenario: A product scaffold
- **WHEN** `scaffold.sh` scaffolds a product
- **THEN** `model/schema.yaml` exists and `architecture/model/` does not
