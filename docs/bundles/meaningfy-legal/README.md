# meaningfy-legal

<!-- GENERATED:bundle:summary -->
The legal role: draft, revise and align contracts and propose clause changes in your own contract repository (contract-practice), with Tolic the lawyer, a lead who works there with you and never sends, signs or registers without your confirmation.

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

Contract work in your own contract repository. It has had no live trial yet.

## What you can do

- Draft, revise or align a contract: start a `lawyer` session (Tolic) in your contract repository.
- Propose clause changes, each on a branch with a pull request you approve.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-legal@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

#### Optional

| Dependency | What it is | Install |
|---|---|---|
| **Overleaf** (optional) | — | a block in `.mcp.json` ([`mcp-setup.md`](../../environment/mcp-setup.md) Step 3) |

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

It needs a checkout of your contract repository, and Node for its `lawyer-refusals` hook: without Node the refusals do not run. The Overleaf MCP server is optional.

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

In your contract repository, start a session with Tolic the lawyer and say what is being agreed and with whom:

```
claude --agent meaningfy-legal:lawyer
```

Tolic asks in one round for what the documents in hand do not answer, then drafts on a branch. The [worked example](../../../skills/contract-practice/SKILL.md#quick-start) shows what you get back: the draft, its open points and the points for a qualified lawyer.

## Worked examples

| To | Type | What happens |
|---|---|---|
| Draft a contract | to Tolic: `Draft the freelance contract for the data-migration mission with our consultant. It mirrors the client addendum we signed last week.` | [`contract-practice`](../../../skills/contract-practice/SKILL.md) asks in one round for what the documents do not say, then drafts on a branch. |
| Propose a clause change | to Tolic: `propose a new clause version` | The clause change goes on a branch with a pull request you approve. |

<!-- GENERATED:bundle:reference -->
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

## Way of working

[`lawyer`](../../../agents/lawyer.md) follows [`contract-practice`](../../../skills/contract-practice/SKILL.md#the-contract-workflow) in the order intake, draft, align, review, negotiate, sign, harvest:

1. **Intake and draft.** You describe the need; the draft is written from your repository's library, with unknowns marked.
2. **Align and review.** The draft is checked against its parent and back-to-back contracts and read whole, and you get the open points and the lawyer-review list.
3. **Negotiate and sign.** The counterparty's changes are sorted and the draft revised. Sending, signing and registering stay yours.
4. **Harvest.** What the contract taught is proposed back to the library.

How work is branched, recorded and reviewed is set by your contract repository, which Tolic reads through [`corpus-repository`](../../../skills/corpus-repository/SKILL.md). The bundle has had no live trial yet. How it chains with sales is in [working across bundles](../../practice/README.md).
