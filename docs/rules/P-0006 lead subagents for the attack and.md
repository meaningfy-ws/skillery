---
kind: rule
id: P-0006
type: preference
strength: default
status: active
scope:
  - activity:planning
when: deriving or gating a PLAN
do: lead subagents for the attack and gate run 1 (one subagent) and for the spec deltas (one subagent) only at LARGE and above; at TINY to MEDIUM do deltas, attack and gate inline; the PLAN is scored once (at TINY, one unscored pass), and the gap check after its revision is always inline and reads only the listed gaps; when the owner asks for subagents, they shape, plan, run gate run 1 and check the gaps at any appetite; keep the decisions and the owner's questions yourself
because: the owner wants planning to move faster
source: 2026-11-15 'act as an leader of subagents to move faster'; 2026-11-22 DEC-3 of skillery-performance-improvement, the owner's answer 'Scale by appetite/risk'; 2026-12-03 'do it with subagents do shapign and planning', made standing on 2026-12-04; 2026-12-25 the owner's choice '1,2,5 now' from the audit of the planning method
added: 2026-11-15
approved: 2026-11-15
last_confirmed: 2026-11-22
private: false
---
