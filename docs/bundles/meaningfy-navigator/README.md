# meaningfy-navigator

<!-- GENERATED:bundle:summary -->
Keep Claude Code on the workflow: hooks that guard actions by the workflow's checks, a reminder, a progress line, plan drift warnings and hygiene prompts (Claude Code only, CLI and desktop).

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

Seeing where the work stands while you work in Claude Code ([using navigator](navigator.md)).

## What you can do

- See which change you are on and how far its tasks have got.
- See which workflow step, skills and subagents are running.
- Be told when a workflow step is skipped; a repository may opt in to have guarded actions refused.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-navigator@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

Node 23.6 or later. Its archive check in delivery work runs `openspec validate`; install OpenSpec, in a terminal, with `npm i -g @fission-ai/openspec@2.4.2`
(Node 22.20 or later). See [using navigator](navigator.md).

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

Check `node --version`, restart Claude Code after installing, and open a repository with an `openspec/changes/` folder. [What you see](navigator.md#what-you-see) names what reaches you: the progress report, a refusal or warning when a hook acts, and the `/navigator` command.

## Worked examples

| To | Type | What happens |
|---|---|---|
| See why an action was refused | `/navigator` | prints this session's last denial, with its accept line. |
| Run the current phase's checks | `/navigator validate` | runs the gate commands of the current phase. |
| Have guarded actions refused | `/navigator mode strict` | switches the mode for this session. |

<!-- GENERATED:bundle:reference -->
## Mods

- [`navigator`](../../../mods/navigator/)
<!-- /GENERATED -->

## Way of working

Navigator adds no skills of its own: it follows the workflows of the skills you have installed and shows which step you are in. Work as usual; when a step is skipped it says so, and in a repository that opted in to strict mode it refuses the actions that need a passed check. Modes, checks and commands are in [using navigator](navigator.md), its design in [the workflow engine](../../development/workflow-engine.md). The workflows it follows are listed in [working across bundles](../../practice/README.md).
