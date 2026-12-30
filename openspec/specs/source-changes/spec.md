# source-changes Specification

## Purpose

The architecture source (records, model, use cases) changes only through a change: the guard reports every edit of it since the merge base, and archive and the fit check keep the living specs true to it.

## Requirements

### Requirement: The guard watches the source
`check_test_integrity.py` SHALL report every file added, changed or deleted under `architecture/`,
the model and the use cases included, and every such change of a file that the `file` cell of a row
present at the merge base names, in any records table and wherever the file lives, since the merge base
as `source changed`; a cell starting with `https://` SHALL name no file.

#### Scenario: A record edited outside any change
- **WHEN** a branch changes a row of `architecture/modules/architecture/examples/drivers.csv` and no
  decision line names that path
- **THEN** the guard prints `architecture/modules/architecture/examples/drivers.csv:<line>: source
  changed: no decision line names this path` and exits 1

#### Scenario: A model edit
- **WHEN** a branch changes `architecture/model/schema.yaml` and no decision line names it
- **THEN** the guard reports `source changed` for it and exits 1

#### Scenario: A contract file outside the architecture folder
- **WHEN** present CT-1 names `contracts/request-api.yaml`, a branch edits or deletes that file, and no
  decision line names it
- **THEN** the guard reports `source changed` for it and exits 1

#### Scenario: A file no present row names
- **WHEN** a branch edits `contracts/new-api.yaml`, which only a planned row names, and the `file` cell
  of present CT-2 is `https://example.org/api.yaml`
- **THEN** the guard reports nothing for that file and nothing for CT-2's address

### Requirement: Only the branch's own decision line lifts a source change
Only a decision line of the branch's own naming the reported file SHALL lift the `source changed`
finding on that file: one in a commit message since the merge base, one added since then to an open change's `design.md` or decisions log, or one in
either file of a change archived since then. A row's `realised_by` SHALL lift nothing (DEC-2).

#### Scenario: The same edit inside a change
- **WHEN** the branch adds an open change whose `design.md` holds `D-2 architecture/modules/architecture/examples/drivers.csv`
- **THEN** the guard prints the finding `lifted by D-2` and exits 0

#### Scenario: Another change's line
- **WHEN** that line was already on the base, and the branch leaves that `design.md` as it is or adds
  an unrelated line to it
- **THEN** the finding is not lifted and the guard exits 1

### Requirement: A present record is never rewritten
The guard SHALL report `present record rewritten: <id>` when a present row of a records table
changes in a meaning cell (any column but `status`, `realised_by`, `read_by`, `read_on`) or is no
longer present while a row of its id remains, when a present `decisions.csv` row is removed, or when
the prose file a present ADR's `file` cell names changes; only a decision line holding the path, the
id as a whole token and `wording only`, whose decision id is not the record's own, SHALL lift it.

#### Scenario Outline: A row in the base and in the tree
- **WHEN** `drivers.csv` holds the rows `<base>` of DR-3 at the merge base and `<tree>` on the branch,
  each planned row realised by `add-cache`, which is `<add-cache>`
- **THEN** besides `source changed` the guard reports `<findings>` for DR-3 (`rewritten`: `present
  record rewritten`; `void`: `read-back void`)

  A row reads `status text date`: `old`, `new` and `other` are texts, `d1` is 2026-12-21, `d2` is
  2026-12-30, `bad` is 2026-13-40, `-` is empty; `+` joins two rows; `none` is no row.

  | base | tree | add-cache | findings |
  |---|---|---|---|
  | present old d1 | present old d1 | open | none |
  | present old d1 | present old d2 | open | none |
  | present old d1 | present other d1 | open | rewritten, void |
  | present old d1 | present other d2 | open | rewritten |
  | present old d1 | draft old d1 | open | rewritten |
  | present old d1 | planned other d1 | open | rewritten, void |
  | present old d1 | draft other - | open | rewritten |
  | present old d1 | none | open | none |
  | present old d1 | present old d1 + planned new d1 | open | none |
  | present old d1 | present new d1 | archived | rewritten, void |
  | present old d1 + planned new d1 | present old d1 + planned new d1 | archived | none |
  | present old d1 + planned new d1 | present new d1 | archived | none |
  | present old d1 + planned new d1 | present new d1 | open | rewritten |
  | present old d1 + planned new d1 | present other d1 | archived | rewritten, void |
  | present old d1 + planned new d1 | planned new d1 | open | rewritten |
  | present old d1 + planned new d1 | present old d1 + planned other d1 | open | void |
  | present old d1 + planned new d1 | present old d1 | open | none |
  | none | planned new d1 | open | none |
  | none | present new d1 | open | none |
  | planned new d1 | planned other d1 | open | void |
  | planned new d1 | planned other bad | open | void |
  | planned new d1 | planned other d2 | open | none |
  | planned new d1 | draft other d1 | open | void |
  | planned new d1 | draft other - | open | none |
  | planned new d1 | present new d1 | archived | none |
  | planned new d1 | present new d1 | open | none |
  | planned new d1 | present other d1 | open | void |
  | planned new d1 | present other d2 | open | none |
  | planned new d1 | none | open | none |
  | draft old - | draft other - | open | none |
  | draft old - | planned new d1 | open | none |
  | draft old d1 | planned new d1 | open | void |
  | draft old d1 | planned old d1 | open | none |

