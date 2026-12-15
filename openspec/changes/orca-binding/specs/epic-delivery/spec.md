## ADDED Requirements

### Requirement: Under Orca the lead waits by ending its turn

When a stage runs under Orca, the lead SHALL start each builder or fixer as one worker in the stage
worktree, one at a time, and end its turn until that worker reports; it SHALL start the review set's
and the checker's workers together and, once they have all reported, SHALL find the worktree
unchanged or stop the stage unmerged. The lead SHALL commit each task as today (`orca-binding`
DEC-8, DEC-9; `design.md#d-4`).

#### Scenario: A builder runs

- **WHEN** the lead starts the worker of task 2.1
- **THEN** it ends its turn, and on the worker's report it reads the report and the diff summary and commits the task

#### Scenario: A read-only worker changes a file

- **WHEN** a reviewer worker has reported and `git status --porcelain` lists a file
- **THEN** the stage stops under *Open* in `handover.md` and nothing is merged

### Requirement: Under Orca an unattended question blocks only its task and the merge

In an unattended stage under Orca, a question that is the developer's SHALL be written under *Open*
in `handover.md` and committed as today, and SHALL also open a decision gate on its task; tasks that
do not depend on it MAY go on; the merge command SHALL NOT run while a gate of the stage is pending
(`orca-binding` DEC-10; `design.md#d-6`).

#### Scenario: A scope question in task 2.2

- **WHEN** task 2.2 needs a scope change and task 2.3 does not depend on it
- **THEN** a gate blocks 2.2, task 2.3 is built, and the session ends unmerged while the gate is pending

#### Scenario: The gate is resolved

- **WHEN** the developer resolves the gate and every task is done and checked
- **THEN** the merge command of the merge policy runs
