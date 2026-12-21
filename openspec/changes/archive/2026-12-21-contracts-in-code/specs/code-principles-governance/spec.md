## MODIFIED Requirements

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
