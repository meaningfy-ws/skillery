## ADDED Requirements

### Requirement: The catalogue repository keeps its own records
The catalogue repository SHALL keep its own architecture records in `architecture/`, in the scaffold's
layout and under the same checks. Its make targets SHALL run the scaffold's check scripts where they
are, in `skills/project-setup/assets/templates/quality/`, with the schema
`quality/architecture-records/records.yaml`, and the repository SHALL hold no second copy of either. A
record SHALL stay `draft` until a person on `architecture/readers.txt` has read it back.

#### Scenario: A driver cites a decision that does not exist
- **WHEN** a row of the catalogue's `drivers.csv` names `ADR-0099` and no decision has that id
- **THEN** `make check-records` exits 1 with one line naming the table, the row and the field

#### Scenario: What the gate runs
- **WHEN** `make validate` or the CI workflow `validate.yml` runs
- **THEN** `make check-records` and `make check-specs` run, and `make page-read`, the owner's own act,
  does not

#### Scenario: No copy of the check scripts
- **WHEN** a reader looks for the check scripts of the catalogue repository
- **THEN** there is no `scripts/quality/` folder, and the make targets name the scaffold's files

#### Scenario: A record that nobody has read
- **WHEN** delivery writes a row and no listed person has read it back
- **THEN** its `status` is `draft`

#### Scenario: A present record with a reader who is not listed
- **WHEN** a `present` row names a reader who is not on `architecture/readers.txt`
- **THEN** `make check-records` exits 1
