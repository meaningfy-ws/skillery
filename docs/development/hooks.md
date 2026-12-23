# Hooks

Hook **intent** is single-sourced in [`inventory.yaml`](../../hooks.yaml) — the machine-readable SSOT.
This README is the human-readable index; it summarises and points, it does not restate every entry.

## Model

Each hook intent has one or more **bindings**, classified on two axes:

- **mechanism** — `git` (CLI-agnostic, one shared implementation via a git-hook manager),
  `ci` (shared PR/Actions check), `agent` (an intent declared for the agent runtime, not projected), or `mod` (a rule inside a Claude Code mod, such as
  navigator's strict mode; Claude Code only).
- **phase** — `quality` (fires on commit/push) or `phase-gate` (fires on workflow transitions:
  pre-apply, pre-PR, archive).

A single intent may carry several bindings (e.g. "clarity ≥9" as both a `ci` PR-check and an
`agent` pre-apply gate). **Provenance** is a source skill *or* an imperative MUST/NEVER rule in a
binding (`AGENTS.md`/`CLAUDE.md`).

## Adoption at setup

`project-setup` projects the inventory into a repo: the shared git/CI config once, and the
agent-hook bindings for Claude Code. How each `mechanism` becomes a concrete, projectable
artifact — the shared pre-commit/CI config and the Claude Code agent bindings — is the
[binding reference](hook-bindings.md).

## Catalogue (63 intents, 73 bindings — full detail in [`inventory.yaml`](../../hooks.yaml))

| Group | Intents | Mechanism (mostly) | Source skills |
|-------|--------:|--------------------|---------------|
| git / quality | 10 | git | meaningfy-git-workflow, guardrails, spec-stewardship, project-setup, epic-planning |
| distribution | 7 | git · agent | this change (drift/parity/version/secret/AGENTS/body-agnosticism) |
| writing / quality | 6 | git · ci | technical-writing, proposal-writing, executive-communication |
| architecture / cosmic-python | 4 | git · ci | cosmic-python, architecture |
| conceptual-modelling / LinkML | 3 | git · agent | conceptual-modelling |
| architecture (ADRs, contracts) | 4 | ci · git | architecture, meaningfy-release |
| GitNexus (stage start, before the stage commit) | 3 | agent · git | the `AGENTS.md` GitNexus block |
| spine phase-gates | 6 | agent · ci | clarity-gate, bdd-gherkin, epic-planning, spec-stewardship |
| code-review phase-gates | 5 | agent · ci | meaningfy-code-review, guardrails |
| meta / agent discipline | 8 | agent | verification-before-completion, memory-systems, guardrails, meaningfy-git-workflow |
| navigator strict mode and role rules | 7 | mod | epic-delivery, spec-stewardship, guardrails |

## Hook mods that reach subagents

These `mod` bindings act on subagents as well as on the session; the code is in `mods/`, the intent
in [`hooks.yaml`](../../hooks.yaml):

- **`no-poll-loops`** denies a sleep loop or a tail wait also when it is wrapped: the script of `bash -c`,
  `sh -c` or `zsh -c` is read as a command, and `env`, `nohup`, `sudo` and shell options are looked
  past (nesting up to four levels). Quoted text of `echo` or `grep` stays allowed.
- **`rules-first`** gives a subagent whose role has an activity in
  [`role-inventory.json`](../../skills/guardrails/assets/role-inventory.json) the rule lines of that
  activity at `SubagentStart`, under `Rules (rules-first):`. Any other subagent gets nothing; the lead
  pastes its rules into the brief (`epic-delivery`, `team-and-briefs.md` item 5). How subagents ran,
  rules included, is counted by `agent_audit.py agents` in `session-retrospective`.
- **The navigator's role rules** apply the same inventory to every tool call:
  `navigator-role-denied-commands` denies a subagent's denied command (the pattern kill always),
  `navigator-role-spawn-model` warns on a spawn with no model or a fork with no reason, and
  `navigator-role-sandbox-bypass` warns on a bypass outside the role's command families. What they
  do and what does not work: [Navigator](../bundles/meaningfy-navigator/navigator.md#the-role-rules).

Highest-leverage: `skill-first-discipline` (load the process skill before build/write/review),
`clarity-gate-before-apply`, `regenerate-no-drift`, `impact-before-edit`, `import-linter-contracts`.
