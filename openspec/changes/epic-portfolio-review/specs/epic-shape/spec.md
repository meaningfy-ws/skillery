## ADDED Requirements

### Requirement: The planner runs a portfolio review apart from shaping and planning
The `epic-planner` SHALL run a portfolio review as its own session kind, loading
`epic-portfolio-review` on demand, and SHALL NOT shape, plan or re-shape an EPIC in that session;
when the person asks for subagents, it SHALL hand each cluster's re-shape to one `general-purpose`
subagent and, after it reported, the planning to a fresh one, both briefed from the skill's cluster
brief (epic-portfolio-review DEC-3, DEC-4, DEC-16).

#### Scenario: A review that finds a cluster to merge
- **WHEN** the person opens a session to review the open EPICs and decides to merge a cluster
- **THEN** the planner applies the decision, writes the cluster's hand-over note, and advises a fresh
  shaping session for the main EPIC instead of re-shaping it

#### Scenario: Asked to re-shape in the review session
- **WHEN** the person asks, in a review session not run with subagents, to re-shape the main EPIC now
- **THEN** the planner refuses and names the hand-over note that starts the shaping session

#### Scenario: Asked for subagents
- **WHEN** the person asks for subagents and decides to merge two clusters
- **THEN** the planner dispatches per cluster a shaping then a planning subagent from the cluster
  brief, never one subagent for both, re-shapes nothing
  itself, and keeps `openspec/roadmap.yaml`, `CHANGELOG.md` and the cross-folder renames
