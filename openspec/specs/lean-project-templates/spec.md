# lean-project-templates Specification

## Purpose
What `project-setup`'s templates give a scaffolded repository so that the method's token savings
hold there: quiet gates that print results, not logs; an `AGENTS.md` that carries only what is
specific to the repository and points to the owning skills for the rest; code intelligence
(Serena) configured for every language the repository holds and for worktrees; one owner per
gate and the polling denial from the `meaningfy-core` mod; and a probe that proves a fresh
scaffold passes its own validate. Delivered by `skillery-performance-improvement` (DEC-13).

## Requirements

### Requirement: Test gates print results, not logs
`project-setup`'s `assets/templates/root/pytest.ini` SHALL set `addopts = -q -rfE --strict-markers
--tb=short`, and the Makefile template's `COV_FLAGS` SHALL write coverage to `coverage.xml` only,
without `--cov-report=term-missing`; `--cov-fail-under=80` stays (D-13).

#### Scenario: A green run
- **WHEN** `make test` runs in a scaffolded repository with 120 passing tests
- **THEN** the output is one summary line (`120 passed in 3.2s`) and `coverage.xml` is written; no per-test line and no coverage table print

#### Scenario: A red run
- **WHEN** two tests fail and one errors
- **THEN** the output shows the three with their short tracebacks and the `-rfE` summary lines, and nothing about the passing tests

#### Scenario: Coverage below the gate
- **WHEN** coverage falls to 74 %
- **THEN** `make test` fails with the one `--cov-fail-under` line, and the per-file numbers are in `coverage.xml`

### Requirement: The AGENTS template carries only what is specific to the repository
`assets/templates/agentic/AGENTS.md.tmpl` SHALL keep only the sections that depend on the
repository (the project header, *Skill routing*, *The spine*, *Project specifics* with its checks,
libraries and GitNexus repo name, the working conventions that name the repository's layers, and
the note that `.claude/` is a regenerable index).

#### Scenario: A scaffolded AGENTS.md
- **WHEN** `scripts/scaffold.sh -p orders -n "Order Processing" -a product` writes `AGENTS.md`
- **THEN** the file holds the project header, *Skill routing*, *The spine* and *Project specifics*, and no sentence restates a `guardrails` rule (a fresh session at a task boundary, the base report): the pointer stands in its place

### Requirement: The AGENTS template points to the owning skills for the rest
`assets/templates/agentic/AGENTS.md.tmpl` SHALL point to the owning skill for the rest in one line each
(`guardrails` for session hygiene, dispatch and the tools table; `epic-delivery` for how work runs;
`test-strategy` for success and failure first).

#### Scenario: A rule owned by a skill
- **WHEN** a reader looks in a scaffolded `AGENTS.md` for how work runs
- **THEN** one line points to `epic-delivery`

### Requirement: CLAUDE.md carries no GitNexus block
`CLAUDE.md.tmpl` SHALL carry no GitNexus block;
`project-setup` SHALL ship the "no GitNexus block in `CLAUDE.md`" check as a Makefile target
(`check-bindings`, run by the quality gate; it needs no network and no pin bump, which a shared
`quality/` module would), and the Makefile template's re-index target SHALL run
`npx gitnexus analyze --skip-agents-md` (D-13, D-49).

#### Scenario: A GitNexus block lands in CLAUDE.md
- **WHEN** a repository's `CLAUDE.md` contains the `# GitNexus — Code Intelligence` heading
- **THEN** `make check-quality` fails naming the check and the file, and the same block in `AGENTS.md` passes

#### Scenario: Re-indexing
- **WHEN** a developer runs the Makefile's re-index target
- **THEN** it runs `npx gitnexus analyze --skip-agents-md`, and `AGENTS.md` and `CLAUDE.md` are unchanged afterwards

### Requirement: Code intelligence works where the agents work
`project-setup` SHALL ship a `.serena/project.yml` template whose `language_servers` lists every
language the interview resolved for the archetype (`python` first), and a note in it that a
worktree is activated as its own Serena project at the worktree's path (D-13).

