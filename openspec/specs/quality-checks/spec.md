# quality-checks Specification

## Purpose
The shared, executable checks in `quality/` (Semgrep rules, external rule sources, ls-lint and
checkmake configurations) and how skillery tests them, together with how a project scaffolded by
`project-setup` fetches them at one pin and runs them through `make`, and the Ruff selection that
flags the hygiene cases. The rule text each check enforces lives in its owning skill.

## Requirements

### Requirement: The quality folder holds the shared checks
The repository SHALL hold its executable checks under `quality/`, in one folder per tool, with
one `README.md` that lists them. The folder SHALL hold at least the Meaningfy Semgrep rules with
their fixtures, the manifest of external Semgrep sources and the ls-lint and checkmake
configurations; a later change MAY add the rule files and configurations of another tool.

#### Scenario: Looking for a check
- **WHEN** a contributor opens `quality/README.md`
- **THEN** it lists every check with its tool, its file and the catalogue entry or skill that owns its rule

### Requirement: The quality folder holds no other prose and no script
`quality/` SHALL hold no other prose and no script; the scripts a project's checks need SHALL be `project-setup` templates
(harden-checks-and-tests DEC-4, design D-1).

#### Scenario: A file type that is not a check
- **WHEN** a change adds `quality/semgrep/notes.md`
- **THEN** `make validate` fails, naming the file

#### Scenario: A script under quality
- **WHEN** a change adds `quality/import-contracts/check_contracts.py`, a Python file that is no rule's fixture
- **THEN** `make validate` fails, naming the file

### Requirement: Every Meaningfy Semgrep rule has a fixture test
A Meaningfy Semgrep rule SHALL have the id prefix `mfy-`, SHALL carry in its message the text of the
rule it checks and the fix in one sentence, and SHALL ship with a fixture file beside it that marks
at least one bad case (`ruleid:`) and one good case (`ok:`) (harden-checks-and-tests DEC-15, design
D-3, D-8, D-40; rules-to-checks DEC-10).

#### Scenario: A rule file with another extension
- **WHEN** a change adds `quality/semgrep/rules/mfy-x.yml`
- **THEN** `make validate` fails, naming the file

#### Scenario: A rule that cites the contract entries
- **WHEN** `mfy-contract-violation-caught` cites `design-by-contract:AP-CONTRACT-WEAKENED` in its message
- **THEN** the message form is accepted and `make validate` stays green

#### Scenario: A Semgrep rule without a fixture
- **WHEN** a rule file under `quality/semgrep/` has no fixture file beside it
- **THEN** `make validate` fails, locally and in CI, naming the rule

#### Scenario: A fixture with no good case
- **WHEN** a rule's fixture has a `ruleid:` line and no `ok:` line
- **THEN** `make validate` fails, naming the fixture

#### Scenario: A rule that stops matching
- **WHEN** a rule is edited so that it no longer flags its `ruleid:` line, and Semgrep is installed
- **THEN** the local `make validate` fails, naming the rule

### Requirement: The quality folder's tool tests run locally and skip in CI
Tests of `quality/` that need Semgrep, ls-lint or checkmake SHALL run in the local `make validate`
when the tool is installed and SHALL skip with a message naming the missing tool otherwise;
skillery's CI SHALL install none of them. Skillery SHALL NOT run Semgrep, the import contracts or a
coverage gate on its own code, and SHALL run mypy on `tools/` only (`own-code-repository-tools`
DEC-8).

#### Scenario: CI without Semgrep
- **WHEN** the CI job runs the test suite without Semgrep installed
- **THEN** the Semgrep rule tests are reported as skipped with "semgrep not on PATH", and the job is green

### Requirement: External rule sources are recorded, pinned and never copied
Every external Semgrep source SHALL be one entry of `quality/semgrep/external.json` with its id,
repository, commit, rule paths, licence, the reason it was picked and its mode; a new entry SHALL
start in mode `report-only`. No external rule text SHALL be stored in the repository. Each entry
SHALL be approved by the owner in the pull request that adds it or changes its commit.

