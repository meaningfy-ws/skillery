# test-control Specification

## Purpose
Keep test runs from blocking or breaking parallel sessions: the wait hook denies a wait built from
`tail`, a builder subagent is denied the heavy lanes and environment syncs in a shared tree, and the
lead seeds and guards test selection. The opt-in test queue for a scaffolded project is in
`lean-project-templates`.

## Requirements

### Requirement: The wait hook denies a wait built from tail
The `no-poll-loops` hook SHALL deny, in every session, three shapes besides a sleep loop: `tail`
with a `--pid` option; a following `tail` (`-f`, `-F`, `--follow`) whose pipeline later holds a
`grep` that stops at a match (`-m`, `--max-count`, `-q`, `--quiet`, `--silent`, also joined to other short options); and a following `tail` started by
`timeout`. The message SHALL say to run a long command once in the background and end the turn, as its
notice wakes the agent.

#### Scenario: Waiting for a process
- **WHEN** an agent runs `timeout 590 tail --pid=4711 -f /dev/null`
- **THEN** the hook denies it and the message names the background run and its notice

#### Scenario: Waiting for a line
- **WHEN** an agent runs `timeout 590 tail -f run.log | grep -m1 "^exit"`
- **THEN** the hook denies it

### Requirement: Other uses of tail and timeout pass
Every other use of `tail` and `timeout` SHALL pass, and the hook SHALL keep failing open on its own
error (DEC-5, D-9).

#### Scenario: Near misses pass
- **WHEN** an agent runs `tail -n 40 run.log`, `tail -n 40 run.log | grep -m1 FAILED`, `timeout 600 make lint` or `echo "tail --pid=1"`
- **THEN** the hook allows each of them

### Requirement: Heavy lanes and environment syncs belong to the lead
In a builder session the enforcement mechanism of `agent-runtime` SHALL deny the repository's heavy
lanes and the commands that change the shared environment, and its message SHALL name the task gate
to run instead. The default list SHALL be `make` with `test`, `test-fast`, `test-seed`, `check-all`,
`validate` or `generate`, `pytest --testmon` and `uv sync`; a repository MAY replace it in its own
settings.

#### Scenario: A builder runs the full gate
- **WHEN** a builder runs `make check-all` in a worktree it shares
- **THEN** the command is denied and the message names the task gate

#### Scenario: A builder syncs the environment
- **WHEN** a builder runs `uv sync`
- **THEN** the command is denied and the message says to report the missing dependency to the lead

### Requirement: The lead's runs and the task gate's lanes pass
The lead's own runs SHALL pass, and so SHALL a lane that the task gate starts itself.

#### Scenario: The lead runs the full gate
- **WHEN** the lead runs `make check-all`
- **THEN** the command runs

#### Scenario: The task gate falls back
- **WHEN** a builder runs `make test-changed` and the target falls back to `test-fast`
- **THEN** the command runs to its end

### Requirement: Without the denial, a builder's heavy run makes a T1 report
Until this denial ships, and wherever it does not run, a builder's report that shows one of these commands or a denied wait SHALL be a T1 report (DEC-5, DEC-11, D-10).

#### Scenario: No hook in the session
- **WHEN** a builder's report shows a `make test-fast` run in a session where the denial does not run
- **THEN** the lead treats the report as T1

### Requirement: The stage start seeds and every builder brief carries the guards
In Prepare the lead SHALL re-index, then start the seed in the background, then write the briefs,
where the repository has a seed target and a builder will run the selection; with no builder it
SHALL NOT seed. The lead SHALL seed again after it syncs the environment.

#### Scenario: A stage with builders
- **WHEN** the lead prepares a stage with three builder tasks in a repository with `make test-seed`
- **THEN** the seed runs in the background before the first brief is sent, and each brief has the guards line

#### Scenario: A stage with no builder
- **WHEN** the lead does the stage's one task itself
- **THEN** no seed runs

#### Scenario: No seed target
- **WHEN** the repository has no seed target
- **THEN** the lead skips the seed and the briefs still carry the guards line

### Requirement: Every builder brief carries a guards line and a stop line
Every builder brief SHALL
carry one guards line: no heavy lane, no `uv sync` and no `make generate`, and waiting only for a
completion notice; and one stop line: after `fixer_max_red_runs` task-gate runs in a row with no new
passing test, stop and report what was tried (DEC-5, D-10; role-rules DEC-7).

#### Scenario: A builder makes no progress
- **WHEN** a builder's task gate has run three times in a row and no new test passed
- **THEN** the builder stops and reports what it tried, and does not run the gate a fourth time