#### Scenario: A repository with two languages
- **WHEN** a product archetype with a Python package and a TypeScript front end is scaffolded
- **THEN** `.serena/project.yml` lists `python` and `typescript` under `language_servers`, and `find_symbol` resolves symbols in both trees

#### Scenario: A builder in a worktree
- **WHEN** a builder works in `../orders-tenant-dump`, a worktree of the repository
- **THEN** the note tells it to activate that path as its own project, and symbol search runs against the worktree's files, not the main checkout's

### Requirement: Polling is denied and gates have one owner
The polling denial SHALL be the `no-poll-loops` mod of `meaningfy-core`, which every Claude Code
session with the plugin runs; `project-setup` SHALL ship no second hook and `AGENTS.md.tmpl` SHALL
name that mod and `quiet-tools` as the hooks the session runs (D-49). `AGENTS.md.tmpl`
§Project specifics SHALL ship the gate-shape table of `epic-delivery`'s stage loop: narrow checks,
task gate, full gates, docs gate, each with its one moment and one owner (D-13).

#### Scenario: A polling command
- **WHEN** an agent runs `sleep 30 && tail -n 5 $TMPDIR/validate.log` in a scaffolded repository
- **THEN** the hook denies it and the message says to run the command once in the background and wait for its notice

#### Scenario: A background command
- **WHEN** an agent runs `make check-all` with `run_in_background`
- **THEN** the hook lets it run and nothing is denied

#### Scenario: The gate table
- **WHEN** a developer fills *Project specifics* of a scaffolded `AGENTS.md`
- **THEN** the table has five rows (narrow checks by the builder per edit, task gate once per task by the builder, full gates once per stage by the lead, docs gate, code intelligence by the lead at the two points) and a `make` target per row that has one

### Requirement: A scaffolded repository passes its own validate
A probe SHALL scaffold a product repository with `scripts/scaffold.sh` into a temporary directory
and run `make validate` there (where `validate` is `check-all` plus `openspec validate --strict`);
the probe SHALL pass before the templates ship (D-13).

#### Scenario: The probe is green
- **WHEN** the probe scaffolds `-p orders -n "Order Processing" -a product` and runs `make validate`
- **THEN** it exits 0 with the quiet summary, `coverage.xml` is written, and the `CLAUDE.md` lint and `openspec validate --strict` pass

#### Scenario: A template misfires
- **WHEN** a template change makes the scaffolded `pytest.ini` reject `--strict-markers`
- **THEN** the probe fails on `make validate` in skillery's test run, and the template is fixed; no scaffolded repository is patched by hand

### Requirement: A product with a UI records its UI tool
`project-setup` SHALL accept `--ui-tool playwright|cypress|none` for the `product` archetype only;
`playwright` or `cypress` SHALL write the tool's files, one make target that runs or prepares the
UI suite, and the line `UI tests: <tool> (<language>)` in the project's `AGENTS.md`, and `none`
SHALL change nothing (DEC-5, design D-6).

#### Scenario: A Python product chooses Playwright
- **WHEN** a product without `--typescript` or `frontend/` is scaffolded with `--ui-tool playwright`
- **THEN** its `pyproject.toml` test group pins `pytest-playwright` and `axe-playwright-python`, its Makefile has `ui-browsers`, and its `AGENTS.md` says `UI tests: Playwright (Python)`

#### Scenario: A TypeScript product chooses Playwright
- **WHEN** a product with a `frontend/` folder is scaffolded with `--ui-tool playwright`
- **THEN** `frontend/playwright.config.ts` is written, its Makefile has `test-ui`, and its `AGENTS.md` says `UI tests: Playwright (TypeScript)`

#### Scenario: A library asks for a UI tool
- **WHEN** a library is scaffolded with `--ui-tool cypress`
- **THEN** the scaffold exits 2 and says the option needs the product archetype

#### Scenario: Cypress meets an existing package.json
- **WHEN** a product with a `package.json` is scaffolded with `--ui-tool cypress`
- **THEN** the file is left unchanged and a warning names the three dev dependencies to add

