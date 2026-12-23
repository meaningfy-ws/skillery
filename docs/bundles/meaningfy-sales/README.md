# meaningfy-sales

<!-- GENERATED:bundle:summary -->
The commercial role: proposal and offer writing, estimation, and the sales pipeline (daily operations and custody, accounts, qualification, conversations), with a proposal writer and a sales agent.

All bundles: [which one to install](../README.md).
<!-- /GENERATED -->

## What it is for

Commercial work: proposals, estimates and the upkeep of the sales pipelines.

## What you can do

- Write proposals and offers, and estimate work.
- Run the daily grooming of the Odoo sales pipelines ([setting up the sales agent](sales-agent.md)).
- Qualify a lead or score a deal.
- Prepare a sales meeting and its follow-up.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md), [`meaningfy-consulting`](../meaningfy-consulting/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-consulting@meaningfy-skillery
/plugin install meaningfy-sales@meaningfy-skillery
```

### External dependencies

Installing on any machine: [`setup.md`](../../environment/setup.md).

| Dependency | What it is | Install |
|---|---|---|
| **Google Workspace** | Gmail, Drive, Calendar | a block in `.mcp.json` ([`mcp-setup.md`](../../environment/mcp-setup.md) Step 3) |
| **Odoo** | — | a block in `.mcp.json` ([`mcp-setup.md`](../../environment/mcp-setup.md) Step 3) |
| **wondel-ai-skills/meaningfy-sales** | sales and marketing method skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill negotiation hundred-million-offers mom-test obviously-awesome jobs-to-be-done influence-psychology predictable-revenue monetizing-innovation storybrand-messaging one-page-marketing made-to-stick crossing-the-chasm scorecard-marketing --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

Requires `meaningfy-consulting`. The sales agent needs Odoo and its config ([setting up the sales agent](sales-agent.md)). No package document ships with the bundle: after installing, write your offer catalogue from the [example](../../../skills/sales-operations/assets/offer-catalogue.example.md) and name that note in `offer_catalogue` of your `sales-config.yaml` ([setting up the sales agent](sales-agent.md), prerequisites 4 and 5). It says where each package document lives, and the skills read the package from there.

## First use

1. Set up the prerequisites and write your `sales-config.yaml` and offer catalogue, as [setting up the sales agent](sales-agent.md#useful-only-with-its-prerequisites) lists.
2. Run one close day by hand, read-only first: start Costel and say "close day".

   ```
   claude --agent meaningfy-sales:sales-agent
   ```
3. Check that the run note opens with the decisions it needs from you, then [schedule the runs](sales-agent.md#scheduling-the-runs).

<!-- GENERATED:bundle:reference -->
## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`proposal-writing`](../../../skills/proposal-writing/SKILL.md) | Produce the proposal and Statement of Work (SoW) with an explicit in/out scope boundary. | — |
| [`estimation`](../../../skills/estimation/SKILL.md) | A fixed-cost scoping and estimation checklist: work breakdown, PERT-weighted effort, uncertainty ranges and contingency. | — |
| [`sales-pipeline-custody`](../../../skills/sales-pipeline-custody/SKILL.md) | Use when an Odoo deal or lead is placed, moved, starred or checked for rot, or before a sales agent writes to Odoo: the five pipelines, write policy. | — |
| [`sales-accounts`](../../../skills/sales-accounts/SKILL.md) | Use when a company or person must be found, added, profiled or deduplicated in Odoo before any contact is created, or a won client's health reviewed. | — |
| [`sales-qualification`](../../../skills/sales-qualification/SKILL.md) | Use when a Meaningfy deal or lead needs homework, a dossier or qualification ("research this lead", "score this deal on the five Ps"); keeps the Odoo dossier and MEDDPICC. | — |
| [`sales-conversations`](../../../skills/sales-conversations/SKILL.md) | Use when a Meaningfy sales or partner meeting needs a plan, call notes need a follow-up draft, a quiet deal needs a revival email or an objection needs an answer ("prepare my meeting with X"). | — |
| [`sales-operations`](../../../skills/sales-operations/SKILL.md) | Use to run Meaningfy's sales day on its Odoo pipeline: open day, close day, weekly review, working or intake session ("open the sales day", "weekly pipeline review"); writes one run note. | — |

## Agents

| Agent | Type | What it does |
|---|---|---|
| [`proposal-writer`](../../../agents/proposal-writer.md) | `delegated` | Mariana the proposal writer writes a sendable proposal or offer email from client requirements, with estimate and executive framing. |
| [`sales-agent`](../../../agents/sales-agent.md) | `scheduled` | Costel the sales agent keeps Meaningfy's Odoo sales pipelines true and moving, with logged, reversible writes and decision cards. |

## Workflows

| Workflow | Skill | Lead | Phases |
|---|---|---|---|
| Sales (simple) | [`sales-operations`](../../../skills/sales-operations/SKILL.md) | `sales-agent` | research → meet → offer → pipeline |
<!-- /GENERATED -->

## Way of working

- **Every day**: [`sales-agent`](../../../agents/sales-agent.md) runs [`sales-operations`](../../../skills/sales-operations/SKILL.md) and keeps the pipelines through [`sales-pipeline-custody`](../../../skills/sales-pipeline-custody/SKILL.md); you decide and send ([your day and your week](sales-agent.md#your-day-and-your-week)).
- **Per deal**: [`sales-accounts`](../../../skills/sales-accounts/SKILL.md) says who they are, [`sales-qualification`](../../../skills/sales-qualification/SKILL.md) how good the deal is, and [`sales-conversations`](../../../skills/sales-conversations/SKILL.md) prepares the meeting and its follow-up.
- **The offer**: [`proposal-writer`](../../../agents/proposal-writer.md) writes it with [`proposal-writing`](../../../skills/proposal-writing/SKILL.md), taking effort from [`estimation`](../../../skills/estimation/SKILL.md) where the package's pricing basis needs it, you ask for a check or the offer is bespoke.
- **After the yes**: contracts are drafted with the [legal bundle](../meaningfy-legal/README.md).

**Runbook and playbooks:** [the sales runbook](../../practice/ai-sales/sales-runbook.md), [the sales Definition of Done](../../practice/ai-sales/sales-dod.md), the [Sales/Presales playbook](../../practice/ai-sales/playbooks/sales-presales.md) and the [Semantic Layer services](../../practice/ai-sales/semantic-layer-services.md) we can sell. How this bundle chains with the others is in [working across bundles](../../practice/README.md).
