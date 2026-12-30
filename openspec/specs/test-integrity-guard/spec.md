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

#### Scenario: A base that reads as an option
- **WHEN** a branch deletes a test and `BASE` is `--octopus` or another word that starts with `-`, other than the guard's own `--settings`
- **THEN** the guard exits 2 with a message naming that word, and prints no finding line

#### Scenario: An untracked file seen from a subfolder
- **WHEN** the guard runs in a subfolder and an untracked `conftest.py` stands in the root and one in that subfolder
- **THEN** it prints `gate config changed` for both, with their paths from the root, and exits 1

### Requirement: A test that no longer runs is a finding
The guard SHALL report `test removed` for a test whose name its module, under no condition, later
deletes, imports or assigns alone, or its class assigns alone, and for the tests of a module that sets
`__test__ = False` under no condition. A name assigned from itself, as a decorator does, SHALL NOT be
a finding.

#### Scenario: A test bound to something else
- **WHEN** a change adds `test_a = None`, `del test_a`, an import under the name `test_a` or `__test__ = False` after `test_a`
- **THEN** the guard prints `test removed: test_a` and exits 1

#### Scenario: A wrapped test
- **WHEN** a change adds `test_a = retry(test_a)`
- **THEN** the guard prints no finding line and exits 0

### Requirement: A test left without cases is a finding
The guard SHALL report `test without cases` for a test of the merge base whose `parametrize` now gets
an empty list, written in place or in the only assignment of a module-level name that the module uses
nowhere but in `parametrize`.

#### Scenario: An emptied list of cases
- **WHEN** a change empties the cases of a `parametrize`, written in the decorator of the test or its class or as a named list, or adds a `pytestmark` with an empty one
- **THEN** the guard prints `test without cases: <name>` and exits 1

#### Scenario: A list filled later
- **WHEN** a change appends the cases to an empty list after its assignment
- **THEN** the guard prints no finding line and exits 0

### Requirement: A check moved under a condition is a finding
The guard SHALL read the tests and contract decorators that stand under an `if`, a `with` or a `try`,
and SHALL report `test now conditional` for a test that a change moves under an `if`, a `with` or a
`try` that has a handler, and `contract removed or changed` for a contract decorator that a change
moves under an `if`. A test moved out of every condition SHALL NOT be a finding.

#### Scenario: A test moved under a condition
- **WHEN** a change moves `test_a` under `if False:`, or under a `try` whose handler passes
- **THEN** the guard prints `test now conditional: test_a` and exits 1

#### Scenario: A contract moved under a condition
- **WHEN** a change moves a function with a `@require` decorator under `if False:`
- **THEN** the guard prints `contract removed or changed: <name>` and exits 1

#### Scenario: A test that stood under a condition
- **WHEN** a change removes an assertion from a test that stands under `if WINDOWS:`
- **THEN** the guard prints `assertions 2 -> 1: <name>` and exits 1

### Requirement: Shared settings files are watched by tool
In `pyproject.toml`, `setup.cfg` and `tox.ini` the guard SHALL compare only the pytest, coverage, mypy
and ruff tables, and SHALL report `gate config changed: <tool>` for each tool whose tables a change
adds, changes or deletes. A file of these that cannot be parsed, before or after the change, SHALL be
the finding `gate config changed: cannot parse`. A `.ruff.toml` SHALL be watched whole.

#### Scenario: A lowered threshold in a shared file
- **WHEN** a change lowers `fail_under` in the `[tool.coverage.report]` table of `pyproject.toml`
- **THEN** the guard prints `gate config changed: coverage` and exits 1

#### Scenario: A changed dependency
- **WHEN** a change edits only the dependencies or the `[tool.uv]` table of `pyproject.toml`
- **THEN** the guard prints no finding line and exits 0

#### Scenario: A shared file that cannot be parsed
- **WHEN** a change breaks or repairs the syntax of `setup.cfg`
- **THEN** the guard prints `gate config changed: cannot parse`, which a decision line naming the path lifts

#### Scenario: A hidden Ruff settings file
- **WHEN** a change adds `.ruff.toml` and leaves `ruff.toml` as it is
- **THEN** the guard prints `.ruff.toml:1: gate config changed` and exits 1

### Requirement: A gate that can no longer fail is a finding
For each target that `CHECKS` holds at the merge base, the guard SHALL report `gate neutered: <target>`
when each command its recipe is left with is `true`, `:`, `echo`, `printf` or `exit 0`, or when the
same command now has its failure ignored by the prefix `-`, or by `||` or `;` before one of these at
the end of its line. A recipe that a change moves whole into new prerequisites SHALL NOT be a finding
while one of their commands can fail.

#### Scenario: An ignored failure
- **WHEN** a change adds `|| true`, `; exit 0`, `|| echo failed` or the prefix `-` to a command of a gate's recipe
- **THEN** the guard prints `gate neutered: <target>` and exits 1, also when the recipe gains another command

#### Scenario: A recipe that still fails
- **WHEN** a change splits a gate's recipe into prerequisites that run the checks, or adds `|| (echo failed; exit 1)` to a command
- **THEN** the guard prints no finding line and exits 0

### Requirement: A shorter gate list or a lower coverage floor is a finding
The guard SHALL report `gate lowered: <target>` when a change adds or edits an assignment of `CHECKS`
so that it no longer holds a target that `CHECKS` holds at the merge base, and
`gate lowered: --cov-fail-under` when the one such value of the `Makefile` falls. A `+=` or
`?=` added after another assignment SHALL NOT be a finding.

#### Scenario: A later assignment
- **WHEN** `CHECKS` holds `check-layers`, and a change adds a second assignment without it, comments it out, or leaves it out in one branch of an `ifdef`
- **THEN** the guard prints `gate lowered: check-layers` and exits 1, with either kind of line end

### Requirement: A link stands for no file
The guard SHALL read a file of the merge base that is now a link, or stands under a linked folder, as
deleted, and SHALL report a new link that has the name of a watched gate config and leads to a
file. A change folder that is a link, and a folder named `design.md`, SHALL give no decision line.

#### Scenario: A test file replaced by a link
- **WHEN** a change replaces a test file, or the folder that holds it, by a link to a copy outside the repository
- **THEN** the guard prints `test removed` for each of its tests and exits 1

#### Scenario: A linked change folder
- **WHEN** the only decision line naming a changed `ruff.toml` is in an open change the branch did not touch, the branch adds a link to that change's folder, and the guard runs with `--settings`
- **THEN** it prints the finding unlifted and exits 1

#### Scenario: A folder named design.md
- **WHEN** a change folder holds a folder named `design.md` with a file that names the changed path
- **THEN** the guard prints the finding unlifted and exits 1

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
- **WHEN** the merge base has no `scripts/quality/assurance-tiers.tsv` and the branch edits no `quality-profile.toml` that stood there
- **THEN** the guard reports no profile finding

#### Scenario: An old profile loses its tier as the registry arrives
- **WHEN** the merge base has a `quality-profile.toml` with `tier = "critical"` and no `scripts/quality/assurance-tiers.tsv`, and the branch adds that registry and drops the tier line
- **THEN** each row whose level falls from Critical to Standard is a finding and the guard exits 1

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
