# meaningfy-consulting

<!-- GENERATED:bundle:summary -->
The advisory role: semantic-technologies coaching, the Decision Package, and executive communication.

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

Advisory work: winning and scoping a client engagement, and writing for decision makers.

## What you can do

- Think an engagement through with the semantic consulting coach.
- Produce the Decision Package.
- Write a board paper or a client note.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-consulting@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-consulting** | strategy and management skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill good-strategy-bad-strategy high-output-management --agent claude-code --global --yes` |

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

Nothing is required. No package document ships with it: name the package document, or its place, when a skill asks.

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

In a session, put the question you are stuck on in your own words, for example "a government agency wants a free proof of concept before the tender; is it worth it?". [`semantic-consulting-coach`](../../../skills/semantic-consulting-coach/SKILL.md#quick-start) questions it with you and then helps you structure the recommendation.

## Worked examples

| To | Type | What happens |
|---|---|---|
| Think an engagement through | `A government agency wants a free PoC knowledge graph before the tender. Worth it?` | [`semantic-consulting-coach`](../../../skills/semantic-consulting-coach/SKILL.md) asks what a free proof of concept buys and exposes, names the tension and, when you ask, structures a recommendation. |
| Produce the Decision Package | `produce a decision package` | [`decision-package`](../../../skills/decision-package/SKILL.md) first reads the package document and states the deliverable it names; the package then lands at `openspec/decisions/<id>.md`. With no document or no named deliverable it stops. |
| Write a board paper | `Leadership wants to know whether to productise it. Write it up for the board.`, with the facts | [`executive-communication`](../../../skills/executive-communication/SKILL.md) works out what the board decides and believes, then writes answer-first. |

<!-- GENERATED:bundle:reference -->
## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`semantic-consulting-coach`](../../../skills/semantic-consulting-coach/SKILL.md) | Use when someone running a semantic-technologies or data consulting business wants to think through a service-design, pricing, partnering, tender or negotiation decision before committing. | — |
| [`decision-package`](../../../skills/decision-package/SKILL.md) | Produce the Decision Package, the deliverable of a paid consulting stage: recommendation, scope, roadmap, execution brief. | — |
| [`executive-communication`](../../../skills/executive-communication/SKILL.md) | Use when turning rough input into a persuasive executive message: a board paper, proposal, client recommendation or email. | — |
<!-- /GENERATED -->

## Way of working

1. **Think it through** with [`semantic-consulting-coach`](../../../skills/semantic-consulting-coach/SKILL.md); where an engagement stands is described in the [engagement lifecycle](../../../skills/semantic-consulting-coach/references/engagement-lifecycle.md).
2. **Qualify and offer the paid stage** with the [sales bundle](../meaningfy-sales/README.md). Presale is free and produces no deliverable.
3. **Produce the decision package** inside the paid stage, with [`decision-package`](../../../skills/decision-package/SKILL.md), where the package document names one.
4. **Write it for decision makers** with [`executive-communication`](../../../skills/executive-communication/SKILL.md).
5. **Hand off**: its ready-to-contract execution brief leads into a build contract, which is always a separate engagement.

**Runbook and playbooks:** [the advisory runbook](../../practice/ai-consulting/advisory-runbook.md), [the consulting Definition of Done](../../practice/ai-consulting/consulting-dod.md) and the [Technical Consultant playbook](../../practice/ai-consulting/playbooks/technical-consultant.md). How this bundle chains with the others is in [working across bundles](../../practice/README.md).
