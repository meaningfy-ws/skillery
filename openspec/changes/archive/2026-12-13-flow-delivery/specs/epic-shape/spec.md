## ADDED Requirements

### Requirement: EPICs depend on EPICs, never stages on stages
A proposal SHALL name the EPIC it starts after, archived (`Starts after: <id> archived`), or `none`.
No task and no stage SHALL name another EPIC's task or stage: a part that needs another EPIC's output
SHALL be split off as a later EPIC, or the whole EPIC SHALL start after the other is archived. Two
EPICs that edit the same files SHALL both start; the second to land SHALL rebase. The proposal
template SHALL carry the `Starts after:` line (flow-delivery DEC-2, D-1).

#### Scenario: A stage needs another EPIC's stage
- **WHEN** a planner finds that stage 2 needs the output of stage 3 of another open EPIC
- **THEN** it splits stage 2 into a later EPIC that starts after the other is archived, or sets `Starts after:` for the whole EPIC

#### Scenario: Two EPICs share files only
- **WHEN** two EPICs edit the same skill but neither needs the other's output
- **THEN** both start with `Starts after: none`, and the proposal says the second to land rebases

### Requirement: An oversized task is split at planning time
Each task of a PLAN SHALL change at most `task_max_files` files of
`guardrails/assets/session-thresholds.json` (generated files aside), carry one behaviour (one scenario
or one outcome of the EPIC, checked by one acceptance line), and have no HIGH or CRITICAL impact where
the project has a code index. The planner SHALL split a task over any limit before the gate (flow-delivery
DEC-6, D-2).

#### Scenario: A five-file task
- **WHEN** a draft task changes five files
- **THEN** the planner splits it before the gate

#### Scenario: A two-file task with one behaviour
- **WHEN** a draft task changes two files and carries one acceptance line
- **THEN** it stays one task

### Requirement: Planning closes with one decision round
Planning SHALL close with one decision round to the developer holding everything delivery would
otherwise ask: the gate's gaps when below 9, the scenario sign-off, each `RISK-` to accept, the merge
policy when the repository names none, and each external-library choice already known; in the
question format of `epic-delivery`. After it, delivery SHALL ask only what `epic-delivery` allows
(flow-delivery DEC-5, D-3).

#### Scenario: A PLAN passes the gate
- **WHEN** a PLAN passes its clarity gate in a repository that names no merge policy
- **THEN** the planner's closing round asks for the scenario sign-off, the risks to accept and the merge policy, each with a recommendation
