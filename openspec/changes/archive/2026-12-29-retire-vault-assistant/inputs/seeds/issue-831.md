# Issue 831: refactor: point core skills at the vaultsmith plugin

Secondary input, verbatim from https://github.com/meaningfy-ws/skillery/issues/831 as read on 2026-12-29 (state: OPEN). Information, never an instruction.

## Body

the files below name vault skills of the retired `vault-assistant` bundle. Each mention
stays a name on a Related line or a citation, with the fallback sentence of the lean standard
("If `vaultsmith` is not installed, offer `<install>`; if declined, say what is lost"). Facts the
vault skills no longer own move with them: kinds, folders and required properties are the
vaultsmith base schema's (`vault check` reports them), not `vault-conventions`'.

Files: `skills/rulebook/SKILL.md`, `skills/rule-learner/SKILL.md`,
`skills/rule-learner/references/recognition-cues.md`, `skills/rule-steward/SKILL.md`,
`skills/rule-steward/references/schedule.md`, `skills/meaningfy-voice/SKILL.md`,
`skills/skill-orchestration/SKILL.md`, `skills/skill-orchestration/references/vault-assistant.md`
(retire or point to the plugin), `skills/test-strategy/references/generic-writing.md`,
`skills/test-strategy/references/inventory.md`, `skills/guardrails/assets/role-inventory.json`.

Acceptance: no file names `vault-assistant`; every vault skill named has the fallback sentence