#### Scenario: A source without a licence
- **WHEN** an entry of `external.json` has an empty `licence`
- **THEN** `make validate` fails, naming the entry

#### Scenario: A source pinned to a branch
- **WHEN** an entry's `commit` is `main`
- **THEN** `make validate` fails, naming the entry and asking for a 40-character commit id

#### Scenario: A new source gates at once
- **WHEN** a pull request adds an entry with mode `gate` that the base branch does not have
- **THEN** it is a review finding, and the entry is set to `report-only`

### Requirement: A project checks every external source entry again
A project SHALL check every entry again before it fetches or uses it, and SHALL refuse an entry whose
repository is not `https`, whose id is not a plain name, whose rule path is not a plain relative
path, or whose commit is not a commit id (harden-checks-and-tests DEC-6, DEC-13, design D-40).

#### Scenario: An entry that would write outside its folder
- **WHEN** a project's fetched `external.json` has an entry whose id or rule path holds `..`
- **THEN** `make quality-tools` fails, naming the entry and the field, and fetches no source

### Requirement: Projects fetch the checks at one pin
A project scaffolded by `project-setup` SHALL fetch `quality/` from the skillery release named by
one variable in its Makefile into a git-ignored folder, through one `make` target. The target SHALL
do nothing when the folder already holds that version, and SHALL leave no partial folder when the
download fails.

#### Scenario: First fetch
- **WHEN** `make quality-fetch` runs in a fresh clone whose pin names a release that holds `quality/`
- **THEN** `.quality/` holds the `quality/` tree of that release and `.quality/.version` reads the pin

#### Scenario: Already fetched, no network
- **WHEN** `make quality-fetch` runs offline and `.quality/.version` equals the pin
- **THEN** it exits 0 without a download

#### Scenario: A pin that does not exist
- **WHEN** the pin names a release that has no tag
- **THEN** the target exits non-zero, names the pin, and `.quality/` is absent

### Requirement: Skillery writes the quality pin into the Makefile template
In skillery, `make bundles` SHALL write `v` and the root `VERSION` into that
variable of the Makefile template, and the version-sync gate SHALL cover it
(harden-checks-and-tests DEC-5, design D-4).

#### Scenario: The pin is a rendered file
- **WHEN** the root `VERSION` changes and `make bundles` has not been run
- **THEN** `make validate` fails in skillery, naming the stale `QUALITY_VERSION` line of the Makefile template

### Requirement: Projects run the shared checks through make
A scaffolded project's `make check-quality` SHALL run, besides Ruff, mypy and import-linter, the
Meaningfy Semgrep rules, ls-lint and checkmake from the fetched folder, and `make check-all` SHALL run the
same targets. A finding of a gating rule SHALL fail the target; a finding of a report-only rule
SHALL be printed and SHALL NOT fail it. A suppression comment without a reason SHALL fail the
target, whether it is a `nosemgrep` or a `noqa` comment, file-wide or not, in any letter case.

#### Scenario: A gating rule fires
- **WHEN** the package builds a SPARQL query with an f-string
- **THEN** `make check-quality` fails, naming the rule and the catalogue entry

#### Scenario: A report-only rule fires
- **WHEN** only a report-only rule has findings
- **THEN** `make check-quality` prints them and exits 0

#### Scenario: A required Makefile target is removed
- **WHEN** the project's Makefile loses its `test` target
- **THEN** `make check-quality` fails in the checkmake step, naming the target

#### Scenario: A suppression without a reason
- **WHEN** a line carries `# nosemgrep: mfy-dict-as-model` with no reason after it
- **THEN** `make check-quality` fails, naming the line

#### Scenario: A bare suppression
- **WHEN** a line carries `# nosemgrep` with no rule id and no reason
- **THEN** `make check-quality` fails, naming the line

#### Scenario: A file-wide noqa without a reason
- **WHEN** a module carries `# ruff: noqa` with no reason after it
- **THEN** `make check-quality` fails, naming the line

