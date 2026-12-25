## ADDED Requirements

### Requirement: The settings part runs alone
`check_test_integrity.py --settings [BASE]` SHALL compare only the paths named `ruff.toml` or
`mypy.ini`, SHALL print no suppression count, and SHALL keep the exit codes 0, 1 and 2. Without the
option the guard SHALL behave as before.

#### Scenario: A removed test beside a changed setting
- **WHEN** a change deletes a test function and changes `ruff.toml`, and the guard runs with `--settings`
- **THEN** it prints the `ruff.toml` finding only
