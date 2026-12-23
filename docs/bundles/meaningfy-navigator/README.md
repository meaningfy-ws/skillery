# meaningfy-navigator

<!-- GENERATED:bundle:summary -->
Keep Claude Code on the workflow: hooks that guard actions by the workflow's checks, a reminder, a progress line, plan drift warnings and hygiene prompts (Claude Code only, CLI and desktop).

All bundles: [which one to install](../README.md).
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

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-navigator@meaningfy-skillery
```
<!-- /GENERATED -->

## Prerequisites

Node 23.6 or later. Its archive check in delivery work runs `openspec validate`, which [`meaningfy-building`'s prerequisites](../meaningfy-building/README.md#prerequisites) install. See [using navigator](navigator.md).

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
