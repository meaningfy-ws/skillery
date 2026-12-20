# assurance-profile Specification

## Purpose

Each project declares one assurance tier (Script, Standard or Critical) in `quality-profile.toml`; the scaffold turns it into the Makefile's blocking and advisory check lists, and a Script project has no spine.

## Requirements

### Requirement: One registry decides which check each tier enforces
The skill `assurance-profile` SHALL keep one data file, `assets/tiers.tsv`, with one row per concept:
its id, its enforcer (`make`, `tester` or `method`), its make target when the enforcer is `make`,
and its level (`off`, `advisory` or `enforced`) in the tiers Script, Standard and Critical. A row's
level MUST NOT fall from Script to Standard to Critical, and a row MUST have a target exactly when
its enforcer is `make`. No other file SHALL restate the levels.

#### Scenario: A tester-enforced concept never reaches a gate list
- **WHEN** the mutation row is read for the Critical tier
- **THEN** its level is `enforced`, its enforcer is `tester`, and no Makefile list names it

#### Scenario: A malformed row stops the scaffold
- **WHEN** a registry line has six fields
- **THEN** the scaffold exits 1 with one line naming the file, the line number and the field, and writes nothing

### Requirement: The scaffold renders the gate lists from the tier
`scaffold.sh` SHALL take `--assurance script|standard|critical`, default `standard`, and SHALL render
the Makefile's `CHECKS` from the registry's `make` rows enforced at that tier and `ADVISORY` from
those advisory, in registry row order. `make check-all` SHALL run `CHECKS` and fail on a failure, then
run `ADVISORY` and report a failure without failing.

#### Scenario: Without the flag the lists are the Standard column's
- **WHEN** a product is scaffolded without `--assurance`
- **THEN** `CHECKS` and `ADVISORY` are the registry's `make` rows at enforced and at advisory in the Standard column, in row order

#### Scenario: Script blocks only the cheap checks
- **WHEN** a product is scaffolded with `--assurance script` and the registry this change ships
- **THEN** `CHECKS` is `lint typecheck check-bindings` and `ADVISORY` is `check-semgrep test`

#### Scenario: An advisory failure does not block
- **WHEN** every check in `CHECKS` passes and one in `ADVISORY` fails
- **THEN** `make check-all` prints one warning naming the advisory checks and exits 0

#### Scenario: A row added later joins its list
- **WHEN** a registry row `check-integrity` enforced at Standard is added and a Standard project is scaffolded
- **THEN** `CHECKS` ends with `check-integrity` and `scaffold.sh` is unchanged

### Requirement: The profile file records the choice
For a product or library, the scaffold SHALL write `quality-profile.toml` with `archetype`, `tier`
and room for `[[override]]` tables holding `check`, `level`, `reason` and `decision`; it SHALL
install the registry as `scripts/quality/assurance-tiers.tsv` and name the tier in one line of
`AGENTS.md`. Levels SHALL order `off < advisory < enforced` and tiers `script < standard < critical`.

#### Scenario: One tier everywhere
- **WHEN** a library is scaffolded with `--assurance critical`
- **THEN** `quality-profile.toml` says `archetype = "library"` and `tier = "critical"`, the Makefile holds Critical's lists, and `AGENTS.md` names the Critical tier

#### Scenario: An existing profile wins over a conflicting flag
- **WHEN** the target holds a profile with `tier = "script"` and the scaffold runs with `--assurance standard`
- **THEN** the scaffold exits 2 naming both tiers and writes nothing

#### Scenario: doc-only and minimal get no profile
- **WHEN** a doc-only repository, or a `--minimal` one, is scaffolded without the flag
- **THEN** no `quality-profile.toml` is written and `AGENTS.md` has no tier line

### Requirement: The Script skeleton is light
With `--assurance script` the scaffold SHALL write no `openspec/`, `.importlinter`, layer folders,
`model/`, test-tier folders, `MEMORY.md` or CI workflow, SHALL write one `tests/test_smoke.py`, and
SHALL refuse `--ui-tool`, `--test-queue`, `--neo4j` and `--deployable` with exit 2.

#### Scenario: Script has no spine and no test tiers
- **WHEN** a product is scaffolded with `--assurance script`
- **THEN** neither `openspec/` nor `tests/unit/` exists, `tests/test_smoke.py` exists, and `AGENTS.md` mentions neither `openspec/` nor `.importlinter`

#### Scenario: Script refuses what needs a heavier tier
- **WHEN** a product is scaffolded with `--assurance script` and any one of `--ui-tool playwright`, `--test-queue`, `--neo4j` or `--deployable`
- **THEN** the scaffold exits 2 with one line naming that flag and writes nothing

#### Scenario: Each tier's skeleton passes its own gate
- **WHEN** a product is scaffolded at each tier and `make install && make check-all` runs on it
- **THEN** `make check-all` exits 0 at every tier
