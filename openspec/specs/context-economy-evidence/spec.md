# context-economy-evidence Specification

## Purpose
Keep every claim about the start-up cost of a session, or of a lever that cuts it, tied to a recorded
measurement, and every start-up cut tied to a same-day before-and-after pair. Created by archiving
change `context-economy`, whose evidence folder is the first such record.
## Requirements
### Requirement: Token-cost claims cite a recorded measurement

A claim about what a session start-up or a lever costs in tokens SHALL cite a file under
`openspec/changes/archive/2026-12-17-context-economy/evidence/` or a later change's evidence folder that states its method, its first-call totals
(`cache_creation + cache_read + input`) and what it did not prove.

#### Scenario: A lever is recommended

- **WHEN** a recommendation names a saving, such as connectors off or a path-scoped rule
- **THEN** it points to an evidence file that holds the measured totals and a "Not proven" list

### Requirement: A start-up cut ships with its before-and-after pair

A change that cuts the start-up load SHALL record, in one evidence file, the first-call total of
each variant before and after the cut, measured the same day with the same command, model and
settings, so that the only difference between the two runs of a pair is the cut itself.

#### Scenario: The descriptions are cut

- **WHEN** the listed descriptions are shortened on a branch
- **THEN** the evidence file holds two first-call totals, one loading the base commit's `bundles/` and one
  loading the branch's, and their difference

#### Scenario: A pair differs in more than the cut

- **WHEN** the after run uses another model or another plugin set than the before run
- **THEN** the pair is not a proof and is run again

