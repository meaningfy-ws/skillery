# meaningfy-navigator

<!-- GENERATED:bundle:summary -->
Keep Claude Code on the workflow: hooks that guard actions by the workflow's checks, a reminder, a progress line, plan drift warnings and hygiene prompts (Claude Code only, CLI and desktop).

All bundles: [which one to install](../README.md).
<!-- /GENERATED -->

## What it is for

Seeing where the work stands while you work in Claude Code ([using navigator](../../environment/navigator.md)).

## What you can do

- See which change you are on and how far its tasks have got.
- See which workflow step, skills and subagents are running.
- Be told when a workflow step is skipped; a repository may opt in to have guarded actions refused.

<!-- GENERATED:bundle:reference -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-navigator@meaningfy-skillery
```

## Mods

- [`navigator`](../../../mods/navigator/)
<!-- /GENERATED -->
