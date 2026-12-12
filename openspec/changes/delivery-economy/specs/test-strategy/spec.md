## ADDED Requirements

### Requirement: A run that is already paid for is not repeated
`test-strategy` SHALL state three rules beside the gate ladder, once: the seed runs only where
builders will run the selection it records; a seed that passed on the commit being gated is that
commit's unit and feature result, so no other run of those lanes is needed before the full gates;
and the full gates are one `make check-all`, never that and its lanes again by hand (DEC-5, D-8).

#### Scenario: A stage the lead does alone
- **WHEN** no builder will run `make test-changed` in the stage
- **THEN** the rule says not to seed

#### Scenario: A seed on the gated commit
- **WHEN** the seed passed on a commit and nothing changed since
- **THEN** its result stands for the unit and feature lanes and `make test-fast` is not run

#### Scenario: Lanes by hand after the full gate
- **WHEN** `make check-all` passed
- **THEN** `make test-unit` and `make test-feature` are not run on the same commit

## MODIFIED Requirements

### Requirement: The gate ladder names each rung's owner and queue
`test-strategy` SHALL state the gate ladder once, in `references/software.md`. It has four rungs:
the narrow check (the builder, each edit, the edited test file and lint, unqueued); the task gate
(the builder, once per task, the selected tests plus the non-test checks, unqueued except its
fast-lane fallback); the seed (the lead, at stage start, in the background, queued); the full gates
(the lead, once per stage and once after the fix pass, queued; where the repository's merge policy
makes CI the full run, the one after the fix pass is CI's). Heavy lanes SHALL queue where the
project has the queue (`rdf_persistence_test_control.run_queue`, one lock per user); narrow runs and
CI SHALL NOT. The ladder SHALL cite *When a check runs* and not restate it, and `epic-delivery`
SHALL cite the rungs and never restate them (test-gate-ladder DEC-1, DEC-2, DEC-7;
delivery-economy DEC-9).

#### Scenario: A builder's runs
- **WHEN** a builder reads the ladder before editing
- **THEN** it runs the edited test file and lint per edit, and the task gate once per task, and neither takes the queue

#### Scenario: The lead's runs
- **WHEN** a lead starts a stage that builders will follow
- **THEN** the ladder gives it the seed in the background and the full gates once before the PR and once after the fix pass, both through the queue where the project has one

#### Scenario: CI is the full run after the fix pass
- **WHEN** the repository's merge policy is `merge-on: ci` with `ci-lanes: all`
- **THEN** the ladder gives the lead no local full gates after the fix pass

#### Scenario: CI
- **WHEN** CI runs a heavy lane
- **THEN** the ladder says it does not queue

#### Scenario: One home for the rungs
- **WHEN** a reader looks for the rung table in `epic-delivery`
- **THEN** `stage-loop.md` step 2 cites `test-strategy` `references/software.md`, *The gate ladder*, and has no table of its own