#### Scenario: A longer id
- **WHEN** a branch rewrites present DR-3 and a line reads `D-4 <that path>: DR-30 wording only`
- **THEN** `present record rewritten: DR-3` is not lifted and the guard exits 1

#### Scenario: An unrelated edit beside a forgotten archive step
- **WHEN** `add-cache` is archived, its planned DR-3 still stands beside the present one, and a branch
  adds DR-9 under a line `D-4 <that path>`
- **THEN** the guard reports only `source changed`, lifted, and exits 0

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
- **WHEN** a branch adds ADR-0002, planned, whose `supersedes` cell names present ADR-0001, and leaves ADR-0001 untouched
- **THEN** the guard reports only `source changed` on `decisions.csv`, which a decision line lifts

### Requirement: An unlifted rewritten record prints its reason
Without a decision line that lifts the `present record rewritten` finding, the guard SHALL print the
reason `plan a row beside it, or name this path, <id> and "wording
only" in one decision line`. A present row that equals the base's planned row of its id, realised
by an archived change, SHALL give no such finding (DEC-3).

#### Scenario: A late archive step
- **WHEN** `add-cache` was archived before the branch began, without its archive step, and the branch
  runs the step for DR-3
- **THEN** the guard reports no `present record rewritten: DR-3`

### Requirement: A read-back is void when its text changes
The guard SHALL report `read-back void: <id>`, with the reason `read it again and set a later read_on;
a draft may empty it`, for a row whose meaning cells are not those that were read and whose `read_on`
is not later than the last reading, per the outline "A row in the base and in the tree"; a row never
read before, its base `read_on` empty, SHALL give none; no decision line SHALL lift it (DEC-14).

#### Scenario: A text changed after the reading
- **WHEN** a branch changes the title of planned DR-2 and keeps its `read_on`
- **THEN** the guard reports `read-back void: DR-2: read it again and set a later read_on; a draft may
  empty it` and exits 1, whatever decision line names the path

#### Scenario: Read back again
- **WHEN** the same branch also sets a later `read_on` on DR-2
- **THEN** no `read-back void` finding is reported

### Requirement: A change to the readers list is named
The guard SHALL report `readers changed` when the readers list, `architecture/readers.txt`, changes,
lifted only by a decision line holding its path and, outside the path, the word `readers`; without one
it SHALL print the reason `no decision line names this path and "readers"` (DEC-14).

#### Scenario: A reader added
- **WHEN** a branch adds a name to the readers list and a line reads `D-4 architecture/readers.txt`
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
`make records-flip CHANGE=<id>`. It SHALL read every `*.csv` file directly in the tables folder and hold
no list of tables.

#### Scenario: A table another change added
- **WHEN** `add-cache` is archived and `nodes.csv`, a table no script names, holds DN-2 planned by it
- **THEN** the step prints `nodes.csv: DN-2: planned -> present`

#### Scenario: A table that cannot be read
- **WHEN** one table holds a byte that is not UTF-8
- **THEN** the step prints `<path>: cannot parse`, writes no table and exits 2

### Requirement: The archive step flips each planned row of the change
For each row planned with `realised_by` equal to the change id the archive step SHALL replace the present row of
the same id by that row with status present, or, with no present row of that id, set its status to
present; it SHALL leave every other row's bytes unchanged, keep `realised_by`, run no command read
from a cell, print one line per row, and refuse a change that is not archived or a table with a
repeated id (DEC-5).

#### Scenario: Flip after archive
- **WHEN** `add-cache` is archived and `drivers.csv` holds present DR-3, DR-3 and DR-8 planned by
  `add-cache`, and DR-2 planned by another change
- **THEN** the step prints `drivers.csv: DR-3: planned -> present, replaces present` and
  `drivers.csv: DR-8: planned -> present`, one DR-3 remains, present, and DR-2 and every other row
  are byte-identical

