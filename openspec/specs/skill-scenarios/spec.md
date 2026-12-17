# skill-scenarios Specification

## Purpose

Behavioural evidence for skills: mock scenarios in a fixed folder layout, run by a scenario runner,
compared against stored baselines, with model spend gated by the owner's approvals ledger.

## Requirements

### Requirement: A scenario is a well-formed folder

Each mock scenario SHALL be a folder `tests/scenarios/<bundle>/<methodology>/<id>/` holding
`input/`, `expected.md`, `limits.yaml`, `scenario.yaml` and an executable `score`. `limits.yaml` SHALL
name a pinned model id per role and the structural limits (sessions, workers, review runs) and SHALL
NOT hold a token or money figure. The test suite SHALL fail on a folder that breaks this shape.

#### Scenario: A limits file with a budget

- **WHEN** a scenario's `limits.yaml` holds a key `max_cost_usd`
- **THEN** the layout test fails and names the scenario and the key

#### Scenario: A model alias

- **WHEN** a role in `limits.yaml` names the alias `sonnet` instead of a full model id
- **THEN** the layout test fails and names the role

### Requirement: Each run is recorded from its local transcripts

The runner SHALL start each run as a fresh headless session in an isolated scratch home outside the
repository, and SHALL append one record per run, failed runs included, holding the scenario, the
covered skills, the bundle version, the CLI version, the models per role, the status, the score, the
decisions, the sessions, the workers, the review runs, the tokens per phase, the cost and the approval
id. Tokens SHALL be read from the scratch home's transcripts, not from a telemetry service.

#### Scenario: A run that times out

- **WHEN** a run passes its time limit
- **THEN** a record with status `infra` is appended, no score is given, and the run is charged its
  cap until its cost is known

### Requirement: The copied login is guarded and removed

The copied login SHALL be denied to the session's file tools, SHALL be removed when the run ends, and
any scratch home left by a killed run SHALL be removed at the next run's start. A run whose transcript
holds the login token SHALL be recorded `invalid` and SHALL NOT be uploaded.

#### Scenario: The login after a failed run

- **WHEN** a run ends with an error
- **THEN** the scratch home no longer holds the copied login

### Requirement: A skill change is compared with the previous version's baseline

The compare step SHALL give one verdict per scenario: `PASS`, `FAIL`, `INCOMPARABLE`, `STALE`,
`INSUFFICIENT` or `NO-BASELINE`, over the latest successful runs of the scenario's current content
only. It SHALL give `FAIL` when the median score drops below the baseline's by more than the policy
tolerance, a structural limit is broken, or the median cost rises more than the policy margin over the
baseline median without an owner decision that names the scenario.

#### Scenario: A change raises cost without a decision

- **WHEN** a scenario's median cost rises beyond the margin over its baseline and no decision is cited
- **THEN** the verdict is `FAIL` and names the scenario, the baseline figure and the measured figure

### Requirement: A verdict says what it compares

The compare step SHALL give `INCOMPARABLE` when the model ids or the CLI version differ from the
baseline's, and `INSUFFICIENT` when fewer successful runs than the policy asks exist. A run that
failed for infrastructure reasons SHALL NOT be scored. Each verdict SHALL say which scenario, models
and CLI version it covers.

#### Scenario: The CLI changed

- **WHEN** the candidate runs on another CLI version than the baseline
- **THEN** the verdict is `INCOMPARABLE` and asks for a new baseline under an approval

### Requirement: A baseline changes only by acceptance

A scenario's `baseline.json` SHALL be written only by the accept step, from comparable records with
the policy's number of runs and a `PASS` verdict, or a `FAIL` on cost alone with a cited owner
decision that exists in the change, or `NO-BASELINE` for the first baseline.

#### Scenario: Accepting a failed run

- **WHEN** the accept step is given records whose verdict is `FAIL` on score
- **THEN** it refuses and the baseline is unchanged

### Requirement: Model runs are approved and started locally

No scenario or evaluation SHALL run a model without a dated owner approval, recorded in the running
change's own approvals file, that names the scenario and its models, a per-run cap and a ceiling,
and whose ceiling less the recorded spend covers its estimate. No such run SHALL start in CI on push,
pull request or release.

#### Scenario: No approval for the spend

- **WHEN** the runner is asked to start model runs without a dated approval covering their estimate
- **THEN** it refuses, starts nothing and names the approval it needs and the estimate

#### Scenario: Started in CI

- **WHEN** the runner is started with the environment variable `CI` set
- **THEN** it refuses and starts nothing

### Requirement: Recorded spend and run caps hold under one ceiling

Recorded spend SHALL charge a run that left no record at its full cap. Two runner calls SHALL NOT
spend under the same change at once. Each run SHALL be capped at the smaller of the per-run cap and
the remaining amount.

#### Scenario: A killed run

- **WHEN** a run is killed before its record is written and another run is asked under the same approval
- **THEN** the killed run counts at its full cap against the ceiling

### Requirement: The change's files are the record of its model runs

Every model run of a scenario or an evaluation case SHALL be recorded in a file of the change that
ran it, with its cost and the approval it ran under, and its approval SHALL be a seven-column row of
that change's approvals file. An upload to a tracing service SHALL be a copy: no verdict, spend sum
or approval decision SHALL read from it.

#### Scenario: The tracing service holds fewer runs than the record
- **WHEN** an upload dropped a run that the change's record holds
- **THEN** the verdict and the spend are computed from the record and the run counts

### Requirement: A change lists the scenarios it affects

The runner SHALL list as affected each scenario whose covered skill or agent files, or whose own
folder, differ in content from the hashes in its baseline, and each scenario that has no baseline.

#### Scenario: A covered skill is edited

- **WHEN** a file under a skill that a scenario covers changes
- **THEN** that scenario is listed as affected and the others are not
