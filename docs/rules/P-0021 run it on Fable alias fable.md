---
kind: rule
id: P-0021
type: parameter
strength: default
status: dropped
scope:
  - activity:planning
when: "starting a shaping or planning session: the epic-planner agent, or a worker a lead starts to shape an EPIC or derive its PLAN"
do: "run it on Fable (alias fable, claude-fable-5-2), as the planner role of the role inventory declares: spawn epic-planner by name with no model, or start the session or worker on Fable; on a harness without Fable, run it on the strongest model that harness offers"
because: the owner asked that the planners and shapers run with Fable
source: 2026-12-25 'can we add a skillery model rule that the planners and shapers be running with Fable?'
added: 2026-12-25
approved: 2026-12-25
last_confirmed: 2026-12-25
retired: 2026-12-30
retired_reason: superseded by P-0022
private: false
---