### Requirement: The Semgrep rules cover every package
The Semgrep rules SHALL scan every top-level folder with an `__init__.py` and each package that the
project lists in `EXTRA_PACKAGES`. In the folders that the project names in `SPARQL_BUILDER_PATHS`,
the rule against SPARQL built from strings SHALL only report.

#### Scenario: A finding in the second package
- **WHEN** a project has two top-level packages and only the second breaks a gating rule
- **THEN** `make check-quality` fails, naming the file

#### Scenario: A folder whose job is to build SPARQL
- **WHEN** `SPARQL_BUILDER_PATHS` names the folder that builds a SPARQL query with an f-string
- **THEN** `make check-quality` prints the finding and exits 0

### Requirement: The test rules and the layout check cover the project
The test rules SHALL reach the project's `tests/` folder, so the project SHALL carry its own
`.semgrepignore`. The layout check SHALL fail on a banned module file name and on a missing
required file (harden-checks-and-tests DEC-2, DEC-8 as narrowed by design D-5, DEC-13, design D-38,
D-40).

#### Scenario: A network call in a unit test
- **WHEN** a test under `tests/unit/` calls `requests.get(url)`
- **THEN** `make check-quality` fails, naming the rule and the testing checklist item

#### Scenario: A network call in an integration test
- **WHEN** a test under `tests/integration/` calls `requests.get(url)`
- **THEN** `make check-quality` passes

#### Scenario: A generic module name
- **WHEN** the package holds a file named `utils.py`
- **THEN** `make check-quality` fails in the ls-lint step, naming the file

#### Scenario: A required file is missing
- **WHEN** the project has no `ruff.toml`
- **THEN** `make check-layout` fails, naming `ruff.toml`

#### Scenario: A kebab-case folder
- **WHEN** the project holds `openspec/changes/add-billing-component/`
- **THEN** `make check-layout` passes

