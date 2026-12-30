## MODIFIED Requirements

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
