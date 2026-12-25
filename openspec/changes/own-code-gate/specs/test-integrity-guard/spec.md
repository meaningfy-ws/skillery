## ADDED Requirements

### Requirement: The guard reads the per-file lists entry by entry
In a file named `ruff.toml` or `mypy.ini` the guard SHALL compare the per-file lists entry by entry.
The lists are the tables `[lint.per-file-ignores]` and `[lint.extend-per-file-ignores]`, and every
`[mypy-<names>]` section. A Ruff entry is a key and one rule code; a mypy entry is one module of the
section and one `option = value`, with `disable_error_code` split per code. The key of an entry is
the Ruff key or the module.

#### Scenario: Two codes added under one key
- **WHEN** `[mypy-pkg.legacy]` gains two codes in `disable_error_code`
- **THEN** the guard prints one `list entry added: pkg.legacy` line

### Requirement: An added list entry is lifted by its key
An added entry SHALL be one finding per key, printed as `<settings file>:<line>: list entry added:
<key>`. It SHALL be lifted only by a decision line that holds the key, whether or not the line holds
the settings file's path: the one exception to "A decision line lifts a finding on its path only".

#### Scenario: A line naming only the settings file
- **WHEN** `ruff.toml` gains the key `pkg/legacy.py` and the only decision line is `D-2 ruff.toml`
- **THEN** the guard prints `ruff.toml:<line>: list entry added: pkg/legacy.py: ...` and exits 1

#### Scenario: A line naming the added file
- **WHEN** `ruff.toml` gains the key `pkg/legacy.py` and a decision line holds `D-2` and `pkg/legacy.py`
- **THEN** the finding prints `lifted by D-2` and the guard exits 0

### Requirement: A removed list entry is no finding
A removed Ruff entry SHALL be no finding. A removed mypy entry SHALL be no finding when it relaxed
the check: a `disable_error_code` code, or an option starting `disallow_` or `warn_` set to `False`.

#### Scenario: A cleaned file leaves the list
- **WHEN** a change removes the key `pkg/legacy.py` from `[lint.per-file-ignores]` and holds no decision line
- **THEN** the guard prints no finding line and exits 0

### Requirement: The rest of a settings file is guarded as before
Any difference outside the lists, a removed mypy entry that did not relax the check, a settings file
absent at the merge base and one that cannot be parsed SHALL each be one `gate config changed`
finding, lifted by a line naming the settings file. `pyproject.toml`, `setup.cfg` and `tox.ini`
SHALL keep the rule they have.

#### Scenario: A setting outside the lists
- **WHEN** `mypy.ini` changes `strict = True` to `strict = False`
- **THEN** the guard prints `gate config changed` and a line naming `mypy.ini` lifts it

#### Scenario: A removed entry that tightened
- **WHEN** a change removes `disallow_untyped_defs = True` from `[mypy-pkg.core]`
- **THEN** the guard prints `gate config changed`

#### Scenario: A new settings file
- **WHEN** a change adds a `ruff.toml` that holds twenty keys and the base has none
- **THEN** the guard prints one `gate config changed` line for it

### Requirement: The settings part runs alone
`check_test_integrity.py --settings [BASE]` SHALL compare only the paths named `ruff.toml` or
`mypy.ini`, SHALL print no suppression count, and SHALL keep the exit codes 0, 1 and 2. Without the
option the guard SHALL behave as before.

#### Scenario: A removed test beside a changed setting
- **WHEN** a change deletes a test function and changes `mypy.ini`, and the guard runs with `--settings`
- **THEN** it prints the `mypy.ini` finding only
