## MODIFIED Requirements

### Requirement: The quality folder's tool tests run locally and skip in CI
Tests of `quality/` that need Semgrep, ls-lint or checkmake SHALL run in the local `make validate`
when the tool is installed and SHALL skip with a message naming the missing tool otherwise;
skillery's CI SHALL install none of them. Skillery SHALL NOT run Semgrep, the import contracts or a
coverage gate on its own code, and SHALL run mypy on `tools/` only (`own-code-repository-tools`
DEC-8).

#### Scenario: CI without Semgrep
- **WHEN** the CI job runs the test suite without Semgrep installed
- **THEN** the Semgrep rule tests are reported as skipped with "semgrep not on PATH", and the job is green

## ADDED Requirements

### Requirement: Skillery type-checks its repository tools
`make check-own-code` SHALL run strict mypy on `tools/`, with the settings of the root `mypy.ini`,
and SHALL NOT type-check `tests/` or `skills/`. A module that fails SHALL be listed in a section of
its own that names the error codes it fails, never under a wildcard, and a test SHALL fail when a
section names no tracked file. mypy and its stub packages SHALL be pinned in
`requirements-quality.txt` only.

#### Scenario: A type error in a module outside the list
- **WHEN** a module of `tools/` with no section gains a function without annotations
- **THEN** `make validate` fails, naming the file, the line and `no-untyped-def`

#### Scenario: A listed module gains an error of another code
- **WHEN** a module listed for `type-arg` gains a function without annotations
- **THEN** `make validate` fails, naming `no-untyped-def`

#### Scenario: A section for a module that is gone
- **WHEN** a listed module is deleted and its section stays
- **THEN** the settings test fails, naming the section

#### Scenario: A test file with a type error
- **WHEN** a file under `tests/` holds a type error
- **THEN** the type check does not report it
