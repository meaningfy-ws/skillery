## MODIFIED Requirements

### Requirement: Behavioural evals run on demand

Skill evals SHALL use `skill-creator` on Claude Code, as shipped, with the agentskills.io trigger
method as the default numbers. The repository SHALL provide a GitHub Actions workflow that runs
`claude plugin eval` for one bundle, started by hand only, with a cost ceiling, a pinned model and no
publication of the report. It SHALL NOT run on push, pull request or release.

#### Scenario: Someone wants evidence for a bundle

- **WHEN** a maintainer starts the eval workflow for `meaningfy-consulting` with a cost ceiling of 5 USD
- **THEN** the suite under `tests/evals/meaningfy-consulting/` runs, stops before exceeding the ceiling, and
  its results are uploaded as an artefact

#### Scenario: A pull request is opened

- **WHEN** a pull request is opened or updated
- **THEN** the eval workflow does not run
