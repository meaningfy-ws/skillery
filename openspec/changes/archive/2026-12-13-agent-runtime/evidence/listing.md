# Proof 2, before: the skill listing of the newest main session

Command: `python3 skills/session-retrospective/scripts/agent_audit.py listing --bundles bundles.yaml`
(counts and names only; no conversation text).

| Field | Value |
|---|---|
| Date | 2026-12-13 |
| Session | 0b1fd809-4188-4975-b20c-945f39bd5277 |
| Model | claude-opus-5-5 |
| Listed with a description | 55 |
| Listed with a name only | 86 |
| Total listed | 141 |
| Characters in the listing | 29983 |

Ours are the skills whose prefix is a bundle name in `bundles.yaml`: 51 of the 141 (27 with a
description, 24 name only).

## Our skills listed without a description (24)

- meaningfy-core: corpus-repository, rule-steward, test-strategy
- meaningfy-building: ci-cd-delivery
- meaningfy-architecture: architecture, formal-reasoning
- meaningfy-consulting: decision-package, executive-communication, semantic-consulting-coach
- vault-assistant: vault-capture, vault-planning, vault-project, vault-resume
- meaningfy-devops: infrastructure-security, service-reliability, stack-operations
- meaningfy-sales: estimation, proposal-writing, sales-accounts, sales-conversations,
  sales-operations, sales-pipeline-custody, sales-qualification
- meaningfy-legal: contract-practice

Note: the session is the lead's own, the newest on this machine at the time of the run; the listing
record is `attachment.type = skill_listing`, whose `content` holds `- name: description` and bare
`- name` lines.
