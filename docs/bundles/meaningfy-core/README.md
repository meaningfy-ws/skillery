# meaningfy-core

<!-- GENERATED:bundle:summary -->
Cross-cutting basics everyone installs: clear technical writing, explanatory-writing craft, the writing antipatterns catalogue, the Meaningfy company voice, the Meaningfy git/PR workflow, agentic guardrails, talking with a person in a session (live-conversation), how to report a skill or agent problem to skillery, your own rules for agents: load, learn and groom them (rulebook, rule-learner, rule-steward), working from a repository of house material by its own rules (corpus-repository), stating and checking how any work succeeds and fails (test-strategy), test-first development, systematic debugging, verification before completion, and finding which skill serves a goal (skill-orchestration).

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

The cross-cutting basics of working with an agent, whatever your role.

## What you can do

- Write documentation, explainers and posts in the company voice ([voice and communication skills](communication.md)).
- Have agents remember how you like your work done ([your rules for agents](rules.md)).
- Commit, branch and open pull requests the Meaningfy way.
- State how a piece of work succeeds or fails, work test-first and debug from the root cause.
- Find which skill serves a goal, or report a skill or agent that did not work.

<!-- GENERATED:bundle:install -->
## Install

Needs no other bundle.

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

#### Required

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |

#### Optional

