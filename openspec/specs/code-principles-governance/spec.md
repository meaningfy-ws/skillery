# code-principles-governance Specification

## Purpose
Keep the code-principles standard **single-sourced and enforced**: one catalogue
(`cosmic-python:references/principles-and-anti-patterns.md`) owns the principles, best-practices, and
anti-patterns; every skill, agent, and binding cites entries by id rather than restating them; and the
validator fails the build when single-source-of-authority is broken. Also fixes recurring code defects
(free strings / raw dicts in any layer), positions BDD scenario authoring in the design phase, mandates
component-first organisation with enforced import guardrails for larger projects, and decouples config
consumption from its source.

## Requirements

### Requirement: A single catalogue owns the code principles, best-practices, and anti-patterns

`cosmic-python` SHALL own one catalogue file (`skills/cosmic-python/references/principles-and-anti-patterns.md`)
that is the **single source of authority** for code principles, best-practices, and anti-patterns,
with one exception: the entries on contracts in code (`BP-CONTRACT-AT-PORT`,
`BP-INVARIANT-IN-MODEL`, `BP-COMMAND-QUERY`, `AP-CONTRACT-WEAKENED`) SHALL be owned by the
`design-by-contract` skill, in the same table form. No id SHALL be defined by both skills. Every
other skill, agent, or binding SHALL reference catalogue entries **by their stable id** and SHALL
NOT restate the rule text. The catalogue SHALL name the four seed principles explicitly, including
`design-for-reuse-and-compactness` (contracts-in-code DEC-4; owner decision 10).

#### Scenario: A citer references a rule by id

- **WHEN** `meaningfy-code-review` (or an agent wrapper) needs an architecture or code-quality rule
- **THEN** it cites the catalogue entry id (e.g. `AP-DICT-AS-MODEL`) and does not copy the rule text

#### Scenario: A restated rule is rejected

- **WHEN** the same principle text appears both in the catalogue and verbatim in a citing skill
- **THEN** it is a single-source-of-authority breach and the duplicate is replaced by an id citation

#### Scenario: The compactness principle is present

- **WHEN** the catalogue is reviewed against the seed principles
- **THEN** `design-for-reuse-and-compactness` exists as a named entry, not merely implied by a reuse rule

#### Scenario: A contract entry has one owner

- **WHEN** `BP-COMMAND-QUERY` is looked up
- **THEN** it is defined in `design-by-contract` only, and `cosmic-python` defines no entry with that id

### Requirement: Free strings and raw dicts are rejected in every layer

The catalogue and `meaningfy-code-review` SHALL apply the no-free-strings and prefer-models-over-dicts
rules to **all layers**, including `adapters` and `entrypoints` — not only `models` and `services`.

#### Scenario: A literal structural key in an adapter is flagged

- **WHEN** review encounters a literal dict such as `{"head": {"vars": []}, "results": {"bindings": []}}` in an adapter
- **THEN** it is flagged against `AP-DICT-AS-MODEL` and `AP-DUP-CONST` with a file:line and a fix

#### Scenario: A constant duplicated across sibling files is flagged

- **WHEN** the same structural constants are defined in more than one sibling module
- **THEN** review reports `AP-DUP-CONST` and the fix is to lift them to one shared module and import

### Requirement: New code is surveyed for reuse before it is written

The implement phase SHALL include a survey-&-reuse step: before writing a new file/class, read the
sibling files and search for existing constants, enums, models, and helpers, then decide
reuse / extend / refactor-to-fit. This SHALL be enforced on a surface the harness honours
(the `implementer` agent wrapper) and recorded in `docs/development/workflows.md`.

#### Scenario: Implementer surveys before creating a file

- **WHEN** the `implementer` agent begins a task that adds a new module
- **THEN** it first reads sibling modules and greps for reusable symbols, and reuses or extends them
  rather than redefining equivalents

### Requirement: BDD scenarios are authored in the design phase

`bdd-gherkin` scenario authoring SHALL be a **design-phase** activity producing `.feature` files as a
PLAN artifact that `clarity-gate` can score for coverage; `epic-planning` elicitation SHALL include a
test-scenario / assertion / edge-case interview. Step definitions and production code SHALL remain in
the implement phase.

#### Scenario: Feature scenarios exist before implementation

- **WHEN** an EPIC's PLAN is gated by `clarity-gate`
- **THEN** the authored `.feature` scenarios (with edge cases) are present as a design artifact and
  their coverage is scored, while step definitions are deferred to the implement phase

### Requirement: The validator enforces single-source-of-authority

`tools/repo_lint/lint.py` SHALL fail the build when the single-source-of-authority property is broken:
every `skills/*/SKILL.md` SHALL have a `## Boundary & Related Skills` section; `Related`/`Delegates`
links SHALL be reciprocal; every skill named in an `agents/*.md` list SHALL exist and the agent's skills
SHALL cover the delegations its primary skill declares; ownership claims SHALL be blocking. `make
validate` SHALL also fail when a default workflow file names a skill or agent that is neither in the
catalogue nor in the `skills:` list of a `dependencies.yaml` entry, when such a list holds a
non-kebab name, a name listed in two entries or a name of a `skills/` directory, and when a `mod`
hook binding and the mod's strict rules disagree.