### Requirement: The Ruff selection flags the hygiene cases
A scaffolded project's Ruff selection SHALL flag a `requests` call without a timeout, a naive
`datetime`, a bare `except` and a blind `except Exception`, and SHALL hold every Ruff code that a
catalogue entry names as the tool that checks it. `project-setup` SHALL state how an existing project adopts
the wider selection (harden-checks-and-tests DEC-2, DEC-3, issue #215).

#### Scenario: A request without a timeout
- **WHEN** a module calls `requests.get(url)` with no `timeout`
- **THEN** `make lint` fails with `S113`

#### Scenario: A naive datetime
- **WHEN** a module calls `datetime.datetime.now()` with no `tz`
- **THEN** `make lint` fails with `DTZ005`

#### Scenario: A code the catalogue names is not selected
- **WHEN** a catalogue entry names `Ruff PLR2004` and the template's selection does not include it
- **THEN** `make validate` fails in skillery, naming the entry and the code

### Requirement: Vale's styles are pinned, never copied
`quality/vale/` SHALL hold Vale's configuration and a manifest of its external styles, each entry
with its id, repository, tag, licence, the reason it was picked and the mode `report-only`, approved
by the developer; the packages the configuration names and the manifest's ids SHALL be the same set;
the styles SHALL be fetched at their tag and no style file SHALL be committed.

#### Scenario: A style file in the folder
- **WHEN** a file other than the configuration and the manifest lies under `quality/vale/`
- **THEN** `make validate` fails, naming the file

#### Scenario: A style without a licence
- **WHEN** a manifest entry has no licence
- **THEN** `make validate` fails, naming the entry and the field

### Requirement: Vale's styles are pinned by release tag
The pin SHALL be the
release tag, not the 40-character commit that Semgrep's manifest uses, because Vale fetches a
package as the archive its repository publishes per release; a branch name or "latest" SHALL NOT be
a pin. The two manifests are told apart by their tool folder.

#### Scenario: A style without a tag
- **WHEN** a manifest entry has an empty `tag`
- **THEN** `make validate` fails, naming the entry and the field

### Requirement: Only Vale rules marked worth fixing are enabled
Only rules the developer marked worth fixing, from their findings, judged against Meaningfy's voice and not against an external documentation skill (design D-39), SHALL be enabled,
and no Meaningfy-own rule or word list SHALL be added.

#### Scenario: A rule not marked worth fixing
- **WHEN** the developer has not marked a Vale rule worth fixing
- **THEN** the rule is not enabled

### Requirement: Vale's tool test runs locally and skips in CI
Vale's tool test SHALL run locally where Vale is installed and SHALL skip in CI, as the other
tool tests of `quality/` do (activity-test-profiles DEC-4, No-gos; harden-checks-and-tests DEC-6,
DEC-12; design D-8, D-9).

#### Scenario: CI without Vale
- **WHEN** Vale's tool test runs in CI
- **THEN** it is skipped

### Requirement: A type-ignore comment names its code and a reason
A scaffolded project's Ruff selection SHALL flag a `# type: ignore` without an error code
(`PGH003`) and an `Any` in a function signature (`ANN401`). The rule
`mfy-suppression-without-reason` SHALL fail a `# type: ignore[<code>]` comment without a
` -- <reason>`, in any letter case, as it fails a `noqa` or `nosemgrep` comment (strict-typing
DEC-5).

#### Scenario: A blanket ignore
- **WHEN** a module line carries `# type: ignore`
- **THEN** `make lint` fails with `PGH003`

#### Scenario: An ignore with a code and no reason
- **WHEN** a module line carries `# type: ignore[arg-type]`
- **THEN** `make check-quality` fails, naming the line

#### Scenario: An ignore with a code and a reason
- **WHEN** a module line carries `# type: ignore[arg-type]  # -- legacy call, issue #9`
- **THEN** neither `make lint` nor `make check-semgrep` reports it

#### Scenario: Any in a signature
- **WHEN** a function declares a parameter of type `Any`
- **THEN** `make lint` fails with `ANN401`

### Requirement: Ports are proven by one shared suite
A scaffolded project's `make check-port-contracts` SHALL run `scripts/quality/check_port_contracts.py`
over the package and `tests/`.

#### Scenario: A drifted fake
- **WHEN** the fake's `list` returns orders in reverse and the contract asserts insertion order
- **THEN** pytest fails `TestFakeOrderRepository` and passes the real adapter's test class

### Requirement: The port contract check fails on each unproven port
It SHALL fail, printing one `file:line: name: reason` line per finding,
when an `abc.ABC` port named `<Thing>ABC` under an `adapters/` folder has no `<Thing>Contract` class
under `tests/`; when a concrete subclass of the port, the fake included, has no `Test<Subclass>` class
inheriting that contract, unless the line above its class names a decision; or when an exception named
under `Raises:` in a port method's docstring appears in no `pytest.raises` of the contract.

#### Scenario: A port with no contract class
- **WHEN** `adapters/order_repository.py` defines `OrderRepositoryABC` and no `OrderRepositoryContract` exists under `tests/`
- **THEN** the check exits 1, naming the port's file and line

#### Scenario: An implementation with no test class
- **WHEN** `FakeOrderRepository` subclasses the port and no `TestFakeOrderRepository` inherits `OrderRepositoryContract`
- **THEN** the check exits 1, naming the fake

#### Scenario: Two implementations with one name
- **WHEN** two files each define `FakeOrderRepository` as a subclass of the port and one `TestFakeOrderRepository` inherits `OrderRepositoryContract`
- **THEN** the check exits 1, naming both, because the test class cannot show which one it proves

#### Scenario: An exempt real adapter
- **WHEN** the line above `class MongoOrderRepository(OrderRepositoryABC):` is `# no test backend: DEC-4`
- **THEN** the check reports nothing for it

#### Scenario: A named exception never proven
- **WHEN** `get` names `OrderNotFound` under `Raises:` and no `pytest.raises(OrderNotFound)` is in the contract
- **THEN** the check exits 1, naming the exception

### Requirement: The port contract check's exit codes and tier settings
It SHALL
print nothing and exit 0 when it has no finding, and exit 2 when a path cannot be read or parsed. The assurance
profile SHALL list the target as off in Script, advisory in Standard and enforced in Critical
(port-contract-tests DEC-2 to DEC-6).

#### Scenario: A complete tree
- **WHEN** every port has its contract and every implementation its test class
- **THEN** the check exits 0 and prints nothing

### Requirement: A Meaningfy rule cites the owner of what it checks
A Meaningfy Semgrep rule SHALL cite in its message the owner of what it checks: a catalogue entry
id, a testing checklist item, an entry id of `design-by-contract`, or for the suppression rule the
suppression convention of `project-setup`.

#### Scenario: A rule that cites a checklist item
- **WHEN** a rule's message cites testing checklist item 17
- **THEN** the message form is accepted and `make validate` stays green

### Requirement: Rule files end in yaml and the fixture check needs no Semgrep
A rule file SHALL end in `.yaml`; a `.yml` file under `quality/semgrep/` SHALL be refused. The
fixture check SHALL need no Semgrep installation (rules-to-checks DEC-19).

#### Scenario: A fixture check on a machine without Semgrep
- **WHEN** `make validate` runs where Semgrep is not installed
- **THEN** the fixture check still runs and passes for a rule with a good and a bad case

### Requirement: A new Meaningfy rule gates after a trial on a real project
A new Meaningfy Semgrep rule SHALL start in `quality/semgrep/report-only/`, SHALL be run on one real
project, and SHALL move to `quality/semgrep/rules/` only after its findings there were read and the
owner approved the move in the pull request. Only a rule in `rules/` SHALL count as a check that
takes an entry out of review (rules-to-checks DEC-7).

#### Scenario: A rule proven on a real project
- **WHEN** `mfy-test-without-assert` ran report-only on the trial project, its findings were read, and the owner approved the move
- **THEN** it moves to `quality/semgrep/rules/` and testing rule 17's "Checked by" value names it

#### Scenario: A rule not yet proven
- **WHEN** a new rule has not run on a real project
- **THEN** it stays in `report-only/` with an end date, and its entry still counts as reviewed

### Requirement: A report-only Meaningfy rule carries an end date
Every rule under `quality/semgrep/report-only/` SHALL carry an end date in its `metadata`. By that
date it SHALL gate or be removed. `make validate` SHALL fail a report-only rule that has no end date
and one whose end date has passed, naming the rule and the date. External rule sources SHALL NOT
need an end date (rules-to-checks DEC-8).

#### Scenario: No end date
- **WHEN** `mfy-dict-as-model` stays in `report-only/` with no end date in its `metadata`
- **THEN** `make validate` fails, naming the rule

#### Scenario: The end date has passed
- **WHEN** a report-only rule's end date is earlier than today
- **THEN** `make validate` fails, naming the rule and its date

#### Scenario: An external source
- **WHEN** an entry of `quality/semgrep/external.json` has mode `report-only` and no end date
- **THEN** `make validate` stays green

### Requirement: Edge layers carry a lower complexity ceiling
A scaffolded project's `make lint` SHALL run a second Ruff pass, `C901` only, over its
`entrypoints/` and `adapters/` folders with a maximum complexity of 5, beside the project-wide
ceiling of 10 (rules-to-checks DEC-9).

#### Scenario: A branchy adapter
- **WHEN** a function in `adapters/` has a cyclomatic complexity of 6
- **THEN** `make lint` fails with one `C901` line for it

#### Scenario: The same function in a service
- **WHEN** a function in `services/` has a cyclomatic complexity of 6
- **THEN** `make lint` passes

### Requirement: Every feature scenario is bound to a test
A scaffolded project SHALL have a make target, `check-features`, that fails when a scenario of a
`.feature` file under its feature test folder is bound to no test, or a test binds a scenario name
that no `.feature` file holds, printing one line per finding. It SHALL run in the project's full
gates (rules-to-checks DEC-13).

#### Scenario: An unbound scenario
- **WHEN** `tests/feature/example.feature` gains a scenario that no test module binds
- **THEN** `make check-features` fails with one line naming the file and the scenario

#### Scenario: A freshly scaffolded skeleton
- **WHEN** `make check-features` runs on a new skeleton
- **THEN** it passes and prints nothing beyond its result line

### Requirement: The setup manifest describes each release
`quality/setup-manifest.json` SHALL be written by `make bundles` from scaffold runs per archetype and
tier, holding the toolkit version, the pins, the standard files and the hash of each scaffolded
`scripts/quality/` file. A test SHALL fail when it differs from a fresh one, and one when the three
OpenSpec pin values differ.

#### Scenario: The OpenSpec pin raised in one place
- **WHEN** `openspec/openspec-version.txt` is raised and the template's `OPENSPEC_VERSION` is not
- **THEN** the one-value test fails naming the values

#### Scenario: A template changed without regenerating
- **WHEN** a file under `project-setup/assets/templates/quality/` changes and `make bundles` was not run
- **THEN** the freshness test fails naming the manifest

### Requirement: Skillery holds its own Python to the shipped lint and format checks
`make validate` SHALL run `make check-own-code`, which runs `ruff check` and `ruff format --check`
on `tools/`, `skills/` and `tests/`, then the integrity guard with `--settings`. Skillery's CI SHALL
run the same target without failing the job (ADR-0021).

#### Scenario: A new finding in a clean file
- **WHEN** a file outside the list gains a comparison with a magic value
- **THEN** `make validate` fails, naming the file, the line and `PLR2004`

#### Scenario: An unformatted file
- **WHEN** a file in scope is not in the formatter's layout
- **THEN** `make validate` fails and prints `run make format`

#### Scenario: The gate in CI
- **WHEN** `make check-own-code` fails in the CI job
- **THEN** the step is red and the job is green

### Requirement: Skillery's Ruff settings are the scaffold's template
The root `ruff.toml` SHALL be the scaffold's rendered template, differing only in the keys that
`own-code-gate` D-1 lists, and a test SHALL fail on any other difference. A file that fails a rule
SHALL be listed for that rule under its own path, never under a wildcard or a folder, and every
list key SHALL name a tracked file.

#### Scenario: A setting other than the template's
- **WHEN** the root `ruff.toml` sets `line-length = 120`
- **THEN** the settings test fails, naming the key

#### Scenario: A key for a file that is gone
- **WHEN** a listed file is deleted and its key stays
- **THEN** the list test fails, naming the key

### Requirement: A project's lint target checks the format
A scaffolded project's `make lint` SHALL run `ruff format --check` on the package and the tests
after `ruff check`, and on an unformatted file SHALL exit 1 and print `unformatted files: run make
format`. It SHALL NOT change a file.

#### Scenario: An unformatted file in a project
- **WHEN** a scaffolded project holds one unformatted Python file
- **THEN** `make lint` exits 1 and prints `unformatted files: run make format`

#### Scenario: A fresh project
- **WHEN** a project has just been scaffolded
- **THEN** `make lint` exits 0

### Requirement: Skillery type-checks its repository tools
`make check-own-code` SHALL run strict mypy on `tools/`, with the settings of the root `mypy.ini`,
and SHALL NOT type-check `tests/` or `skills/`. A module that fails SHALL be listed in a section of
its own that names the error codes it fails, never under a wildcard, and a test SHALL fail when a
section names no tracked file. mypy and its stub packages SHALL be pinned in
`requirements-quality.txt` only.

#### Scenario: A type error in a module outside the list
- **WHEN** a module of `tools/` with no section gains a function without annotations
- **THEN** `make validate` fails, naming the file, the line and `no-untyped-def`

#### Scenario: A listed module gains an error of another code
- **WHEN** a module listed for `type-arg` gains a function without annotations
- **THEN** `make validate` fails, naming `no-untyped-def`

#### Scenario: A section for a module that is gone
- **WHEN** a listed module is deleted and its section stays
- **THEN** the settings test fails, naming the section

#### Scenario: A test file with a type error
- **WHEN** a file under `tests/` holds a type error
- **THEN** the type check does not report it
