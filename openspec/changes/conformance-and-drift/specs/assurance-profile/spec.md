## ADDED Requirements

### Requirement: The profile check fails an unenforced profile
A scaffolded project SHALL have `scripts/quality/check_profile.py`, run by `make check-profile`, a
target in `CHECKS` at every tier through the registry row `profile`. It SHALL exit 1, with one line
`file:line: what: reason` per finding, when a `make` row whose effective level is `enforced` has no
target in `CHECKS`, or when a config key listed in `assets/limits.tsv` for an enforced concept is
missing or looser than its floor. It SHALL exit 0 and print nothing otherwise, and exit 2 with one
line when it cannot read the profile, the registry, the limits or the `Makefile`. A row enforced by
`tester` or `method`, and an advisory or off concept, SHALL never give a finding.

#### Scenario: An enforced check removed from the gate list
- **WHEN** `check-architecture` is removed from `CHECKS` in a Standard project
- **THEN** `check_profile.py` exits 1 with one line naming `layers` and `check-architecture`

#### Scenario: Mutation in a Critical project
- **WHEN** a Critical project has no mutation target in `CHECKS`
- **THEN** `check_profile.py` gives no finding for the `tester` row

#### Scenario: A loosened and a tightened key
- **WHEN** `fail_under` in `.coveragerc` is 70, then 90, under Standard
- **THEN** the first exits 1 with one line naming the file and the key, the second exits 0

### Requirement: The checker reads the profile check
The checker SHALL run `check_profile.py` once per check and take its lines as evidence for item 1
of `stage-check`; a finding SHALL make the item unmet.

#### Scenario: A stage that loosened `mypy.ini`
- **WHEN** the checker runs `check_profile.py` and it prints a line for `strict`
- **THEN** item 1 is unmet, with that line as evidence

### Requirement: The setup check reports setup drift and never gates
`make check-setup` SHALL compare the repository with `quality/setup-manifest.json` of the newest
release and print one line per missing standard file, per pin behind (`QUALITY_VERSION`, the
OpenSpec check pin `OPENSPEC_VERSION`, the `AGENTS.md` template version, a `scripts/quality/` copy whose hash differs) and per line of
`check_profile.py`. It SHALL exit 0 silent on a current repository, 1 on drift, 2 when it cannot
download or read. It SHALL be in no `CHECKS` or `ADVISORY` list. `FAN=1` SHALL add fan-in and
fan-out per direct subpackage and never change the exit code.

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

### Requirement: The gap rubric is data
The skill SHALL keep the gap-assessment rubric in `assets/setup-rubric.tsv`, sixteen dimensions,
type strictness, contracts in code and test integrity among them, each with how it is decided.
`project-setup` SHALL point to it and not restate the dimensions. `RUBRIC=1` SHALL print one line
per dimension.

#### Scenario: Rating an existing repository
- **WHEN** a person runs `make check-setup RUBRIC=1`
- **THEN** sixteen rubric lines are printed, the three profile dimensions with their level and findings
