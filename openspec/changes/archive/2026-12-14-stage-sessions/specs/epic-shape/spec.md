## ADDED Requirements

### Requirement: A task carries its impact lines (stage 2)
Where the project has a code index, `epic-planning` SHALL paste each task's impact lines, at most
ten per task, into `tasks.md` at planning; delivery SHALL run no impact (DEC-6, D-6).

#### Scenario: A task that edits a symbol
- **WHEN** a draft task edits the function `offer` and the index reports LOW with one direct caller
- **THEN** the task line carries that result in at most ten lines

#### Scenario: A task that edits only text
- **WHEN** a draft task edits only Markdown and data files
- **THEN** its impact line says no code symbol is edited

### Requirement: A small task is marked (stage 2)
The planner SHALL mark a task that is small enough to share a builder with its neighbours with the
trailing suffix `· small <n>` on its line in `tasks.md`, `n` being its estimated added lines outside
tests and docs, and SHALL leave the riskiest task of a stage unmarked (DEC-5, D-9).

#### Scenario: A one-file wording task
- **WHEN** a draft task changes one section of one skill and adds about 20 lines
- **THEN** its line ends with `· small 20`

#### Scenario: The riskiest task
- **WHEN** a task adds an invariant with a two-step write order
- **THEN** its line carries no `· small <n>` mark

### Requirement: A stage under the small-stage limit merges into a neighbour unless it holds the riskiest task (stage 2)
At planning, two adjacent stages SHALL merge only when their combined added lines outside the
folders of `small_stage.exclude` stay within the workflow file's `small_stage.max_added_lines` and
neither holds the EPIC's riskiest task, so that a merged stage is itself a small stage and never
grows a session. The planner SHALL read the number from the workflow file and add no new key
(DEC-13, D-10).

#### Scenario: Two tiny stages that fit
- **WHEN** two adjacent draft stages add 60 and 70 lines outside tests and docs and neither holds the riskiest task
- **THEN** the planner merges them into one stage of 130 lines

#### Scenario: Two stages that do not fit
- **WHEN** two adjacent draft stages add 90 and 80 lines, 170 in all
- **THEN** they stay two stages

#### Scenario: A tiny stage holding the riskiest task
- **WHEN** a draft stage adds 90 lines and holds the EPIC's riskiest task
- **THEN** it stays a stage of its own