#### Scenario: A skill without a Boundary section fails CI

- **WHEN** the validator runs over a `skills/*/SKILL.md` that has no `## Boundary & Related Skills` section
- **THEN** the build fails with that file named

#### Scenario: A non-reciprocal Related link fails CI

- **WHEN** skill A lists skill B under Related/Delegates but B does not list A
- **THEN** the validator reports the asymmetry and fails the build

#### Scenario: An agent skills list out of step with its skill's delegations fails CI

- **WHEN** an `agents/*.md` primary skill delegates to a skill the agent does not load
- **THEN** the validator reports the misalignment and fails the build

#### Scenario: A workflow file names a missing skill fails CI

- **WHEN** a default workflow file names a skill that is neither in `skills/` nor in a `dependencies.yaml` `skills:` list
- **THEN** `make validate` fails, naming the file and the skill

#### Scenario: A malformed dependency skills list fails CI

- **WHEN** `superpowers` and another entry of `dependencies.yaml` both list `brainstorming` under `skills:`
- **THEN** `make validate` fails, naming the skill and both entries

### Requirement: Larger projects are organised component-first with enforced, groomed guardrails

A larger project SHALL be organised **component-first** (`<root>/<component>/{models,adapters,services,
entrypoints}` plus one inward-looking `core`/`commons` component), never layer-first with components nested
inside layers, and never two layouts in parallel. Component and tier boundaries SHALL be enforced by
import-linter and the contracts SHALL be groomed when components are added/renamed/refactored.

#### Scenario: A component-first layout with core

- **WHEN** a project grows beyond a single small service
- **THEN** each component owns its layers, a `core`/`commons` component is imported by others and imports
  none of them, and `.importlinter` contracts enforce per-component layers + tier hierarchy + commons isolation

### Requirement: Application configuration is consumed decoupled from its source

When a project has settings, code SHALL consume them through typed config classes resolved by an injected
resolver (keyed by field name), never via scattered direct environment reads; projects with no settings skip
this entirely. The principle is mandatory; the `env_property`/`ConfigResolverABC` implementation is a reference.

#### Scenario: Config consumed without knowing the source

- **WHEN** code reads a configuration value
- **THEN** it reads a typed field off a config class (resolver-injected), and the resolver can be swapped
  (e.g. a default resolver in tests) without changing the consumer

### Requirement: The test-data rule has one home
The rule for building model objects in tests SHALL be stated once, in `cosmic-python`'s testing
checklist: polyfactory factories, with a small builder only where a factory cannot express the
object. `project-setup`'s testing setup SHALL keep only the wiring and point to the checklist; it
SHALL NOT restate the TDD/BDD loop, which it cites (test-strategy DEC-9). `polyfactory` MAY still
appear in dependency lists.

#### Scenario: Looking up how to build a test object
- **WHEN** a builder reads `project-setup`'s testing setup for fixture advice
- **THEN** it finds a pointer to the checklist item, and no second rule

#### Scenario: The rule restated elsewhere
- **WHEN** a skill other than the checklist states how to build test objects with polyfactory, outside a dependency list
- **THEN** `make validate` fails, naming the file

### Requirement: Catalogue ids survive a rewrite of the owning skill

A rewrite of `cosmic-python` (the lean standard) SHALL keep every catalogue id with its spelling
and meaning, so that every citer (skills, agents, rule messages) stays true. The clean-code and
SOLID rules SHALL be catalogue entries of their own, one short line each, with ids, so that each
can be tied to the check that enforces it.

#### Scenario: A citer of an existing id after the rewrite

- **WHEN** a Semgrep rule message cites `cosmic-python:AP-DICT-AS-MODEL` after the rewrite
- **THEN** the catalogue still holds `AP-DICT-AS-MODEL` with the same meaning

#### Scenario: A clean-code rule is looked up

- **WHEN** a reviewer looks for the extraction threshold
- **THEN** it finds one catalogue entry, `CC-EXTRACT-THRESHOLD`, with one number, and no second
  threshold anywhere in the skill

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

### Requirement: Every catalogued rule names its checker
The `cosmic-python` skill SHALL record how each of its rules is checked, for every entry of its
catalogue, every rule of its clean-code and SOLID sections and every item of its testing
checklist; the `design-by-contract` skill SHALL do the same for each entry it owns. A record is
one or more of Ruff (with the
rule code), import-linter, a Meaningfy Semgrep rule (with its id), ls-lint or a `make` gate the
project template already has, or "review only, because" followed by the reason. A named Semgrep
rule SHALL exist under `quality/`, and every rule in the gating and the report-only rule folders
of `quality/` SHALL be named by at least one entry; the suppression rule, which checks a
`project-setup` convention, is kept in its own folder and is exempt (harden-checks-and-tests
DEC-2, DEC-3, DEC-15, design D-3, D-6; contracts-in-code DEC-4).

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

#### Scenario: A contract entry names a missing make gate
- **WHEN** the "Checked by" value of `AP-CONTRACT-WEAKENED` names a `make` target the project template does not have
- **THEN** `make validate` fails, naming the entry and the target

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
