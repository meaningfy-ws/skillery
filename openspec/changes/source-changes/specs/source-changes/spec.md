## ADDED Requirements

### Requirement: The guard watches the source
`check_test_integrity.py` SHALL report every file added, changed or deleted under `architecture/`,
the model and the use cases included, since the merge base as `source changed`; only a decision line of the branch's own (a commit
message since the merge base, or a change's `design.md` or decisions log changed since the merge
base) naming the file SHALL lift it. A row's `realised_by` SHALL lift nothing (DEC-2).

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
- **WHEN** a branch changes `architecture/model/schema.yaml` and no decision line names it
- **THEN** the guard reports `source changed` for it and exits 1

### Requirement: A present record is never rewritten
The guard SHALL report `present record rewritten: <id>` when a present row of a records table
changes in a meaning cell (any column but `status`, `realised_by`, `read_by`, `read_on`), when a
present `decisions.csv` row is removed, or when the prose file a present ADR's `file` cell names
changes; only a decision line holding the path, the id and `wording only` SHALL lift it. A present
row that equals the base's planned row of its id, realised by a change archived on the branch, SHALL
give no such finding (DEC-3).

#### Scenario: A present row edited in place
- **WHEN** a branch edits the title of present DR-3 and a line `D-4 <that path>` exists
- **THEN** `source changed` is lifted, `present record rewritten: DR-3` is not, and the guard exits 1

#### Scenario: A change planned beside the present row
- **WHEN** a branch adds a planned DR-3 beside the present DR-3, leaves the present row untouched,
  and a line `D-4 <that path>` exists
- **THEN** the guard reports only `source changed`, lifted, and exits 0

#### Scenario: A wording fix beside a rewrite
- **WHEN** a line reads `D-4 <that path>: DR-3 wording only` and the same branch also rewrites
  present DR-4, which no line names
- **THEN** the DR-3 finding is lifted, `present record rewritten: DR-4` is not, and the guard exits 1

#### Scenario: A decision replaced
- **WHEN** a branch adds ADR-0007, planned, whose `supersedes` cell names ADR-0003, and leaves ADR-0003 untouched
- **THEN** the guard reports only `source changed` on `decisions.csv`, which a decision line lifts

### Requirement: A read-back is void when its text changes
The guard SHALL report `read-back void: <id>` for a planned or present row whose meaning cells differ
from its base row's while its `read_on` is not later than the base row's; no decision line SHALL
lift it (DEC-14).

#### Scenario: A text changed after the reading
- **WHEN** a branch changes the title of planned DR-2 and keeps its `read_on`
- **THEN** the guard reports `read-back void: DR-2` and exits 1, whatever decision line names the path

#### Scenario: Read back again
- **WHEN** the same branch also sets a later `read_on` on DR-2
- **THEN** no `read-back void` finding is reported

### Requirement: A change to the readers list is named
The guard SHALL report `readers changed` when the readers list of `architecture-records` changes,
lifted only by a decision line holding its path and the word `readers` (DEC-14).

#### Scenario: A reader added
- **WHEN** a branch adds a name to the readers list and a line names its path without `readers`
- **THEN** `source changed` is lifted, `readers changed` is not, and the guard exits 1

### Requirement: An archived change's decision lines still lift
The guard SHALL read decision lines from `design.md` and `evidence/decisions-log.md` of every change
folder added under `openspec/changes/archive/` since the merge base, besides the open changes
(DEC-4).

#### Scenario: The archive commit
- **WHEN** a branch archives `add-cache`, whose archived `design.md` names `drivers.csv` in a
  decision line, and the archive step replaced DR-3 in `drivers.csv`
- **THEN** the `drivers.csv` finding is lifted and no `present record rewritten` is reported

### Requirement: The archive step makes a change's planned rows present
The archive step SHALL be `flip_records.py <change-id> <tables-dir> <changes-dir>`, run by
`make records-flip CHANGE=<id>`. For each row planned with `realised_by` equal to the change id it
SHALL replace the present row of the same id by that row with status present, or, with no present
row of that id, set its status to present; it SHALL leave every other row's bytes unchanged, keep
`realised_by`, run no command read from a cell, print one line per row, and refuse a change that is
not archived or a table with a repeated id (DEC-5).

#### Scenario: Flip after archive
- **WHEN** `add-cache` is archived and `drivers.csv` holds present DR-3, DR-3 and DR-8 planned by
  `add-cache`, and DR-2 planned by another change
- **THEN** the step prints `drivers.csv: DR-3: planned -> present, replaces present` and
  `drivers.csv: DR-8: planned -> present`, one DR-3 remains, present, and DR-2 and every other row
  are byte-identical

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
under `architecture/` other than `use-cases.csv`, the use case files and the model, naming an
architecture shape, and each file changed under `architecture/model/`, naming a modelling shape, unless a ride-along line under What Changes names
the file and the appetite is TINY or SMALL, which never exempts a record table or a page; any other
path SHALL pass; otherwise it SHALL print nothing and exit 0 (DEC-6).

#### Scenario Outline: The fit of a change
- **WHEN** change `<id>` of kind `<kind>` and appetite `<appetite>` changes `<file>` with `<declaration>`
- **THEN** the check exits `<exit>` and prints `<line>`

  | id | kind | appetite | file | declaration | exit | line |
  |---|---|---|---|---|---|---|
  | add-cache | development | SMALL | `examples/components.csv` | none | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `architecture/model/customer.yaml` | none | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `architecture/model/customer.yaml` | "`customer` schema: optional slot, ride-along" | 0 | nothing |
  | add-cache | development | MEDIUM | `architecture/model/customer.yaml` | the same ride-along | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `examples/components.csv` | "`components.csv`: ride-along" | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `architecture/use-cases/order/spec.md` | none | 0 | nothing |
  | add-cache | development | SMALL | `examples/use-cases.csv` | none | 0 | nothing |
  | add-cache | development | SMALL | `pages/decisions/adr-0003.adoc` | "`adr-0003.adoc`: ride-along" | 1 | needs an architecture shape |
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
`spec-stewardship` SHALL state that where a project keeps `architecture/`, its records, use cases
and model are truth it cares for, that the archive step runs after `openspec
archive`, and SHALL cite `living-specification` for the rule of change. `living-specification` SHALL
state that a change never edits a present row but adds a planned row of the same id, that it names
each source file it edits in a decision line of its `design.md`, and that a planned row replaces or
becomes the present row when the change it names is archived (DEC-10).

#### Scenario: An archive in a project with records
- **WHEN** a lead archives a change per `spec-stewardship` in a project with `architecture/`
- **THEN** the procedure runs `make records-flip CHANGE=<id>` after `openspec archive` and before
  `make fix-spec-links`

### Requirement: The model lives in architecture/model/
The scaffold SHALL put the model in `architecture/model/`, the Makefile SHALL read it from
`MODEL_DIR` (default `architecture/model`), no skill text SHALL name a root `model/` as the
project's model folder, and `check-setup` SHALL report a repository whose model is not there (DEC-9).

#### Scenario: A product scaffold
- **WHEN** `scaffold.sh` scaffolds a product
- **THEN** `architecture/model/schema.yaml` exists and a root `model/` does not

#### Scenario: An existing repository on model/
- **WHEN** a Standard scaffold's `architecture/model/` is moved to `model/` and `check_setup.py` runs
- **THEN** it prints `architecture/model/schema.yaml:1: files: missing`, and setting `MODEL_DIR=model` points the model recipes at `model/schema.yaml`
