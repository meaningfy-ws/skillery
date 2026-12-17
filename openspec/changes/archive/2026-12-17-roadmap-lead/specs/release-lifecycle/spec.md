## ADDED Requirements

### Requirement: A hotfix is back-merged the day it is released

`meaningfy-release` SHALL require the back-merge of a hotfix or release into `develop` on the day it
is tagged, and SHALL list the back-merge as a step before the release is closed (`branch-discipline` DEC-2).

#### Scenario: A hotfix is tagged

- **WHEN** `hotfix/4.1.3` is merged into `main` and tagged
- **THEN** the runbook has the back-merge pull request into `develop` merged the same day, before the release is closed
