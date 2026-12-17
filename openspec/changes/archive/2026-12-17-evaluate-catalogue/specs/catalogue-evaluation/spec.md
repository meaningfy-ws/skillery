## ADDED Requirements

### Requirement: Each evaluated bundle has an outcome eval suite

Each evaluated bundle SHALL have a suite under `tests/evals/<bundle>/`, in the `claude plugin eval`
case format, with at least one case per key skill. The evaluated bundles are `meaningfy-core`,
`meaningfy-consulting`, `meaningfy-sales`, `meaningfy-architecture`, `meaningfy-building` and
`vault-assistant`. Each skill case SHALL carry one grader for the outcome and one grader
that checks the skill fired.

#### Scenario: A bundle without a suite

- **WHEN** a maintainer looks for the evals of `vault-assistant`
- **THEN** `tests/evals/vault-assistant/` holds its cases, each with an outcome grader and a firing grader

### Requirement: Agent eval cases run the agent's Gherkin

Each agent eval case SHALL name, in a `runs:` line, the scenario of `tests/features/agents/<agent>.feature`
it makes runnable, and SHALL NOT restate that scenario. Each agent SHALL have at least one case that
grades a return and one that grades a refusal. Each case SHALL grade the dispatch, the contract, and
that no tool outside the agent's `tools:` was used.

#### Scenario: An agent case

- **WHEN** the `meaningfy-building` suite runs
- **THEN** each of `epic-planner`, `implementer` and `code-reviewer` is dispatched by at least two cases,
  and each case's `runs:` line names a scenario that exists in that agent's `.feature`

#### Scenario: A reviewer that edits

- **WHEN** a `code-reviewer` case runs and the agent uses `Edit`
- **THEN** the least-privilege grader fails the case and the run is recorded as the agent's failure case

### Requirement: A description change is proven by a trigger set

A change to a skill's description SHALL be measured with a trigger set at `tests/evals/triggers/<skill>.json`
(20 queries, half that should trigger and half near-misses), run through `claude plugin eval` with a
`Skill` firing grader per query, before and after on the same pinned model, 3 runs per query. The
change SHALL ship only if at least 90% of the should-trigger queries fire at a rate of 0.5 or more,
at most 10% of the near-misses do, and the result is not worse than before.
Half of each kind of query SHALL be held out: the description is revised without sight of those
queries, and the change SHALL ship only if the held-out half is not worse than before either.

#### Scenario: A rewrite that misfires

- **WHEN** a rewritten description makes 3 of 10 near-misses fire
- **THEN** the change is revised or reverted, and the near-misses stay in the set

#### Scenario: A rewrite that fits only the queries it was tuned on

- **WHEN** a rewritten description improves on the ten queries its author saw and fires on fewer of
  the held-out should-trigger queries than before
- **THEN** the change is revised or reverted, and the evidence row records both halves

### Requirement: Every revision has a before and after record

Each skill or agent revised by an evaluation batch SHALL have a row in that batch's evidence file with
ten columns: item, posture, change, eval, model, runs, before, after, cost (measured, or marked as an
estimate) and verdict (kept, reverted or handed off).

#### Scenario: A revision that did not help

- **WHEN** an item's score after the change is lower than before
- **THEN** the change is reverted and the evidence row records both scores and the verdict "reverted"

### Requirement: Model runs are approved per batch and started by a person

No evaluation SHALL run on push, pull request or release. Each batch that uses model runs SHALL state
its run count, model and cost estimate before it runs, and SHALL run only after the owner approves
that estimate. A batch SHALL NOT exceed the approved amount: by a cost ceiling, and for trigger runs
also by a run count derived from a measured unit cost.

#### Scenario: A batch would cost more than approved

- **WHEN** a batch reaches its approved amount before finishing
- **THEN** it stops, records a partial result, and asks before continuing
