## MODIFIED Requirements

### Requirement: Lowering a profile level needs a decision
The guard SHALL read the settings at the merge base and in the tree, each with its defaults, and
SHALL report each registry row whose effective level falls, never a raised one. A settings file of
either generation that is added or deleted SHALL be compared like an edited one, by what the
settings give on each side. An override's own `decision` value SHALL lift its row (DEC-6).

#### Scenario: Tier lowered
- **WHEN** the tier changes from `critical` to `standard` with no decision
- **THEN** each row whose level falls is a finding and the guard exits 1

#### Scenario: Tier raised
- **WHEN** the tier changes from `standard` to `critical`
- **THEN** the guard reports no profile finding

#### Scenario: A settings file deleted
- **WHEN** a branch deletes a `skillery-conf.toml` that says `tier = "critical"`
- **THEN** each row whose level falls from Critical to Standard is a finding and the guard exits 1

#### Scenario: A settings file added
- **WHEN** a branch adds a `skillery-conf.toml` with `tier = "script"` to a repository that had none
- **THEN** each row whose level falls from Standard to Script is a finding and the guard exits 1

#### Scenario: The old files moved
- **WHEN** a branch replaces the two old files by the file that `skillery_conf.py move` wrote
- **THEN** the guard reports no profile finding

#### Scenario: A default repository moved
- **WHEN** a branch deletes the two old files of an engineered Standard repository with no override and adds no file
- **THEN** the guard reports no profile finding

#### Scenario: A first scaffold
- **WHEN** the merge base has no `scripts/quality/assurance-tiers.tsv`
- **THEN** the guard reports no profile finding
