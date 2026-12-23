# meaningfy-legal

<!-- GENERATED:bundle:summary -->
The legal role: draft, revise and align contracts and propose clause changes in your own contract repository (contract-practice), with Tolic the lawyer, a lead who works there with you and never sends, signs or registers without your confirmation.

All bundles: [which one to install](../README.md).
<!-- /GENERATED -->

## What it is for

Contract work in your own contract repository. It has had no live trial yet.

## What you can do

- Draft, revise or align a contract: start a `lawyer` session (Tolic) in your contract repository.
- Propose clause changes, each on a branch with a pull request you approve.

<!-- GENERATED:bundle:reference -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-legal@meaningfy-skillery
```

### External dependencies

How to set them up: [`setup.md`](../../environment/setup.md).

| Dependency | What it is | Install |
|---|---|---|
| **Overleaf** | — | a block in `.mcp.json` ([`mcp-setup.md`](../../environment/mcp-setup.md) Step 3) |

## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`contract-practice`](../../../skills/contract-practice/SKILL.md) | Use when drafting, revising or aligning a contract in a contract repository: "draft the freelance contract for this mission", "the client sent back their version", "propose a new clause version". | — |

## Agents

| Agent | Type | What it does |
|---|---|---|
| [`lawyer`](../../../agents/lawyer.md) | `lead` | Tolic the lawyer drafts, revises and aligns contracts and proposes clause changes, each on a branch with a PR the owner approves. |

## Workflows

| Workflow | Skill | Lead | Phases |
|---|---|---|---|
| Contract | [`contract-practice`](../../../skills/contract-practice/SKILL.md) | `lawyer` | intake → draft → align → review → negotiate → sign → harvest |

## Mods

- [`lawyer-refusals`](../../../mods/lawyer-refusals/)
<!-- /GENERATED -->
