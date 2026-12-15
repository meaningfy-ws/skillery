## MODIFIED Requirements

### Requirement: EPICs depend on EPICs, never stages on stages
A proposal SHALL name the EPIC it starts after, archived (`Starts after: <id> archived`), or `none`.
No task and no stage SHALL name another EPIC's task or stage: a part that needs another EPIC's output
SHALL be split off as a later EPIC, or the whole EPIC SHALL start after the other is archived. Two
EPICs that edit the same files SHALL both start; the second to land SHALL rebase. The proposal
template SHALL carry the `Starts after:` line (flow-delivery DEC-2, D-1). Where the repository keeps
`openspec/roadmap.yaml`, the shaping session SHALL record each EPIC there with its `starts_after`, the
file SHALL be the order of record, and the proposal's line SHALL agree with it (roadmap-spine DEC-2).

#### Scenario: A stage needs another EPIC's stage
- **WHEN** a planner finds that stage 2 needs the output of stage 3 of another open EPIC
- **THEN** it splits stage 2 into a later EPIC that starts after the other is archived, or sets `Starts after:` for the whole EPIC

#### Scenario: Two EPICs share files only
- **WHEN** two EPICs edit the same skill but neither needs the other's output
- **THEN** both start with `Starts after: none`, and the proposal says the second to land rebases

#### Scenario: The roadmap records the order
- **WHEN** a shaping session slices an initiative into EPICs in a repository with `openspec/roadmap.yaml`
- **THEN** each EPIC gets an entry with its `starts_after`, and each proposal's `Starts after:` line names the same EPICs
