---
kind: rule
id: P-0014
type: preference
strength: default
status: active
scope:
  - activity:skill-authoring
when: a skill needs more guidance or behaviour than its SKILL.md holds
do: keep SKILL.md small and put the additional prose in the skill's resources and the behaviour in its scripts, as the navigator bundle does
instead_of: growing SKILL.md
because: the owner wants the skill that is scanned to stay small
source: 2026-12-19 'the skill scan stay small, but skills can have also resources and scripts if needed, with addiitonal prose or behavour like in navigator bundle'
added: 2026-12-20
approved: 2026-12-20
last_confirmed: 2026-12-20
private: false
---
