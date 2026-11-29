## ADDED Requirements

### Requirement: The testing reference keeps parallel test sessions apart
`project-setup` `references/testing-setup.md` SHALL say that datastore tests use session-scoped
testcontainers fixtures, one `COMPOSE_PROJECT_NAME=<prefix>-<uuid>` per session and a free host
port passed to the compose file through a variable. It SHALL say that only the conftests of the
container folders load the container plugin, from `pytest_configure`, so the unit lanes run without
testcontainers. It SHALL name the lane conventions: markers stamped by folder, `slow` and
`quarantine` set by hand, coverage flags only in the Makefile, `--dist loadgroup` with
`xdist_group` for tests that share state, and `timeout_method = signal`. `project-setup` SHALL stay
within the 24,576-byte prose budget without an exception (test-gate-ladder DEC-4, DEC-5).

#### Scenario: Two repositories run their container lanes at once
- **WHEN** two sessions on one machine start their datastore tests at the same time
- **THEN** the reference gives each session its own compose project and a free host port, so no container or port is shared

#### Scenario: The unit lane
- **WHEN** a project runs its unit lane, which ignores the container folders
- **THEN** testcontainers is not loaded, because only the container folders' conftests import the plugin

#### Scenario: Tests that share state under xdist
- **WHEN** two tests share a file or a database and the lane runs with `-n`
- **THEN** the reference says to put them in one `xdist_group` and run the lane with `--dist loadgroup`

#### Scenario: The budget
- **WHEN** `make lint` runs on the change
- **THEN** `project-setup` is within its prose budget and `skill-budget.yaml` has no new entry for it
