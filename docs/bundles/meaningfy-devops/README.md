# meaningfy-devops

<!-- GENERATED:bundle:summary -->
The operations role: provision and change servers as code (infrastructure-operations), run and deploy stacks (stack-operations), monitor, check daily, answer incidents and back up (service-reliability), and keep access and secrets safe (infrastructure-security); with an interactive devops agent, an unattended watch and an infrastructure reviewer.

All bundles: [which one to install](../README.md).
<!-- /GENERATED -->

## What it is for

Operating Meaningfy's servers and stacks with an agent ([the devops agents](../../environment/devops-agents.md)).

## What you can do

- Change, deploy, resize or retire a server or stack, with a consent card before anything is applied.
- Check the fleet every day and answer alerts at night.
- Get a second reading of an infrastructure change before it runs or merges.

<!-- GENERATED:bundle:reference -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md), [`meaningfy-consulting`](../meaningfy-consulting/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-consulting@meaningfy-skillery
/plugin install meaningfy-devops@meaningfy-skillery
```

## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`infrastructure-operations`](../../../skills/infrastructure-operations/SKILL.md) | Use when you change a server or the infrastructure under the stacks: add a VM, resize, rebuild, retire a service, read a terraform plan or write an ansible role; gives the safe-change protocol with its consent card and the standard templates. | — |
| [`stack-operations`](../../../skills/stack-operations/SKILL.md) | Use when deploying or changing a Docker Compose stack in the stacks repository ("deploy a stack", "roll back", "upgrade postgres"); holds the per-stack minimum and the health-gated deploy. | — |
| [`service-reliability`](../../../skills/service-reliability/SKILL.md) | Use when someone asks "is everything ok" about Meaningfy's servers, runs the daily check-up, says an alert fired or the site is down, opens an incident, writes a postmortem or checks a backup; holds the monitoring, incident and backup standards. | — |
| [`infrastructure-security`](../../../skills/infrastructure-security/SKILL.md) | Use when someone joins or leaves, a secret is rotated or used, or a port may be exposed on Meaningfy infrastructure: access, secrets, exposure rules. | — |

## Agents

| Agent | Type | What it does |
|---|---|---|
| [`devops-engineer`](../../../agents/devops-engineer.md) | `lead` | Sandu the devops engineer changes the infrastructure with a non-devops person, asking consent by card. |
| [`ops-watch`](../../../agents/ops-watch.md) | `scheduled` | Petrica the infra operator watches the infrastructure unattended: runs the daily check-up and answers alerts with allow-listed operations. |
| [`infra-reviewer`](../../../agents/infra-reviewer.md) | `delegated` | Lilia the infrastructure reviewer reviews one infrastructure plan or PR and reports findings and blast radius; read-only. |

## Workflows

| Workflow | Skill | Lead | Phases |
|---|---|---|---|
| DevOps | [`infrastructure-operations`](../../../skills/infrastructure-operations/SKILL.md) | `devops-engineer` | read → triage → check → plan → dry-run → card → apply → verify → record |
<!-- /GENERATED -->
