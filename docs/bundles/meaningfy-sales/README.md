# meaningfy-sales

<!-- GENERATED:bundle:summary -->
The commercial role: proposal and offer writing, estimation, and the sales pipeline (daily operations and custody, accounts, qualification, conversations), with a proposal writer and a sales agent.

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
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

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-consulting@meaningfy-skillery
/plugin install meaningfy-sales@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

| Dependency | What it is | Install |
|---|---|---|
| **Google Workspace** | Gmail, Drive, Calendar | a block in `.mcp.json` ([`mcp-setup.md`](../../environment/mcp-setup.md) Step 3) |
| **Odoo** | — | a block in `.mcp.json` ([`mcp-setup.md`](../../environment/mcp-setup.md) Step 3) |
| **wondel-ai-skills/meaningfy-sales** | sales and marketing method skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill negotiation hundred-million-offers mom-test obviously-awesome jobs-to-be-done influence-psychology predictable-revenue monetizing-innovation storybrand-messaging one-page-marketing made-to-stick crossing-the-chasm scorecard-marketing --agent claude-code --global --yes` |

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-consulting** | strategy and management skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill good-strategy-bad-strategy high-output-management --agent claude-code --global --yes` |
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |

Google Workspace and Odoo serve the sales agent; [writing your first proposal](#write-your-first-proposal) needs no Odoo connection.
<!-- /GENERATED -->

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## Write your first proposal

This needs no Odoo connection and no sales agent setup. It needs no offer catalogue either: give the package document's path or paste it. With a catalogue, `proposal-writing` finds the document itself.

Have ready:

- the client's requirements;
- the package document, pasted or as a path, when the offer is a package: the price and its basis come only from it. For a bespoke offer, the price comes from you;
- the form you want, a formal proposal or a proposal email;
- the name of the file for the draft.

The client is past presale: they ask what to do first and why, not whether this is relevant to them. Then, in a Claude Code session, type for example:

```
use the proposal-writer agent to write a <formal proposal or proposal email> for <client>: <their requirements>. The package document is at <path>. Put the draft in <file>.
```

[`proposal-writer`](../../../agents/proposal-writer.md), with [`proposal-writing`](../../../skills/proposal-writing/SKILL.md), comes back with one of two things: the questions it needs answered, each with a recommended answer and no draft; or, in your file, the proposal draft (with its Statement of Work, the SoW) or the email, with the scope (in and out), the price and its source, the executive summary, the estimate where one was run, and the report of an adversarial reader. Nothing is sent to the client.

The company-style PDF is not built yet.

## Prerequisites

Requires `meaningfy-consulting`. The sales agent needs Odoo and its config ([setting up the sales agent](sales-agent.md)). No package document ships with the bundle: after installing, write your offer catalogue from the [example](sales-agent.md#your-offer-catalogue) and name that note in `offer_catalogue` of your `sales-config.yaml` ([setting up the sales agent](sales-agent.md), prerequisites 4 and 5). It says where each package document lives, and the skills read the package from there.

## First use

1. Set up the prerequisites and write your `sales-config.yaml` and offer catalogue, as [setting up the sales agent](sales-agent.md#useful-only-with-its-prerequisites) lists.
2. Run one close day by hand: start Costel and say "close day". It writes to Odoo and may make mail drafts and calendar holds without guests; each is logged in the run note with its old value, so it can be reversed, and nothing is sent or deleted.

   ```
   claude --agent meaningfy-sales:sales-agent
   ```
3. Check that the run note opens with the decisions it needs from you, then [schedule the runs](sales-agent.md#scheduling-the-runs).

## Worked examples

In a Claude Code session, type the sentence with your own names and facts.

| To | Type | What happens |
|---|---|---|
| Estimate work | `estimate this engagement`, with its parts of work | [`estimation`](../../../skills/estimation/SKILL.md) gives each part a three-point effort, adds contingency and lists the assumptions and exclusions; never the price of a package. |
| Run the sales day | `open the sales day` | [`sales-operations`](../../../skills/sales-operations/SKILL.md) works the Odoo pipeline and writes one run note. |
| Qualify or score a deal | `Score the Acme Data deal; we had the discovery call yesterday.` | [`sales-qualification`](../../../skills/sales-qualification/SKILL.md) reads the deal and the call notes, fills MEDDPICC with each element sourced or open, scores the five Ps and names the next step. |
| Prepare a meeting | `Prepare tomorrow's call with the head of data at Acme Pharma; we met at the data summit.` | [`sales-conversations`](../../../skills/sales-conversations/SKILL.md) reads the dossier and the person's profile and fills a meeting plan: the commitment to ask for, an insight and calibrated questions. |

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

### From lead to contract

Type each sentence in a Claude Code session, with your own names and facts. Presale is the only free stage: anything that produces a deliverable is sold. Steps 1 to 3 need Odoo; the draft in step 3 also needs Google Workspace and `second_sender` in your `sales-config.yaml`; step 7 needs the [sales agent set up](sales-agent.md).

1. **Record the person.** Type `Add Anna Schmidt, head of data at Acme Pharma, whom we met at the data summit.` You get the contact, found or added after a search of Odoo, or a decision card when the match is not clear. A name with nothing agreed stays a lead; a meeting held or agreed, a reply that shows interest or an agreed follow-up makes it an opportunity ([`sales-accounts`](../../../skills/sales-accounts/SKILL.md), [`sales-pipeline-custody`](../../../skills/sales-pipeline-custody/SKILL.md)).
2. **Qualify.** Type `research this lead`, or `Score the Acme Data deal; we had the discovery call yesterday.` You get a dossier in the Odoo record, as deep as its stage needs. A new lead gets a short one: summary, lead source, pain hypothesis, one question that would qualify it, a provisional attention score and the next step. Later stages get the full one, with each MEDDPICC element sourced or open and the five Ps score ([`sales-qualification`](../../../skills/sales-qualification/SKILL.md)).
3. **Meet.** Type `Prepare tomorrow's call with the head of data at Acme Pharma.` You get a one-screen plan as an internal note on the deal. Afterwards give your call notes; a follow-up is drafted the same day in Gmail, never sent ([`sales-conversations`](../../../skills/sales-conversations/SKILL.md)).
4. **Decide the next move.** Type `use semantic-consulting-coach: we had the first call with <client>, and this was said: <notes>. Should we stop, go deeper or propose the paid stage?` The choice is de-prioritise, deepen discovery or introduce the paid stage ([`semantic-consulting-coach`](../../../skills/semantic-consulting-coach/SKILL.md)); a client who already knows what they want built goes direct to build, separately scoped.
5. **Offer.** Type `use the proposal-writer agent to write a <formal proposal or proposal email> for <client>: <their requirements>. The package document is at <path>. Put the draft in <file>.` You get the draft, or the questions it needs answered first; you send it ([writing your first proposal](#write-your-first-proposal)).
6. **Contract.** After the client's yes, with the [legal bundle](../meaningfy-legal/README.md) installed, start `claude --agent meaningfy-legal:lawyer` in your contract repository and type `Draft the contract for <client>: <what was agreed>.` Tolic asks in one round for what the documents do not answer, then drafts on a branch; signing and sending stay yours.
7. **Record won or lost.** A deal of your own client is won when the contract is signed, not at the yes; a tender when it is awarded and signed, a framework work order when the order is signed, and a partner's client already when a discovery workshop is agreed. Then, in the run note, write `Owner: Acme Data is won`; write `lost` at any time. The next run applies it ([answering the agent](sales-agent.md#answering-the-agent), [`sales-pipeline-custody`](../../../skills/sales-pipeline-custody/SKILL.md)).

**Runbook and playbooks:** [the sales runbook](../../practice/ai-sales/sales-runbook.md), [the sales Definition of Done](../../practice/ai-sales/sales-dod.md), the [Sales/Presales playbook](../../practice/ai-sales/playbooks/sales-presales.md) and the [Semantic Layer services](../../practice/ai-sales/semantic-layer-services.md) we can sell. How this bundle chains with the others is in [working across bundles](../../practice/README.md).
