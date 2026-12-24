## ADDED Requirements

### Requirement: The report writes a time table per EPIC, stage and role

`epic_report.py` SHALL write `time.tsv` with one row per EPIC, phase with role, and stage, giving the
hours of model time, tool time, waiting on a question and idle before a prompt. An EPIC SHALL have
one id in it, whatever folder its sessions ran in and whether its id carries an archive date.

#### Scenario: One EPIC seen under two folders and a dated id

- **WHEN** the digest holds events of one EPIC from two repository names, one under its dated archive id
- **THEN** `time.tsv` holds them under the one undated id

#### Scenario: Time is split by kind

- **WHEN** a stage holds a model call, a Bash call, a question and a prompt after a gap
- **THEN** its row gives each duration in its own column
