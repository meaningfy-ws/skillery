## MODIFIED Requirements

### Requirement: The quality folder's tool tests run locally and skip in CI
Tests of `quality/` that need Semgrep, ls-lint or checkmake SHALL run in the local `make validate`
when the tool is installed and SHALL skip with a message naming the missing tool otherwise;
skillery's CI SHALL install none of them. Skillery SHALL NOT run Semgrep, the import contracts or a
coverage gate on its own code (`own-code-gate` DEC-2).

#### Scenario: CI without Semgrep
- **WHEN** the CI job runs the test suite without Semgrep installed
- **THEN** the Semgrep rule tests are reported as skipped with "semgrep not on PATH", and the job is green

## ADDED Requirements

### Requirement: Skillery holds its own Python to the shipped checks
`make validate` SHALL run `make check-own-code`, which runs `ruff check`, `ruff format --check` and
strict `mypy` on `tools/`, `skills/` and `tests/`, then the integrity guard with `--settings`.
Skillery's CI SHALL run the same target without failing the job (ADR-0021).

#### Scenario: A new finding in a clean file
- **WHEN** a file outside the lists gains a comparison with a magic value
- **THEN** `make validate` fails, naming the file, the line and `PLR2004`

#### Scenario: An unformatted file
- **WHEN** a file in scope is not in the formatter's layout
- **THEN** `make validate` fails and prints `run make format`

#### Scenario: The gate in CI
- **WHEN** `make check-own-code` fails in the CI job
- **THEN** the step is red and the job is green

### Requirement: Skillery's settings are the scaffold's templates
The root `ruff.toml` and `mypy.ini` SHALL be the scaffold's rendered templates, differing only in
the keys that `own-code-gate` D-1 lists, and a test SHALL fail on any other difference. A file that
fails a rule SHALL be listed for that rule under its own path or module, never under a wildcard or
a folder, and every list key SHALL name a tracked file.

#### Scenario: A setting looser than the template
- **WHEN** the root `mypy.ini` sets `strict = False`
- **THEN** the settings test fails, naming the key

#### Scenario: A key for a file that is gone
- **WHEN** a listed file is deleted and its key stays
- **THEN** the list test fails, naming the key

### Requirement: A project's lint target checks the format
A scaffolded project's `make lint` SHALL run `ruff format --check` on the package and the tests
after `ruff check`, and on an unformatted file SHALL exit 1 and print `unformatted files: run make
format`. It SHALL NOT change a file.

#### Scenario: An unformatted file in a project
- **WHEN** a scaffolded project holds one unformatted Python file
- **THEN** `make lint` exits 1 and prints `unformatted files: run make format`

#### Scenario: A fresh project
- **WHEN** a project has just been scaffolded
- **THEN** `make lint` exits 0
