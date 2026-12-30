# assurance-profile Specification

## Purpose

Each project has one assurance tier (Script, Standard or Critical), written in `skillery-conf.toml` when it is not the style's default; the scaffold turns it into the Makefile's blocking and advisory check lists, and a Script project has no spine.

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
`scaffold.sh` SHALL take `--assurance script|standard|critical`, whose default is the default tier of
the repository's development style (`standard` for `engineered`), and SHALL render the Makefile's
`CHECKS` from the registry's `make` rows enforced at that tier and `ADVISORY` from those advisory, in
registry row order. `make check-all` SHALL run `CHECKS` and fail on a failure, then run `ADVISORY`
and report a failure without failing.

#### Scenario: Without the flag the lists are the Standard column's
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

### Requirement: The profile file records the choice
For a product or library, the scaffold SHALL record in `skillery-conf.toml` a `tier` that differs
from the style's default and an `archetype` that is `library`, beside `[[override]]` tables holding
`check`, `level`, `reason` and `decision`. It SHALL install the registry and the style table under
`scripts/quality/` and name the tier in one line of `AGENTS.md`. Levels SHALL order
`off < advisory < enforced` and tiers `script < standard < critical`.

#### Scenario: One tier everywhere
- **WHEN** a library is scaffolded with `--assurance critical`
- **THEN** the settings say `archetype = "library"` and `tier = "critical"`, the Makefile holds Critical's lists, and `AGENTS.md` names the Critical tier

#### Scenario: An existing profile wins over a conflicting flag
- **WHEN** the target's settings say `tier = "script"` and the scaffold runs with `--assurance standard`
- **THEN** the scaffold exits 2 naming both tiers and writes nothing

#### Scenario: The default tier of a set-up repository wins too
- **WHEN** the target has the registry and no settings file, its `AGENTS.md` does not name `critical`, and the scaffold runs with `--assurance critical`
- **THEN** the scaffold exits 2 naming `standard` and `critical` and writes nothing

#### Scenario: doc-only and minimal get no profile
- **WHEN** a doc-only repository, or a `--minimal` one, is scaffolded without the flag
- **THEN** no `tier` is written, no registry is installed and `AGENTS.md` has no tier line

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

### Requirement: The profile check fails an unenforced profile
A scaffolded project SHALL have `scripts/quality/check_profile.py`, run by `make check-profile`, in
`CHECKS` at every tier. It SHALL exit 1, one line `file:line: what: reason` per finding, when an
enforced `make` row has no target in `CHECKS`, a listed config key is missing or below its floor, or
`AGENTS.md` names another tier than the settings give, or names none while the tier is not the
style's default. It SHALL exit 0 silent otherwise, and 2 when it cannot read its inputs.

#### Scenario: An enforced check removed from the gate list
- **WHEN** `check-architecture` is removed from `CHECKS` in a Standard project
- **THEN** `check_profile.py` exits 1 with one line naming `layers` and `check-architecture`

#### Scenario: Mutation in a Critical project
- **WHEN** a Critical project has no mutation target in `CHECKS`
- **THEN** `check_profile.py` gives no finding for the `tester` row

#### Scenario: A loosened and a tightened key
- **WHEN** `fail_under` in `.coveragerc` is 70, then 90, under Standard
- **THEN** the first exits 1 with one line naming the file and the key, the second exits 0

#### Scenario: A Critical repository loses its settings file
- **WHEN** `AGENTS.md` names the Critical tier and no settings file exists
- **THEN** `check_profile.py` exits 1 with one line saying that `AGENTS.md` names `critical` and the settings give `standard`

#### Scenario: No tier written and no style table
- **WHEN** the settings hold no `tier` and `scripts/quality/development-styles.tsv` is absent
- **THEN** `check_profile.py` exits 2 with one line naming that file and the scaffold re-run

### Requirement: The profile check refuses a lowering without a decision id
`check_profile.py` SHALL also exit 1, with one such line that names the accepted forms, when an override
lowers a level and its `decision` holds no decision id (`DEC-n`, `D-n` or `ADR-n`), by the pattern of
`check-integrity`.

#### Scenario: A level lowered with no real decision id
- **WHEN** an override lowers `layers` with `decision = "yes"`, then with `decision = "DEC-4"`
- **THEN** the first exits 1 with one line naming `layers` and the forms `DEC-n`, `D-n` and `ADR-n`, the second gives no finding for the override

### Requirement: The checker reads the profile check
The checker SHALL run `check_profile.py` once per check and take its lines as evidence for item 1
of `stage-check`; a finding SHALL make the item unmet.

#### Scenario: A stage that loosened `mypy.ini`
- **WHEN** the checker runs `check_profile.py` and it prints a line for `strict`
- **THEN** item 1 is unmet, with that line as evidence

### Requirement: The setup check reports setup drift and never gates
`make check-setup` SHALL compare the repository with `quality/setup-manifest.json` of the newest
release and print one line per drift: a missing standard file, a pin behind (`QUALITY_VERSION`,
`OPENSPEC_VERSION`, the `AGENTS.md` template version), a changed `scripts/quality/` copy, or a line
of `check_profile.py`. It SHALL exit 0 silent when current, 1 on drift, 2 when it cannot read, and
SHALL be in no `CHECKS` or `ADVISORY` list. `FAN=1` SHALL add fan figures and never change the exit.

#### Scenario: A repository scaffolded at an older release
- **WHEN** the manifest names a newer `QUALITY_VERSION`, a file the repository lacks and a changed script hash
- **THEN** the check exits 1 with exactly one line for each

#### Scenario: An OpenSpec check pin behind, and one ahead
- **WHEN** the project's `OPENSPEC_VERSION` is older than the manifest's, then newer
- **THEN** the first run prints one line naming both versions and exits 1, the second prints none

#### Scenario: A current repository
- **WHEN** the repository matches the manifest and the profile check is clean
- **THEN** the check exits 0 and prints nothing

#### Scenario: No network
- **WHEN** the manifest cannot be downloaded
- **THEN** the check exits 2 with one line

### Requirement: The setup check reports a missing conduct address
`make check-setup` SHALL also count as drift, with one line each, every line of `CODE_OF_CONDUCT.md`
that still holds the scaffold's marker `CONDUCT-CONTACT-NOT-SET`.

#### Scenario: A code of conduct without a report address
- **WHEN** a repository scaffolded without `--conduct-contact` still holds the marker in `CODE_OF_CONDUCT.md`
- **THEN** the check exits 1 with one line that names the file, the line number and the marker to replace

### Requirement: The gap rubric is data
The skill SHALL keep the gap-assessment rubric in `assets/setup-rubric.tsv`, sixteen dimensions,
type strictness, contracts in code and test integrity among them, each with how it is decided.
`project-setup` SHALL point to it and not restate the dimensions. `RUBRIC=1` SHALL print one line
per dimension.

#### Scenario: Rating an existing repository
- **WHEN** a person runs `make check-setup RUBRIC=1`
- **THEN** sixteen rubric lines are printed, the three profile dimensions with their level and findings

### Requirement: The model check has a tier row
`tiers.tsv` SHALL hold a `make` row `model` for `check-models`: off at Script, enforced at Standard and
Critical.

#### Scenario: Two scaffolds
- **WHEN** one project is scaffolded at the Script tier and another at the Standard tier
- **THEN** `check-models` is in neither `CHECKS` nor `ADVISORY` of the first, and in `CHECKS` of the second
