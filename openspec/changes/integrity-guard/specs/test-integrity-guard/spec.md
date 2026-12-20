## ADDED Requirements

### Requirement: The guard fails a weakened check without a decision
`check_test_integrity.py [BASE]` SHALL compare the working tree, untracked files included, with the
merge base of `HEAD` and `BASE`, and SHALL print one `file:line: what: reason` line and exit 1 for
each of these changes not lifted by a decision line: a test function removed; fewer assertions in a
test; a `skip`, `xfail` or quarantine marker added without an issue link; a `.feature` file or an
`openspec/` spec added, changed or deleted; a contract decorator or model validator removed or
changed; a watched gate config changed or a gate target lowered; a profile level lowered. It SHALL
print nothing and exit 0 when no such change exists, and exit 2 when it cannot read the repository
or a file (DEC-3, DEC-4).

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
finding's path, found in a commit message since the merge base or in an open change's `design.md` or
`evidence/decisions-log.md`; a lifted finding SHALL be printed with `lifted by <id>` and SHALL NOT
cause exit 1 (DEC-5).

#### Scenario: A lifted finding
- **WHEN** the decisions log holds `D-3 · tests/unit/test_order.py: merged`
- **THEN** the removal in that file prints `lifted by D-3` and the guard exits 0

#### Scenario: A decision on another path
- **WHEN** the only decision line names `tests/unit/test_a.py`
- **THEN** a finding in `tests/unit/test_b.py` still fails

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
