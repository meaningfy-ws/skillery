---
kind: rule
id: P-0017
type: constraint
strength: default
status: active
scope:
  - activity:planning
when: shaping an EPIC whose starts_after names an EPIC that is not yet archived
do: give the shaped EPIC no PLAN (no design.md, no tasks.md); derive its PLAN once the predecessors are archived
because: an open EPIC carrying a full PLAN before what it builds on exists lets the PLAN go stale; the ruling of 2026-12-21 on the handover documents made three of them stale at once
source: "2026-12-21 the owner's ruling in session, as relayed by the lead: 'a shaped EPIC whose starts_after names an EPIC that is not yet archived carries no PLAN (no design.md, no tasks.md); its PLAN is derived once the predecessors are archived'; approved in the session 2026-12-21"
added: 2026-12-21
approved: 2026-12-21
last_confirmed: 2026-12-21
private: false
---
