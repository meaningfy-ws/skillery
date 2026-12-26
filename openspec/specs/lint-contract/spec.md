# lint-contract Specification

## Purpose

The contract every new Skillery lint check follows: one registry row citing a requirement and a level, a pass and a fail fixture tree, one deterministic JSON result, and a finding that names the file, the rule and the fix. The 52 legacy checks stay as they are and only shrink; probe coverage is the first check on the contract.

## Requirements

### Requirement: A contract check is registered with its requirement and level
Every check added after `lint-contract` SHALL be a row of `tools/repo_lint/registry.yaml` with `id`
(the function's snake_case name, unique across all checks), `function`, `requirement` and `level`.
The `requirement` SHALL be an id of `skills/guardrails/assets/requirements.yaml`; the `level` SHALL be
`blocking` or `advisory`, and an advisory row SHALL name an `owner` and a `due` date (`YYYY-MM-DD`).

#### Scenario: An advisory check past its date
- **WHEN** an advisory row's `due` is before the run date
- **THEN** the JSON marks the check `overdue: true` and the exit code is unchanged (DEC-8)

### Requirement: Rows that break the registry contract are reported
The checks `check_cites_requirement` (LI-2) and `check_declares_level` (LI-4) SHALL report a row
that breaks this, as blocking findings (DEC-5, DEC-10, DEC-11; design D-4).

#### Scenario: A row cites an unknown requirement
- **WHEN** a registry row has `requirement: SK-99` and the catalogue holds no `SK-99`
- **THEN** `check_cites_requirement` reports a blocking finding naming `tools/repo_lint/registry.yaml`

#### Scenario: An advisory row without a date
- **WHEN** a registry row has `level: advisory` and an `owner` but no `due`
- **THEN** `check_declares_level` reports a blocking finding naming the row's id

### Requirement: Every contract check is proven both ways by a fixture pair
Every registry row SHALL have `tests/lint_fixtures/<id>.yaml` holding a `pass` file tree and a `fail`
file tree with at least one `expect` entry (`file`, `message` text). The harness
`tests/test_lint_fixtures.py` SHALL run each row's function on both trees: the `pass` tree SHALL give no
finding, every `expect` entry SHALL be met by a finding with that file whose message contains that
text, and every finding SHALL carry a non-empty fix.

#### Scenario: A fail tree the check no longer catches
- **WHEN** a change to a check makes its `fail` tree give no finding for an `expect` entry
- **THEN** `make test` fails, naming the row and the unmet entry

### Requirement: A row without a readable fixture is reported
`check_has_fixture` (LI-3) SHALL report a row
without a readable fixture holding both trees (DEC-6; design D-5).

#### Scenario: A row without a fixture
- **WHEN** a registry row exists and `tests/lint_fixtures/<id>.yaml` does not
- **THEN** `check_has_fixture` reports a blocking finding naming the missing file

### Requirement: One run writes one deterministic JSON result
`python -m tools.repo_lint --json <path>` SHALL write one JSON object per run with `schema`
`repo-lint/1`, `ok`, and per check `id`, `requirement`, `level`, `legacy`, `owner`, `due`, `overdue`,
`status`, `findings` and `exempt`. Keys and findings SHALL be sorted and no timestamp written, so the
same tree on the same date gives byte-identical output.

#### Scenario: Two runs of the same tree
- **WHEN** the lint runs twice on an unchanged tree with `REPO_LINT_DATE` fixed and `socket.socket` raising
- **THEN** both runs succeed and the two JSON files are byte-identical

#### Scenario: An unwritable JSON path
- **WHEN** `--json` names a path that cannot be written
- **THEN** the lint prints one line on stderr and exits 1

### Requirement: Checks stay off the model, the network, git and the clock
No check SHALL call a model or the network,
and no contract check SHALL read git or the clock; `make lint` SHALL write `.gates/lint.json` (LI-1, LI-7; DEC-3; design D-3).

#### Scenario: A lint run with no network
- **WHEN** `make lint` runs with no model and no network available
- **THEN** no check calls either and `.gates/lint.json` is written

### Requirement: A finding names the file, the rule and the fix, and a skipped item is reported
Each finding of a contract check SHALL carry `file`, `line` (or null), `message` and a non-empty `fix`,
and its text line SHALL read `<id> [<requirement>]: <file>:<line>: <message> — fix: <fix>`. A check
that leaves an item unchecked SHALL report it under `exempt` with its file and reason. The exit code
SHALL be 1 if and only if a blocking finding exists; a check that raises SHALL give a blocking finding
`check crashed` and the run SHALL go on (DEC-7; design D-1, D-2).

#### Scenario: A check raises
- **WHEN** a registered check raises an exception
- **THEN** the run reports a blocking `check crashed` finding for it, runs the other checks and exits 1

#### Scenario: Only advisory findings
- **WHEN** the only findings come from advisory checks
- **THEN** they print in the advisory section and the exit code is 0

### Requirement: The legacy checks stay as they are and only shrink
The checks of `ALL_CHECKS` and `ADVISORY_CHECKS` SHALL be reported in the JSON with `legacy: true` and
`requirement: null`, and their text lines SHALL stay byte-identical to the output before
`lint-contract`. A test SHALL hold the 52 legacy names of 2026-12-15, and the legacy names SHALL be a
subset of them; a new check SHALL be a registry row, never a legacy entry (DEC-2; design D-7).

#### Scenario: A function added to ALL_CHECKS
- **WHEN** a change adds a new function to `ALL_CHECKS`
- **THEN** the ratchet test fails and names the function

#### Scenario: Legacy output after the runner
- **WHEN** `main` runs through the runner on the failing and the clean snapshot trees with an empty registry
- **THEN** its output equals the snapshots taken before the change

### Requirement: Probe coverage reports the procedures it exempts
`probe_coverage` SHALL be a blocking contract check citing `SK-2`. It SHALL report a missing or
unparseable `tests/trigger_probes.yaml`, a probe expecting an unknown skill, a probe expecting a
procedure, and a listed skill with no probe; it SHALL report each `procedure` skill under `exempt` with
the reason `procedure: typed, never listed` (F-8; DEC-9; design D-6).

#### Scenario: The catalogue today
- **WHEN** the lint runs on the catalogue, whose six procedures have no probe and whose listed skills all have one
- **THEN** `probe_coverage` passes and lists the six procedures as exempt

#### Scenario: A listed skill with no probe
- **WHEN** a listed skill has no probe in `tests/trigger_probes.yaml`
- **THEN** `probe_coverage` reports a blocking finding naming its `SKILL.md`, with the fix to add a probe

### Requirement: A legacy check stays importable from the lint module
A legacy check MAY live in any module of `tools/repo_lint/checks/`. Every name that
`tools.repo_lint.lint` offered before the move SHALL stay importable from it, and a test SHALL hold
those names (`own-code-repository-tools` DEC-4; design D-7).

#### Scenario: A legacy check moved to a module of checks
- **WHEN** a change moves a legacy check out of `tools/repo_lint/lint.py` and drops its name from that module
- **THEN** the name test fails and names the missing name

#### Scenario: A check module imported first
- **WHEN** a module of `tools/repo_lint/checks/` is imported in a fresh interpreter before `tools.repo_lint.lint`
- **THEN** the import succeeds
