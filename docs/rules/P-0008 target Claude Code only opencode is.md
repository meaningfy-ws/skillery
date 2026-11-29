---
kind: rule
id: P-0008
type: constraint
strength: default
status: active
scope:
  - repo:skillery
when: changing skillery's skills, agents, mods, hooks or docs
do: target Claude Code only; opencode is retired (docs/environment/opencode-retired.md) and a revival is an EPIC
supersedes: P-0007
because: the owner retired the opencode distribution so that skill development is lighter and faster (DEC-6 of retire-opencode-distribution)
source: "2026-11-29 'retire this until future notice'; 2026-11-29 'Supersede: Claude Code only'"
added: 2026-11-29
approved: 2026-11-29
last_confirmed: 2026-11-29
private: false
---
