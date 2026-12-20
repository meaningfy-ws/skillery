## ADDED Requirements

### Requirement: The lead runs the setup check at an EPIC's start
Where the repository has the target, the lead SHALL run `make check-setup` in Prepare of stage 1,
and in a stage whose sync with `develop` changed `QUALITY_VERSION`. The lead SHALL ask nobody about
drift: the lines go to the PR body and the close report as follow-ups, and the EPIC fixes none.

#### Scenario: Drift found
- **WHEN** the setup check prints a pin behind in stage 1
- **THEN** the line is in the PR body's follow-ups and the stage goes on without a question

#### Scenario: A repository without the target
- **WHEN** the Makefile has no `check-setup` target
- **THEN** the lead skips the step and writes one line saying so in the PR body