#### Scenario: A second run
- **WHEN** the step runs again for `add-cache`
- **THEN** it prints nothing, changes nothing and exits 0

#### Scenario: The last line goes
- **WHEN** a table without a final line terminator ends in the planned row that replaces a present one
- **THEN** that line goes and every other row keeps its bytes, its terminator included

#### Scenario: A change still open
- **WHEN** the step runs for a change whose folder is not under `openspec/changes/archive/`
- **THEN** it prints `records-flip: add-cache is not archived`, changes nothing and exits 2

### Requirement: A planned row names an open change
`check_records.py` SHALL take the changes folder as an optional third argument, which `make
check-records` passes, and SHALL fail a planned row whose `realised_by` names no folder under it
other than `archive`; without the argument it SHALL skip this rule (DEC-8).

#### Scenario: A cut or forgotten change
- **WHEN** DR-5 is planned with `realised_by` `old-idea` and no `openspec/changes/old-idea/` exists
- **THEN** the check prints `drivers.csv: DR-5: realised_by: names no open change` and exits 1

#### Scenario: No changes folder given
- **WHEN** the check runs on `tests/fixtures/sample-project/architecture` with the schema and no third argument
- **THEN** it prints nothing and exits 0

### Requirement: A development change keeps to its kind
`check_fit.py [BASE [CHANGE]]`, run by `make check-fit`, SHALL take the change from `CHANGE` or from
the branch `feature/<id>`. In an open change whose kind is development, any path that the next
two requirements do not fail SHALL pass.

#### Scenario Outline: The fit of a change
- **WHEN** change `<id>` of kind `<kind>` and appetite `<appetite>` changes `<file>` with `<declaration>`
- **THEN** the check exits `<exit>` and prints `<line>` (`examples/` and `pages/` are under `architecture/modules/architecture/`)

  | id | kind | appetite | file | declaration | exit | line |
  |---|---|---|---|---|---|---|
  | add-cache | development | SMALL | `examples/components.csv` | none | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `architecture/model/customer.yaml` | none | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `architecture/model/customer.yaml` | "`customer.yaml`: ride-along, optional `nickname` slot" | 0 | nothing |
  | add-cache | development | MEDIUM | `architecture/model/customer.yaml` | the same ride-along | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `architecture/model/customer.yaml` | "`customer.yaml`: required slot, not a ride-along" | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `architecture/model/schema.yaml` | "`schema.yaml`: ride-along, optional `nickname` slot of `Customer`" | 0 | nothing |
  | add-cache | development | SMALL | `architecture/model/schema.yaml` | "`customer` schema: optional `nickname` slot, ride-along" | 1 | needs a modelling shape |
  | add-cache | development | SMALL | `architecture/model/generated/neo4j/constraints.cypher` | none | 0 | nothing |
  | add-cache | development | SMALL | `architecture/readers.txt` | "`architecture/readers.txt`: ride-along" | 0 | nothing |
  | add-cache | development | SMALL | `examples/components.csv` | "`architecture/modules/architecture/examples/components.csv`: ride-along" | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `examples/risks.csv` | none | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `examples/nodes.csv` | none | 1 | needs an architecture shape |
  | add-cache | development | SMALL | `architecture/use-cases/order/spec.md` | none | 0 | nothing |
  | add-cache | development | SMALL | `examples/use-cases.csv` | none | 0 | nothing |
  | add-cache | development | SMALL | `pages/decisions/adr-0001-record-architecture-decisions.adoc` | its full path, then ": ride-along" | 1 | needs an architecture shape |
  | shape-api | general | SMALL | `examples/components.csv` | none | 0 | nothing |

#### Scenario: No open change
- **WHEN** the branch is `main` and no `CHANGE` is given
- **THEN** the check prints nothing and exits 0

### Requirement: A development change fails architecture files
In an open change whose kind is development `check_fit.py` SHALL fail each file changed under
`architecture/` other than `use-cases.csv`, the use case files and the model, naming an architecture
shape, unless the appetite is TINY or SMALL and a line under What Changes starts with
`` `<file>`: ride-along ``, `<file>` being the full path or the path below `architecture/model/`; a
ride-along line never exempts a record table or a page.

#### Scenario: A record table in a development change
- **WHEN** a development change changes `examples/components.csv` and declares no ride-along
- **THEN** the check fails it, naming an architecture shape

### Requirement: A development change also fails model files
In an open change whose kind is development `check_fit.py` SHALL also fail each file changed under
`architecture/model/` other than its `generated/` folder, naming a modelling shape, unless the
appetite is TINY or SMALL and a line under What Changes starts with `` `<file>`: ride-along ``,
`<file>` being the full path or the path below `architecture/model/`; a ride-along line never
exempts a record table or a page.

