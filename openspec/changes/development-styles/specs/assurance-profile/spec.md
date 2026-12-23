## MODIFIED Requirements

### Requirement: The scaffold renders the gate lists from the tier
`scaffold.sh` SHALL take `--assurance script|standard|critical`, whose default is the default tier of
the repository's development style (`standard` for `engineered`), and SHALL render the Makefile's
`CHECKS` from the registry's `make` rows enforced at that tier and `ADVISORY` from those advisory, in
registry row order. `make check-all` SHALL run `CHECKS` and fail on a failure, then run `ADVISORY`
and report a failure without failing.

#### Scenario: Without the flags the lists are the Standard column's
- **WHEN** a product is scaffolded without `--assurance` and without `--style`
- **THEN** `CHECKS` and `ADVISORY` are the registry's `make` rows at enforced and at advisory in the Standard column, in row order

#### Scenario: A lighter style gives its default tier
- **WHEN** a product is scaffolded with `--style prototype-first` and no `--assurance`
- **THEN** the profile's tier is `script` and the lists are the Script column's

#### Scenario: Script blocks only the cheap checks
- **WHEN** a product is scaffolded with `--assurance script` and the registry this change ships
- **THEN** `CHECKS` is `lint typecheck check-bindings` and `ADVISORY` is `check-semgrep test`

#### Scenario: An advisory failure does not block
- **WHEN** every check in `CHECKS` passes and one in `ADVISORY` fails
- **THEN** `make check-all` prints one warning naming the advisory checks and exits 0

#### Scenario: A row added later joins its list
- **WHEN** a registry row `check-integrity` enforced at Standard is added and a Standard project is scaffolded
- **THEN** `CHECKS` ends with `check-integrity` and `scaffold.sh` is unchanged
