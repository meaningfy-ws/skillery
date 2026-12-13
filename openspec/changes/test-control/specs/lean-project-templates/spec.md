## ADDED Requirements

### Requirement: The test queue is an opt-in profile
`project-setup` SHALL accept `--test-queue` for an archetype with a Python package. With it the
scaffold SHALL write `test-control.mk`, which sends each heavy lane through the queue of
`rdf-persistence-test-control`, adds `test-seed` and a testmon `test-changed`, and runs plain pytest
when `CI` is set; it SHALL pin that package in the test group and add the lane-check test. Without
it the scaffold SHALL keep serial lanes and gain no dependency. `.testmondata*` SHALL be ignored by
git in both cases. Skillery SHALL hold no queue code, and `project-setup` SHALL stay within its
prose budget, so the profile is documented in the header of `test-control.mk` (DEC-4, D-11).

#### Scenario: A project opts in
- **WHEN** a product is scaffolded with `--test-queue`
- **THEN** `make -n test-fast` shows the queue runner, `make -n test-seed` shows the selection recorder, and the lane-check test passes

#### Scenario: A project does not opt in
- **WHEN** a product is scaffolded without the option
- **THEN** its lanes run `uv run pytest` serially, there is no `test-control.mk`, and no new package is pinned

#### Scenario: CI never queues
- **WHEN** `CI=1 make -n test-fast` runs in an opted-in project
- **THEN** the command is plain `uv run pytest`

#### Scenario: A lane added without its rules
- **WHEN** a developer adds a parallel lane without `--dist loadgroup`, or one that selects quarantined tests
- **THEN** the lane-check test fails and names the lane

#### Scenario: Two sessions at once
- **WHEN** two opted-in repositories on one machine start a heavy lane at the same time
- **THEN** the second prints that it waits for the test queue, then runs, and neither loses its result

#### Scenario: A doc-only repository asks for the queue
- **WHEN** a doc-only repository is scaffolded with `--test-queue`
- **THEN** the scaffold exits 2 and says the option needs a Python package
