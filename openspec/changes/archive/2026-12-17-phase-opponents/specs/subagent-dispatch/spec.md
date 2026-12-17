## ADDED Requirements

### Requirement: The reader runs where a methodology skill places a phase read
The adversarial reader SHALL also run where the owning methodology skill's line places a read at a
default workflow phase, whatever the piece's audience (DEC-4). The phase data alone SHALL NOT start
it (DEC-15). The read SHALL run once per workflow run, at the exit of the phase the line names, or
at the last phase the run reaches when the run ends earlier, over the phases covered so far (DEC-13).

#### Scenario: The run ends before the read's phase
- **WHEN** an architecting run stops after `decide`
- **THEN** the read runs at the exit of `decide`, over `use-cases`, `c4` and `decide`

#### Scenario: The how-to cold read is not this reader
- **WHEN** the documentation workflow reaches `cold-read`
- **THEN** the carry-out cold read of `technical-writing` runs, and no adversarial reader is started
  for that phase

### Requirement: A phase read's brief carries the phases' criteria and its inputs
The brief of a phase read SHALL take, for each covered phase, its `criteria.succeeds` and
`criteria.fails` as the criteria, plus the attack lines of the owning skill's Review profile when
it has one (DEC-5). Besides the draft, it SHALL name each input the criteria are read against as a
path, and the reader SHALL open only the draft and those inputs (DEC-16). The findings SHALL go
back to the phase's proponent; the loop's end and the *unread* rule of the existing brief SHALL
apply unchanged.

#### Scenario: A false changelog highlight
- **WHEN** a release's `bump` phase ends with a changelog highlight that states behaviour the
  release does not have, and the brief names the section and the saved list of merged changes
- **THEN** the reader, briefed from the phase's criteria, quotes the highlight as a finding

#### Scenario: A stale passage in a page the inventory lists
- **WHEN** the documentation read runs at the exit of `write` with `docs-owed.md`, the change's
  decisions and the pages it lists as inputs, and a listed page still states the replaced behaviour
- **THEN** the reader quotes the stale passage as a finding against `write`'s `fails` line

#### Scenario: An ADR with one option
- **WHEN** the architecting read runs at the exit of `domain` and an ADR lists a single option and
  no consequences
- **THEN** the reader quotes the ADR against `decide`'s `fails` line

#### Scenario: A brief that names no inputs
- **WHEN** a phase read's brief names a draft and criteria but not the inputs the criteria are read
  against
- **THEN** the reader reads only the draft and lists each criterion it could not check under open
  questions