### Requirement: The testing reference keeps parallel test sessions apart
`project-setup` `references/testing-setup.md` SHALL say that datastore tests use session-scoped
testcontainers fixtures, one `COMPOSE_PROJECT_NAME=<prefix>-<uuid>` per session and a free host
port passed to the compose file through a variable. It SHALL say that only the conftests of the
container folders load the container plugin, from `pytest_configure`, so the unit lanes run without
testcontainers.

#### Scenario: Two repositories run their container lanes at once
- **WHEN** two sessions on one machine start their datastore tests at the same time
- **THEN** the reference gives each session its own compose project and a free host port, so no container or port is shared

#### Scenario: The unit lane
- **WHEN** a project runs its unit lane, which ignores the container folders
- **THEN** testcontainers is not loaded, because only the container folders' conftests import the plugin

### Requirement: The testing reference names the lane conventions
`project-setup` `references/testing-setup.md` SHALL name the lane conventions: markers stamped by folder, `slow` and
`quarantine` set by hand, coverage flags only in the Makefile, `--dist loadgroup` with
`xdist_group` for tests that share state, and `timeout_method = signal`.

#### Scenario: Tests that share state under xdist
- **WHEN** two tests share a file or a database and the lane runs with `-n`
- **THEN** the reference says to put them in one `xdist_group` and run the lane with `--dist loadgroup`

### Requirement: The testing reference fits the prose budget of project-setup
`project-setup` SHALL stay within the 24,576-byte prose budget or be a named exception to it
(test-gate-ladder DEC-4, DEC-5). Since the owner's decision of 2026-12-25 it is a named exception,
listed under `over_budget` in `skill-budget.yaml`: it cannot be trimmed without dropping a rule.

#### Scenario: The budget
- **WHEN** `make lint` runs on the change
- **THEN** `project-setup` passes the prose budget check through its `over_budget` entry and has no `pending` entry

### Requirement: The test queue is an opt-in profile
`project-setup` SHALL accept `--test-queue` for an archetype with a Python package. With it the
scaffold SHALL write `test-control.mk`, which sends each heavy lane through the queue of
`rdf-persistence-test-control`, adds `test-seed` and a testmon `test-changed`, and runs plain pytest
when `CI` is set; it SHALL pin that package in the test group and add the lane-check test. Without
it the scaffold SHALL keep serial lanes and gain no dependency.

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

### Requirement: Testmon data is ignored with and without the test queue
`.testmondata*` SHALL be ignored by
git in both cases.

#### Scenario: Testmon data in a scaffolded repository
- **WHEN** a `.testmondata` file appears in a repository scaffolded with or without `--test-queue`
- **THEN** git ignores it

### Requirement: The test queue code stays outside skillery
Skillery SHALL hold no queue code, and `project-setup` SHALL stay within its
prose budget, so the profile is documented in the header of `test-control.mk` (DEC-4, D-11).

#### Scenario: Where the profile is documented
- **WHEN** a developer of an opted-in project looks for how the test queue profile works
- **THEN** the header of `test-control.mk` documents it

### Requirement: The scaffold checks types strictly with one checker
A scaffolded Python repository SHALL run mypy in strict mode with the Pydantic plugin over its
package and its `tests/` folder through `make typecheck`, and SHALL print each type error as one
line. Test functions MAY stay unannotated. Pyright SHALL be configured only for the editor's
syntax, import and undefined-name diagnostics and SHALL give no type verdict. A fresh skeleton
SHALL pass `make check-all` under this configuration (strict-typing DEC-1, DEC-2, DEC-3).

#### Scenario: A function without annotations
- **WHEN** a package module defines `def total(lines): return sum(lines)` and the developer runs `make typecheck`
- **THEN** it fails, and mypy prints one error line naming the file, the line and `no-untyped-def`

#### Scenario: A type error in a test module
- **WHEN** a test passes an `int` where a `str` parameter is declared
- **THEN** `make typecheck` fails

