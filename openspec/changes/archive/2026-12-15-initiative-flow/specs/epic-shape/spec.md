## ADDED Requirements

### Requirement: An initiative is shaped and planned on one branch
The EPICs of one initiative SHALL be shaped and planned on one branch, named by
`meaningfy-git-workflow`, that holds spine files only (`openspec/` and the roadmap); each EPIC SHALL still be shaped and planned in
its own fresh session or planner subagent. The branch's pull request SHALL merge, under the
repository's merge policy, only when every PLAN on it is gated and the PLANs have been checked
together. A lone EPIC SHALL be shaped, planned and delivered on its own branch (initiative-flow
DEC-1, DEC-6; X-16).

#### Scenario: Several EPICs in one initiative
- **WHEN** a lead shapes and plans eight EPICs of one initiative
- **THEN** all eight change folders and the roadmap sit on the initiative's branch, which changes no skill, code or doc other than the roadmap, and one pull request carries them

#### Scenario: An EPIC added after the others were gated
- **WHEN** a ninth EPIC is added to the branch after the others passed their gates
- **THEN** the pull request does not merge until that PLAN is gated and the check is run again

#### Scenario: A lone EPIC
- **WHEN** one EPIC is shaped outside any initiative
- **THEN** its shaping, planning and delivery all sit on its own branch

### Requirement: The main session dispatches what a planner subagent cannot
When planners run as subagents, the main session SHALL dispatch the `plan-attacker` and the
`gate-runner` of each LARGE or larger PLAN, because a subagent cannot start another; the planner
subagent SHALL stop after deriving the PLAN and report that the attack and gate run 1 are pending
(initiative-flow DEC-7).

#### Scenario: A LARGE PLAN from a planner subagent
- **WHEN** a planner subagent finishes a LARGE PLAN
- **THEN** it returns without an attack or a gate run, and the main session dispatches both

### Requirement: The PLANs of an initiative are checked together
Before the initiative's pull request merges, the lead SHALL check every PLAN on the branch for a file
two EPICs edit, a definition two EPICs both create and a skill whose summed edits pass its prose
budget; each clash SHALL be fixed in the PLANs and the check SHALL be logged as one line in the
initiative's record (initiative-flow DEC-8, DEC-9).

#### Scenario: Two EPICs create one schema
- **WHEN** the check finds two PLANs that each create the same schema file
- **THEN** one EPIC owns it, the other cites that EPIC's design, and the record gains the line naming both

#### Scenario: Two EPICs edit one file
- **WHEN** two PLANs edit the same skill and neither needs the other
- **THEN** both proposals say the second to land rebases

### Requirement: A change is validated with the pinned OpenSpec
A planner SHALL validate each change with the repository's pinned OpenSpec version and SHALL NOT
rely on a globally installed `openspec` (initiative-flow DEC-12).

#### Scenario: A delta the global CLI accepts
- **WHEN** a requirement carries SHALL only in its second sentence and a newer global CLI accepts it
- **THEN** the pinned CLI rejects it and the planner moves SHALL into the first sentence before the gate
