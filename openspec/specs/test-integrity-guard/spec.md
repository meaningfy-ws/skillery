# test-integrity-guard Specification

## Purpose

The test-integrity check (`check_test_integrity.py`, run by `make check-all` for Standard and Critical projects): it fails a change that removes or weakens tests, skips, scenarios, contract decorators, gate configuration or the profile level, unless a decision line in the change's decisions log lifts the finding.

## Requirements

### Requirement: The guard fails a weakened check without a decision
`check_test_integrity.py [BASE]` SHALL compare the working tree, untracked files included, with the
merge base of `HEAD` and `BASE`, and SHALL print one `file:line: what: reason` line and exit 1 for
each of the seven kinds of weakening not lifted by a decision line, and for each finding on the
source that `source-changes` defines and nothing lifts. It SHALL print nothing and exit 0 when no
finding exists, and exit 2 when it cannot read the repository or a file.

#### Scenario: The seven kinds
- **WHEN** a change removes a test function, lowers a test's assertion count, adds a `skip`, `xfail` or quarantine marker without an issue link, changes a `.feature` file or an `openspec/` spec, removes or changes a contract decorator or model validator, changes a watched gate config or lowers a gate target, or lowers a profile level
- **THEN** the guard prints one finding line for it and exits 1 unless a decision line lifts it

#### Scenario: A deleted test
- **WHEN** a change deletes a test function and no decision line names its file
- **THEN** the guard prints `<file>:<line>: test removed: <name>: ...` and exits 1

#### Scenario: A strengthening change
- **WHEN** a change only adds tests or assertions
- **THEN** the guard prints no finding line and exits 0

#### Scenario: No merge base
- **WHEN** `BASE` has no merge base with `HEAD`
- **THEN** the guard exits 2 with a message naming `BASE`

### Requirement: A decision line lifts a finding on its path only
A finding SHALL be lifted by a line that holds a decision id (`DEC-n`, `D-n`, `ADR-n`) and the
finding's path, found in a commit message since the merge base or in the `design.md` or
`evidence/decisions-log.md` of an open change or of a change archived since the merge base; a lifted
finding SHALL be printed with `lifted by <id>` and SHALL NOT cause exit 1. A finding on the source
SHALL follow the narrower lifting rules of `source-changes`.

#### Scenario: A lifted finding
- **WHEN** the decisions log holds `D-3 · tests/unit/test_order.py: merged`
- **THEN** the removal in that file prints `lifted by D-3` and the guard exits 0

#### Scenario: A decision on another path
- **WHEN** the only decision line names `tests/unit/test_a.py`
- **THEN** a finding in `tests/unit/test_b.py` still fails

#### Scenario: A spec merged by the archive
- **WHEN** a branch archives a change whose `design.md` holds `D-4 openspec/specs/orders/spec.md` and the archive changed that file
- **THEN** the finding on it prints `lifted by D-4` and the guard exits 0

#### Scenario: A change archived before the merge base
- **WHEN** the only decision line naming a changed path is in a change archived before the merge base
- **THEN** the finding is not lifted and the guard exits 1

### Requirement: Lowering a profile level needs a decision
The guard SHALL report a finding for each row of `quality-profile.toml` whose effective level falls
(`off < advisory < enforced`), and for a deleted profile; a raised level SHALL NOT be a finding. An
override's own `decision` value SHALL lift its row (DEC-6).

#### Scenario: Tier lowered
- **WHEN** the profile's tier changes from `critical` to `standard` with no decision
- **THEN** each row whose level falls is a finding and the guard exits 1

#### Scenario: Tier raised
- **WHEN** the tier changes from `standard` to `critical`
- **THEN** the guard reports no profile finding

### Requirement: Suppressions are counted
The guard SHALL count added suppression comments and, when the count is above 0, print
`suppressions added: <n>` as its last line without changing its exit code (DEC-4).

#### Scenario: Two noqa comments added
- **WHEN** a change adds two `# noqa` comments and nothing else
- **THEN** the guard prints `suppressions added: 2` and exits 0

### Requirement: The guard runs from Standard up and the checker reads it
The registry row `integrity-guard` SHALL run `make check-integrity`, off in Script and enforced in
Standard and Critical. Where the script exists, the checker SHALL run the PR base's copy of it
against that base, and
SHALL count as unmet an unlifted line, a `lifted by` id found in no decision file, or a suppression
count that differs from the PR body's `suppressions: <n>` (DEC-2, `stage-check` item 1).

#### Scenario: Script tier
- **WHEN** a project is scaffolded with `--assurance script`
- **THEN** `CHECKS` does not hold `check-integrity`

#### Scenario: The checker meets an unlifted line
- **WHEN** the guard prints a finding with no `lifted by` on the stage's head
- **THEN** the checker marks item 1 unmet

### Requirement: The settings part runs alone
`check_test_integrity.py --settings [BASE]` SHALL compare only the paths named `ruff.toml` or
`mypy.ini`, SHALL print no suppression count, and SHALL keep the exit codes 0, 1 and 2. With the
option, of the open changes only one with a file the branch changed SHALL lift a finding. Without
the option the guard SHALL behave as before.

#### Scenario: A removed test beside a changed setting
- **WHEN** a change deletes a test function and changes `ruff.toml`, and the guard runs with `--settings`
- **THEN** it prints the `ruff.toml` finding only

#### Scenario: An unrelated open change's line
- **WHEN** a branch changes `ruff.toml`, the only decision line naming it is in the `design.md` of an open change the branch changed no file of, and the guard runs with `--settings`
- **THEN** it prints the finding unlifted and exits 1
