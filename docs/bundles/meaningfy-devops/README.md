# meaningfy-devops

<!-- GENERATED:bundle:summary -->
The operations role: provision and change servers as code (infrastructure-operations), run and deploy stacks (stack-operations), monitor, check daily, answer incidents and back up (service-reliability), and keep access and secrets safe (infrastructure-security); with an interactive devops agent, an unattended watch and an infrastructure reviewer.

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

Operating Meaningfy's servers and stacks with an agent ([the devops agents](devops-agents.md)).

## What you can do

- Change, deploy, resize or retire a server or stack, with a consent card before anything is applied.
- Check the fleet every day and answer alerts at night.
- Get a second reading of an infrastructure change before it runs or merges.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md), [`meaningfy-consulting`](../meaningfy-consulting/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-consulting@meaningfy-skillery
/plugin install meaningfy-devops@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-consulting** | strategy and management skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill good-strategy-bad-strategy high-output-management --agent claude-code --global --yes` |
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

Requires `meaningfy-consulting`. It needs the two infrastructure repositories checked out side by side and a `bw` session ([the devops agents](devops-agents.md)). Infrastructure changes are specified in the `openspec/` spine of `infrastructure-stacks` ([`change-shapes.md`](../../../skills/infrastructure-operations/references/change-shapes.md)): install OpenSpec, which needs Node 20.19 or later (npm `engines`), in a terminal: `npm i -g @fission-ai/openspec@1.4.1`


<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

Check out `infrastructure-stacks` with `cloud-infrastructure` beside it, unlock your Vaultwarden session, start Sandu in `infrastructure-stacks` and say what you need:

```
claude --agent meaningfy-devops:devops-engineer
```

Nothing is applied until you answer yes on the consent card. The full steps are in [the devops agents](devops-agents.md#interactive-sessions-devops-engineer).

## Worked examples

| To | Type | What happens |
|---|---|---|
| Change a stack | to Sandu: `<stack> ran out of memory last night and took the server down. Make it not happen again.` | [`infrastructure-operations`](../../../skills/infrastructure-operations/SKILL.md) reads the state, proposes a plan, dry-runs it and waits for your yes on the consent card. |
| Run the daily check-up by hand | `claude --agent meaningfy-devops:ops-watch "daily check-up"` | [`ops-watch`](../../../agents/ops-watch.md) checks the fleet and reports; it needs what [its runtime contract](devops-agents.md#the-unattended-watch-ops-watch) lists. |
| Get a second reading | nothing: for a non-trivial change the engineer asks for it | [`infra-reviewer`](../../../agents/infra-reviewer.md) reads the plan, and again the branch, and its report is posted on the pull request before you decide to merge. |

<!-- GENERATED:bundle:reference -->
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

## Way of working

- **A change you ask for**: [`devops-engineer`](../../../agents/devops-engineer.md) follows [`infrastructure-operations`](../../../skills/infrastructure-operations/SKILL.md) from reading the state to recording what was done, using [`stack-operations`](../../../skills/stack-operations/SKILL.md) for stacks and [`infrastructure-security`](../../../skills/infrastructure-security/SKILL.md) for access and secrets.
- **A second reading**: [`infra-reviewer`](../../../agents/infra-reviewer.md) reviews the change before it runs or merges.
- **While nobody is there**: [`ops-watch`](../../../agents/ops-watch.md) runs the daily check-up and answers alerts with [`service-reliability`](../../../skills/service-reliability/SKILL.md); [setting up the watch](devops-agents.md#the-unattended-watch-ops-watch).

Runbooks for your servers and stacks live in the infrastructure repositories, not here. How this bundle chains with the others is in [working across bundles](../../practice/README.md).
