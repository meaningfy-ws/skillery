# vault-assistant

<!-- GENERATED:bundle:summary -->
The workflow bundle for people who keep a personal Obsidian vault: set it up (vault-setup), write notes one way (vault-conventions), run projects from charter to archive (vault-project, vault-resume, vault-capture), curate (vault-promote, vault-tidy), and keep a rhythm of plans and a morning note (vault-planning, vault-daily). Needs the external obsidian@obsidian-skills plugin and the company memory.

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

Keeping a personal Obsidian vault with an AI assistant in it ([using vault-assistant](vault-assistant.md)).

## What you can do

- Set up a vault of the Meaningfy shape.
- Run projects from charter to archive.
- Curate your notes.
- Keep a rhythm of plans and a morning note.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install vault-assistant@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

| Dependency | What it is | Install |
|---|---|---|
| **obsidian-skills** | `obsidian@obsidian-skills`: obsidian-markdown, obsidian-bases, obsidian-cli; MIT, [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) | `/plugin marketplace add kepano/obsidian-skills` + `/plugin install obsidian@obsidian-skills` |

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

It needs the `obsidian@obsidian-skills` plugin, Obsidian with its command line and more: [using vault-assistant](vault-assistant.md#useful-only-with-its-prerequisites).

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

1. Set up the [prerequisites](vault-assistant.md#useful-only-with-its-prerequisites).
2. From your owner folder (`obsidian/<you>/`, not inside the vault), type `/vault-setup` and follow it to its final check.
3. Open Obsidian on the `vault/` folder and start your sessions at the vault root.

## Worked examples

In a session at the vault root.

| To | Type | What happens |
|---|---|---|
| Start a project | `vault-project new <name>` | [`vault-project`](../../../skills/vault-project/SKILL.md) runs the charter gate: the project needs a done a third person could check. |
| Curate your notes | `/vault-tidy` | [`vault-tidy`](../../../skills/vault-tidy/SKILL.md) surveys the vault and writes a plan; nothing moves without your yes. |
| Get the morning note | `/vault-daily` | [`vault-daily`](../../../skills/vault-daily/SKILL.md) reads calendar, mail and your to-do list and writes today's note; it drafts replies and sends nothing. |
| Plan the week | `vault-planning plan week` | [`vault-planning`](../../../skills/vault-planning/SKILL.md) puts last week's focus to you, asks for three to five outcomes and records the week. |

<!-- GENERATED:bundle:reference -->
## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`vault-setup`](../../../skills/vault-setup/SKILL.md) | Bootstrap or complete a Meaningfy personal Obsidian vault and its tooling, the way project-setup does for a repository: create the vault layout and its `vault-files/` sibling, the templates for every kind, the vault's agent instructions (`AGENTS.md` with the owner profile and write rules) and the per-CLI permission settings; then guide, per operating system (Windows or Linux), installing Obsidian with its CLI, the external obsidian-skills plugin, sync through Google Drive (Insync) or OneDrive, the company memory's MCP server, mail and calendar connectors, the optional ingestion opt-in and a scheduled daily run; end with a check of every prerequisite. | yes |
| [`vault-conventions`](../../../skills/vault-conventions/SKILL.md) | Meaningfy's note conventions for a personal Obsidian vault: folders, note kinds, links. | — |
| [`vault-project`](../../../skills/vault-project/SKILL.md) | Start or close a project in a Meaningfy Obsidian vault: `new NAME` runs the charter gate; `close PROJECT` archives it after the owner's yes. | — |
| [`vault-resume`](../../../skills/vault-resume/SKILL.md) | Start a work session on one project in a Meaningfy Obsidian vault: read its charter, sessions and tasks and summarise where things stand. | — |
| [`vault-capture`](../../../skills/vault-capture/SKILL.md) | File what matters into one project's files in a Meaningfy Obsidian vault, at session end, as a dated `sessions.md` entry. | — |
| [`vault-promote`](../../../skills/vault-promote/SKILL.md) | Promote a staged note out of `00 Inbox/proposed/` in a Meaningfy Obsidian vault into a project's `artefacts/` or `03 Resources/`: after checking it carries `kind` and every property and section its kind requires, and moving it so every wikilink follows. | yes |
| [`vault-tidy`](../../../skills/vault-tidy/SKILL.md) | Tidy a Meaningfy Obsidian vault on the owner's request: survey it, present a written plan of every move, merge, rename and delete (and every wikilink each affects), and apply the plan only after an explicit yes, moving so links follow. | yes |
| [`vault-planning`](../../../skills/vault-planning/SKILL.md) | Plan and review the owner's objectives in a Meaningfy Obsidian vault across year, quarter (OKRs), month and week. | — |
| [`vault-daily`](../../../skills/vault-daily/SKILL.md) | Write today's morning note in a Meaningfy Obsidian vault (`04 Daily/YYYY-MM-DD.md`, private) from live sources: the calendar, the inbox and sent mail since the previous note, the master to-do list `05 To Do/To-Do.md`, this week's plans: keep the master list current (ticks flow back, waiting-on-replies tracked), and create reply drafts, never sending anything. | yes |
<!-- /GENERATED -->

## Way of working

[Using vault-assistant](vault-assistant.md#the-skills-by-moment) maps each moment to its skill.

- **Daily**: [`vault-daily`](../../../skills/vault-daily/SKILL.md) writes the morning note; [`vault-capture`](../../../skills/vault-capture/SKILL.md) records what happened.
- **Projects**: [`vault-project`](../../../skills/vault-project/SKILL.md) opens and closes them, [`vault-resume`](../../../skills/vault-resume/SKILL.md) picks one up again.
- **Planning**: [`vault-planning`](../../../skills/vault-planning/SKILL.md) for the week and what stands above it.
- **Care**: [`vault-promote`](../../../skills/vault-promote/SKILL.md) and [`vault-tidy`](../../../skills/vault-tidy/SKILL.md).

Every note is written one way, set by [`vault-conventions`](../../../skills/vault-conventions/SKILL.md).
