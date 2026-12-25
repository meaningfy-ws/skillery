---
kind: rule
id: P-0020
type: parameter
strength: default
status: active
scope:
  - activity:planning
  - activity:building
  - activity:code-review
when: shaping an EPIC, deriving its PLAN, building or reviewing a task
do: "ask as a senior developer, from the repository itself: is it already implemented, where is it really needed, which existing abstraction can be extended or aligned with, what is the smallest change; record the answers, reuse before new code, and flag a new abstraction or duplicate where an existing one would have served"
because: the owner asked that the planner and the implementers act as a senior developer before adding anything
source: 2026-12-25 'The planner skill must act as a senior developer asking whether this has been already implemented and where is this really needed and whether somewhere there is an abstraction that can be extended or aligned to our extended.'
added: 2026-12-25
approved: 2026-12-25
last_confirmed: 2026-12-25
private: false
---
