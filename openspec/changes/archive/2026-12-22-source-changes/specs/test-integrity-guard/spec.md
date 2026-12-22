## MODIFIED Requirements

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