| Dependency | What it is | Install |
|---|---|---|
| **commit-commands** (optional) | `commit-commands:commit` | plugin command |
| **Langfuse** (optional) | session traces, read by `rule-steward` for rule usage | set `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` on the machine (see `docs/environment/setup.md`) |
| **Langfuse Claude Code plugin** (optional) | records every tool call and turn of a Claude Code session in Langfuse | install the plugin and point it at the Langfuse server with the same keys |
| **Vale** (optional) | the prose linter behind `quality/vale/`, report-only; MIT, [errata-ai/vale](https://github.com/errata-ai/vale) | the release binary on PATH, then `vale sync --config <ini>` for the styles `quality/vale/external.json` pins |
<!-- /GENERATED -->

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

### Optional: have agents remember your rules

1. Your rules are kept in your vault, one note per rule, which you can read and edit in Obsidian. Set `MEANINGFY_VAULT` to the vault root in your shell profile and under `"env"` in `~/.claude/settings.json` ([`setup.md`](../../environment/setup.md#meaningfy-core)).
2. Add the bullet starting "Your own rules" of [`global-prompt.md`](../../environment/global-prompt.md) to `~/.claude/CLAUDE.md`, so that every session loads them.
3. In any repository, work as usual and correct the agent when it does something its way, not yours ("from now on, keep PR descriptions under ten lines"). It drafts the rule for your approval; the [rules Quick Start](rules.md#quick-start) walks through it.

Without a vault, `rulebook` says so once and the session carries on without your rules.

## Worked examples

| To | Type | What happens |
|---|---|---|
| Write documentation | `document this` | [`technical-writing`](../../../skills/technical-writing/SKILL.md) lists the pages the change owes, writes them and has a cold reader check the task-oriented ones (how-to, tutorial, installation manual). |
| Write in the company voice | `write a LinkedIn post for Meaningfy` | [`meaningfy-voice`](../../../skills/meaningfy-voice/SKILL.md) applies the voice and its post profile. |
| Have your way of working remembered | `from now on, no em dashes in anything for clients` | [`rule-learner`](../../../skills/rule-learner/SKILL.md) searches your rules, drafts this one and asks your approval. |
| Commit and open a pull request | `open a pull request` for your change | [`meaningfy-git-workflow`](../../../skills/meaningfy-git-workflow/SKILL.md) names the branch, writes the Conventional Commit and prepares the pull request. |
| Decide how work succeeds | `how do we know this succeeded or failed` | [`test-strategy`](../../../skills/test-strategy/SKILL.md) states success and failure first, then picks the checks. |
| Debug from the root cause | `why does this fail`, with the error | [`systematic-debugging`](../../../skills/systematic-debugging/SKILL.md) reads the error, reproduces it, traces it back and tests one hypothesis. |
| Find the skill for a goal | `which skill for preparing a negotiation?` | [`skill-orchestration`](../../../skills/skill-orchestration/SKILL.md) names the owning skill, the external help and the rule that wins. |
| Report a skill that misbehaved | `report this to skillery` | [`skillery-feedback`](../../../skills/skillery-feedback/SKILL.md) collects the context, removes anything private and shows you the issue before filing. |

<!-- GENERATED:bundle:reference -->
## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`technical-writing`](../../../skills/technical-writing/SKILL.md) | Write clear documentation, explanations, summaries and docstrings, in AsciiDoc/Antora or Markdown. | — |
| [`explanatory-writing`](../../../skills/explanatory-writing/SKILL.md) | Apply explanatory craft so explainer prose reads clearly, with a controlling metaphor. | — |
| [`writing-antipatterns`](../../../skills/writing-antipatterns/SKILL.md) | The genre-conditional catalogue of how writing fails, with a genre map and an inversion matrix. | — |
| [`meaningfy-voice`](../../../skills/meaningfy-voice/SKILL.md) | The Meaningfy voice profile, British English and no em dash, with its profiles for LinkedIn posts and blog articles. | — |
| [`live-conversation`](../../../skills/live-conversation/SKILL.md) | Use when a lead agent talks with a person in a session: reporting a result, asking a question round, proposing a picture to correct, or confirming what it understood. | — |
| [`meaningfy-git-workflow`](../../../skills/meaningfy-git-workflow/SKILL.md) | Meaningfy git and GitHub conventions (Conventional Commits, branch naming, pull-request workflow, dev-environment hygiene). | — |
| [`guardrails`](../../../skills/guardrails/SKILL.md) | Guardrails for agent behaviour: decision bounds, injection defence, subagent dispatch, session hygiene. | — |
| [`skillery-feedback`](../../../skills/skillery-feedback/SKILL.md) | Use when a Meaningfy skill or agent misbehaved, gave wrong guidance, fired when it should not or is missing ("report this to skillery", "we need a skill for X"); says where to report, which form, what context to collect and what never goes in. | — |
| [`rulebook`](../../../skills/rulebook/SKILL.md) | Use in any session when an activity starts and whenever a rule is read, checked or written: load the rules for the activity, cite those applied, check the output. | — |
| [`rule-learner`](../../../skills/rule-learner/SKILL.md) | Use in any session when the owner states how work should be done or corrects the agent ("always", "never"): draft rules from their own words for one approval card. | — |
| [`rule-steward`](../../../skills/rule-steward/SKILL.md) | Use this skill when the weekly review of a Meaningfy vault reaches its rules step, or when the owner asks how their rules are doing: read the window's rule usage from Langfuse, run the lint and the golden examples, review the staged rule candidates, flag rules never loaded, never cited, overridden, violated or stale, propose retire, revise, merge, split, confirm or promote for each, and apply only what the owner approves. | yes |
| [`corpus-repository`](../../../skills/corpus-repository/SKILL.md) | Use when a worker must read, add to or change an external repository of house material: "add this to the repository", "update our house material", "draft from the library". | — |
| [`test-strategy`](../../../skills/test-strategy/SKILL.md) | Use to decide which check answers which question: "how do we know this succeeded or failed", "verification versus validation". | — |
| [`test-driven-development`](../../../skills/test-driven-development/SKILL.md) | Use when you implement a feature, fix a bug, change behaviour or refactor, before you write the production code: it runs the red-green-refactor loop and says when it may be skipped. | — |
| [`systematic-debugging`](../../../skills/systematic-debugging/SKILL.md) | Use when a test fails, a build breaks or behaviour is unexpected, before you change any code: it finds the root cause first through reproduction, evidence and one tested hypothesis at a time. | — |
| [`verification-before-completion`](../../../skills/verification-before-completion/SKILL.md) | Use before you say that work is done, fixed or passing, and before you commit, open a PR or accept a subagent's report: run the command that proves the claim, read its output, then claim. | — |
| [`skill-orchestration`](../../../skills/skill-orchestration/SKILL.md) | Load before answering which skill to use, and whenever a non-Meaningfy skill is used: only it names the owner and the Meaningfy rule that wins. | — |

## Agents

| Agent | Type | What it does |
|---|---|---|
| [`technical-writer`](../../../agents/technical-writer.md) | `lead` | Viorica the technical writer writes and improves documentation with the person, with a cold reader test. |
| [`adversarial-reader`](../../../agents/adversarial-reader.md) | `delegated` | Toma the adversarial reader reads one draft in a named role and reports where it breaks, with quotations; read-only. |

## Workflows

| Workflow | Skill | Lead | Phases |
|---|---|---|---|
| Documentation | [`technical-writing`](../../../skills/technical-writing/SKILL.md) | `technical-writer` | inventory → write → verify → cold-read → publish |

## Mods

- [`no-poll-loops`](../../../mods/no-poll-loops/)
- [`no-shell-edits`](../../../mods/no-shell-edits/)
- [`quiet-tools`](../../../mods/quiet-tools/)
- [`rules-first`](../../../mods/rules-first/)
<!-- /GENERATED -->

## Way of working

These skills sit under the work of every other bundle:

1. **Start**: [`rulebook`](../../../skills/rulebook/SKILL.md) loads your rules for the activity, [`skill-orchestration`](../../../skills/skill-orchestration/SKILL.md) names the skill that owns the goal, and [`test-strategy`](../../../skills/test-strategy/SKILL.md) says how you will know it succeeded.
2. **Do**: for code, [`test-driven-development`](../../../skills/test-driven-development/SKILL.md) and [`systematic-debugging`](../../../skills/systematic-debugging/SKILL.md); for text, [`technical-writing`](../../../skills/technical-writing/SKILL.md) with Viorica the [`technical-writer`](../../../agents/technical-writer.md), [`explanatory-writing`](../../../skills/explanatory-writing/SKILL.md), [`writing-antipatterns`](../../../skills/writing-antipatterns/SKILL.md) and [`meaningfy-voice`](../../../skills/meaningfy-voice/SKILL.md) ([how they fit together](communication.md)).
3. **Finish**: [`verification-before-completion`](../../../skills/verification-before-completion/SKILL.md), then [`meaningfy-git-workflow`](../../../skills/meaningfy-git-workflow/SKILL.md) for the commit and pull request.
4. **Improve**: corrections go to [`rule-learner`](../../../skills/rule-learner/SKILL.md) and the periodic review to [`rule-steward`](../../../skills/rule-steward/SKILL.md); a skill that misbehaves is reported with [`skillery-feedback`](../../../skills/skillery-feedback/SKILL.md).

[`guardrails`](../../../skills/guardrails/SKILL.md) covers what an agent may decide and how subagents are briefed; [`live-conversation`](../../../skills/live-conversation/SKILL.md) how it asks and reports; [`corpus-repository`](../../../skills/corpus-repository/SKILL.md) how it works in an external repository of house material. How the bundles chain is in [working across bundles](../../practice/README.md).
