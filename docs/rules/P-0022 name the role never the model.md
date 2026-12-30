---
kind: rule
id: P-0022
type: constraint
strength: default
status: active
scope:
  - activity:skill-authoring
when: choosing a model, or writing about one, in a skill, an agent, a workflow, a page, a template, a script or a brief
do: "name the role, never the model: skills/guardrails/assets/role-inventory.json alone states which models are used, where and for what (models, roles, runs), and lists only Opus and Sonnet; to change a model, edit that file, then run make bundles and make skill-inventory; the schemas still accept the other aliases, for other repositories"
supersedes: P-0021
because: a model named in many places cannot be changed in one, and the owner settled on two models
source: 2026-12-30 'lets use only opus and sonnet' and 'we must have a central model usage policy do nto inject meodel specs in any skill, docs, template, etc'
added: 2026-12-30
approved: 2026-12-30
last_confirmed: 2026-12-30
private: false
---
