# meaningfy-consulting

<!-- GENERATED:bundle:summary -->
The advisory role: semantic-technologies coaching, the Decision Package, and executive communication.

All bundles: [which one to install](../README.md).
<!-- /GENERATED -->

## What it is for

Advisory work: winning and scoping a client engagement, and writing for decision makers.

## What you can do

- Think an engagement through with the semantic consulting coach.
- Produce the Decision Package.
- Write a board paper or a client note.

<!-- GENERATED:bundle:reference -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-consulting@meaningfy-skillery
```

### External dependencies

How to set them up: [`setup.md`](../../environment/setup.md).

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-consulting** | strategy and management skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill good-strategy-bad-strategy high-output-management --agent claude-code --global --yes` |

## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`semantic-consulting-coach`](../../../skills/semantic-consulting-coach/SKILL.md) | Use when someone running a semantic-technologies or data consulting business wants to think through a service-design, pricing, partnering, tender or negotiation decision before committing. | — |
| [`decision-package`](../../../skills/decision-package/SKILL.md) | Produce the Decision Package, the deliverable of a paid consulting stage: recommendation, scope, roadmap, execution brief. | — |
| [`executive-communication`](../../../skills/executive-communication/SKILL.md) | Use when turning rough input into a persuasive executive message: a board paper, proposal, client recommendation or email. | — |
<!-- /GENERATED -->
