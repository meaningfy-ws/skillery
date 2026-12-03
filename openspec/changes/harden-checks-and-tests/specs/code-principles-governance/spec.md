## ADDED Requirements

### Requirement: Every catalogued rule names its checker
The `cosmic-python` skill SHALL record how each of its rules is checked, for every entry of its
catalogue, every rule of its clean-code and SOLID sections and every item of its testing
checklist: one or more of Ruff (with the
rule code), import-linter, a Meaningfy Semgrep rule (with its id), ls-lint or a `make` gate the
project template already has, or "review only, because" followed by the reason. A named Semgrep
rule SHALL exist under `quality/`, and every rule in the gating and the report-only rule folders
of `quality/` SHALL be named by at least one entry; the suppression rule, which checks a
`project-setup` convention, is kept in its own folder and is exempt (harden-checks-and-tests
DEC-2, DEC-3, DEC-15, design D-3, D-6).

#### Scenario: A catalogue entry without a checker
- **WHEN** a catalogue entry has no "Checked by" value
- **THEN** `make validate` fails, naming the entry

#### Scenario: A review-only entry without a reason
- **WHEN** the "Checked by" value of `AP-DUP-VALIDATION` is "review only" with nothing after it
- **THEN** `make validate` fails, naming the entry

#### Scenario: A checker that does not exist
- **WHEN** an entry names the Semgrep rule `mfy-dict-as-model` and no rule file under `quality/` defines that id
- **THEN** `make validate` fails, naming the entry and the rule id

#### Scenario: A rule nothing cites
- **WHEN** `quality/semgrep/rules/` holds a rule id that no catalogue entry, bullet or checklist item names
- **THEN** `make validate` fails, naming the rule id

### Requirement: SPARQL is not built from strings
The catalogue SHALL hold one anti-pattern entry for a SPARQL query built by formatting or
concatenating strings, checked by a Meaningfy Semgrep rule; it is the one entry this change adds
(harden-checks-and-tests DEC-3).

#### Scenario: A query built with an f-string
- **WHEN** a module holds `f"SELECT ?s WHERE {{ ?s rdfs:label '{name}' }}"`
- **THEN** the Semgrep rule reports it, citing the catalogue entry id

#### Scenario: A constant query
- **WHEN** a module holds a SPARQL query as a plain string constant with no interpolation
- **THEN** the rule stays silent

### Requirement: Import contracts are checked on every pull request
A project scaffolded by `project-setup` SHALL fail its architecture check when a top-level
module or subpackage of the root package is listed by no layer of its import-linter contract, or
when an `ignore_imports` or `exhaustive_ignores` entry has no comment line directly above it that
names a recorded decision (an id of the form `DEC-<n>`, `D-<n>` or `ADR-<n>`). A freshly
scaffolded project SHALL pass the check (harden-checks-and-tests DEC-11, design D-11).

#### Scenario: A new component outside every contract
- **WHEN** a pull request adds the subpackage `billing` and no layer in `.importlinter` lists it
- **THEN** `make check-architecture` fails, naming `billing`

#### Scenario: A fresh scaffold
- **WHEN** `make check-architecture` runs on a project just scaffolded, with its `commons` package and `__main__` module
- **THEN** it passes

#### Scenario: An ignored import without a decision
- **WHEN** a pull request adds `loader.services -> api.adapters` to `ignore_imports` with no decision comment above it
- **THEN** `make check-architecture` fails, naming the entry

#### Scenario: An ignored import with a decision
- **WHEN** the line above the entry is `; ADR-7 legacy bridge, removed with the loader rewrite`
- **THEN** the check passes

## MODIFIED Requirements

### Requirement: The testing checklist carries the rules that keep a suite small and quick
The testing checklist of `cosmic-python` SHALL carry, as numbered rules, that every test asserts
something, that no two parametrised cases fall in one equivalence class beyond the required ones,
that a behaviour proven at a lower tier is not proven again at a higher one unless the higher test
runs something real, that a test over the project's threshold carries the `slow` marker, and that
a file of adversarial tests is named by feature. Its rules on shared data and on quarantine SHALL
say that costly set-up is shared only where tests do not change it, and that a skip or expected
failure carries an issue link unless it skips for a tool the machine lacks. It SHALL carry the
stopping rule: a test writer writes the minimal necessary and sufficient set, one test per spec
scenario, error-matrix row or rule branch, adds no case for confidence, and a builder's report
names the case each new test covers. Its rule on rule tables SHALL ask for a positive case per
rule and a negative case per distinct failure branch, rules that fail through one branch sharing
one. Its rule on property-based tests SHALL name stateful tests and Schemathesis with when each
fits, and SHALL say that a property is written instead of the example cases of its invariant,
never on top of them. The checklist SHALL give the source of each added rule once.
The quality checks of `bdd-gherkin` SHALL include that no step joins two actions, and that an
`Examples:` table has one row per equivalence class or boundary, no two rows in one class.
The catalogue entry `BP-COVERAGE-PER-LAYER` SHALL keep its coverage floor and SHALL say that
coverage reports gaps against the scenarios and that no test is added only to raise it.
`test-suite-care` SHALL cite these rules by number and SHALL NOT restate them (test-suite-care
DEC-10; design D-8; harden-checks-and-tests DEC-16, design D-54, D-55; issue #389 items 1 to 3,
6 and 7).

#### Scenario: An audit finds a broken rule
- **WHEN** an audit finds a skipped test with no issue link
- **THEN** the report lists it under "Broken rules" with the rule's number, not the rule's text

#### Scenario: Where to stop
- **WHEN** a builder has written one test for each of the task's three scenarios and two error-matrix rows, and considers a sixth case "for confidence" in the same equivalence class
- **THEN** the stopping rule says not to write it, and the builder's report names the scenario or row of each of the five tests

#### Scenario: Rules that fail through one branch
- **WHEN** four rules of a validation rule set reject their input through the same code path
- **THEN** the table has four positive cases and one shared negative case, plus the test that every rule has a row

#### Scenario: A property and its examples
- **WHEN** a round-trip invariant can only be covered by sampling its input space
- **THEN** one Hypothesis property is written in place of example cases for that invariant, not beside them

#### Scenario: Examples rows in one class
- **WHEN** a `Scenario Outline` has two `Examples:` rows that fall in the same equivalence class
- **THEN** `bdd-gherkin`'s quality check flags the second row

#### Scenario: Coverage below the floor
- **WHEN** a layer's coverage is under 80% and every scenario of the layer has its test
- **THEN** the uncovered code is read as a missing scenario or as dead code, and no test is added only to raise the number