#### Scenario: A model file in a development change
- **WHEN** a development change changes `architecture/model/customer.yaml` and declares no ride-along
- **THEN** the check fails it, naming a modelling shape

### Requirement: The fit check refuses a kind it cannot read
A kind that is missing or none of architecture, modelling, development and general SHALL make
`check_fit.py` exit 2, a comment never being read as a kind; for a readable kind with no failed file,
`check_fit.py` SHALL print nothing and exit 0 (DEC-6).

#### Scenario: A kind that cannot be read
- **WHEN** `## Kind` holds a comment over two lines and then `development`, and in a second case `developmnt`
- **THEN** the first is read as development, and the second prints `check-fit: add-cache: no known kind
  in proposal.md` and exits 2

### Requirement: The fit check is advisory at Standard
`tiers.tsv` SHALL hold the row `fit make check-fit off advisory enforced` (DEC-7), and
`Makefile.tmpl` SHALL define `check-fit` and `records-flip`.

#### Scenario: Levels by tier
- **WHEN** projects are scaffolded at the Script, Standard and Critical tiers
- **THEN** `check-fit` is absent from the first's gates, in `ADVISORY` of the second and in `CHECKS` of the third

### Requirement: Stewardship covers the whole source
`spec-stewardship` SHALL state that where a project keeps `architecture/`, its records, use cases
and model are truth it cares for, that the archive step runs after `openspec
archive`, and SHALL cite `living-specification` for the rule of change.

#### Scenario: An archive in a project with records
- **WHEN** a lead archives a change per `spec-stewardship` in a project with `architecture/`
- **THEN** the procedure runs `make records-flip CHANGE=<id>` after `openspec archive` and before `make
  fix-spec-links`; where the project keeps use cases, after `make specs-absorb` and the grooming of
  its result and before `make specs-project`, in place of making planned rows present by hand

#### Scenario: A documentation-only project
- **WHEN** `scaffold.sh` scaffolds a documentation-only project
- **THEN** `scripts/quality/flip_records.py` exists beside `openspec/`, and `check_fit.py` does not

### Requirement: An archive does not bring back an older wording
Before an archive, `spec-stewardship` SHALL run `check-stale-wording.py <id>` of `epic-delivery`. Where
the delta lacks words its living requirement gained since the change was written, or keeps a passage it
lost, read from the Git history, the script SHALL name the requirement, say what to do and exit 1. The
change SHALL NOT be archived until the delta is updated or a person who saw both wordings confirms it.

#### Scenario: Two changes modify one requirement
- **WHEN** the first change is archived, and the second still holds the wording from before it
- **THEN** the script names the requirement and exits 1, and the second change is not archived

#### Scenario: The second change was updated
- **WHEN** the delta of the second change holds the new wording and its own edit
- **THEN** the script prints nothing and exits 0

#### Scenario: The history does not say when the change was written
- **WHEN** the change has no `created` date and may have been squashed
- **THEN** the script counts every earlier wording of the requirement

### Requirement: living-specification states how a present row changes
`living-specification` SHALL state that a change never edits a present row but adds a planned row of
the same id, that it names each source file it edits, a file a present row names included, and each
its archive touches, in a decision line of its `design.md`, and that a planned row replaces or becomes
the present row when the change it names is archived; and SHALL give the ride-along line in the form
`check-fit` reads (DEC-6, DEC-10).

#### Scenario: The rule of change is looked up
- **WHEN** a contributor reads `living-specification`
- **THEN** it says a change adds a planned row of the same id instead of editing a present row, and gives
  the ride-along line in the form `check-fit` reads

### Requirement: The model lives in architecture/model/
The scaffold SHALL put the model in `architecture/model/`, `Makefile.tmpl` SHALL define `MODEL_DIR`
(default `architecture/model`) and the `generate-models` recipe, wherever it is kept, SHALL read
the schema from it, no skill text or workflow gate SHALL name a root `model/` as the project's model
folder, and `check-setup` SHALL report a repository whose model is not there (DEC-9).

#### Scenario: A product scaffold
- **WHEN** `scaffold.sh` scaffolds a product at the Standard or Critical tier
- **THEN** `architecture/model/schema.yaml` exists and a root `model/` does not

#### Scenario: An existing repository on model/
- **WHEN** a Standard scaffold's `architecture/model/` is moved to `model/` and `check_setup.py` runs
- **THEN** it prints `architecture/model/.gitkeep:1: files: missing` and `architecture/model/schema.yaml:1: files: missing`, and setting `MODEL_DIR=model` points the `generate-models` recipe at `model/schema.yaml`