#### Scenario: An unannotated test function
- **WHEN** a test function has no annotations and no other defect
- **THEN** `make typecheck` passes

#### Scenario: The editor gives no type verdict
- **WHEN** the editor diagnostics are read for a module holding a function without annotations
- **THEN** they report no type error

#### Scenario: A fresh skeleton
- **WHEN** a product or a library is scaffolded and the developer runs `make install` then `make check-all`
- **THEN** every check passes

### Requirement: The project's Checks block names the type check as a narrow check
The `AGENTS.md` template's Narrow checks row SHALL name the type check of the edited modules
(`uv run mypy <edited modules>`) beside the edited tests and lint (strict-typing DEC-4).

#### Scenario: A builder brief takes its narrow checks
- **WHEN** a lead copies the narrow checks of a freshly scaffolded repository into a brief
- **THEN** they include the type check of the edited modules

### Requirement: An existing repository adopts strict typing by ratchet
`project-setup`'s modernisation reference SHALL state that an existing repository adopts the
strict template by one override section that lists the modules not yet clean and relaxes the
strict flags one by one; a module SHALL leave the list in the change that makes it clean, and a
new module SHALL never be listed (strict-typing DEC-7).

#### Scenario: A listed module
- **WHEN** a module in the ratchet list holds a function without annotations
- **THEN** `make typecheck` passes

#### Scenario: A new module
- **WHEN** a module not in the list holds a function without annotations
- **THEN** `make typecheck` fails

### Requirement: Each test lane runs a named Hypothesis profile

The scaffold's `tests/conftest.py` SHALL register three Hypothesis profiles, `dev` (25 examples),
`gate` (100 examples, derandomised) and `tester` (1000 examples), each without a deadline, and
SHALL load `dev` as the default. `make test` SHALL pass `--hypothesis-profile=gate`; no other lane
SHALL pass a profile. The profile SHALL be chosen by the flag, never by an environment variable.
Answers gap G5 of the seed.

#### Scenario: The full gate runs the same examples twice

- **WHEN** a freshly scaffolded repository with one property test runs that test twice with the
  profile flag that `make test` passes
- **THEN** the flag is `--hypothesis-profile=gate`, and both runs try the same 100 examples

#### Scenario: The fast lanes and a bare run use the dev profile

- **WHEN** the same property test runs with no profile flag, as in `make test-fast` or a narrow check
- **THEN** it tries 25 examples, and no lane recipe but that of `make test`, in the Makefile or in
  `test-control.mk`, carries `--hypothesis-profile`

#### Scenario: The tester names its own profile

- **WHEN** the property test runs with `--hypothesis-profile=tester`
- **THEN** it tries 1000 examples

### Requirement: A characterisation lane pins behaviour during a modernisation

The scaffold SHALL stamp the `characterisation` marker on every test under
`tests/characterisation/`, register the marker in `pytest.ini`, and offer the lane
`make test-characterisation`. `make test` SHALL run these tests; `make test-fast` and
`make test-changed` SHALL NOT select them. The modernisation reference SHALL make the pin the first
step of the plan and SHALL say that at the close each golden file becomes a scenario test or is
deleted with a decision id. Answers gap G7 of the seed.

#### Scenario: A pin is selected by its own lane and not by the fast lanes

- **WHEN** a scaffolded repository holds `tests/characterisation/test_pin.py` and a unit test
- **THEN** the selection `characterisation and not unit` collects the pin, and the selection of
  `make test-fast` does not

#### Scenario: Every other lane is unchanged

- **WHEN** a repository without `test-control.mk` dry-runs each test lane
- **THEN** each dry run equals the recorded one, and only `test` and `test-characterisation`
  differ from before this change

#### Scenario: The modernisation plan starts with the pin

- **WHEN** a reader opens section *2. Plan* of `modernizing-existing-projects.md`
- **THEN** step 1 is the pin in `tests/characterisation/`, and it names the close: each golden
  file becomes a scenario test or is deleted with a decision id
