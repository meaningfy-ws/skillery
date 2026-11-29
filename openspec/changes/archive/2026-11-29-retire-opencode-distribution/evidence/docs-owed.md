# Docs owed: retire-opencode-distribution (2026-11-29)

The docs stage was folded into stage 2 (tasks 2.1–2.4), so the user-facing docs are current:

| Doc | State |
|---|---|
| `docs/environment/opencode-retired.md` | new: what was removed, why, the revival release `v3.24.0`, revival is an EPIC |
| `CHANGELOG.md` *Unreleased → Removed* | written for the installer, names the `v3.24.0` pin |
| `AGENTS.md` *Claude Code target*, `README.md` | rewritten for one CLI |
| `docs/environment/{setup-claude,mcp-setup,external-dependencies,context-commands}.md` | moved out of `dual-cli/`, Claude content only |
| `docs/development/*`, the catalogue diagram | swept; the `.svg` was edited by hand, not re-rendered |

Owed, none blocking:

- The release notes of the next MINOR release repeat the CHANGELOG *Removed* entry (`meaningfy-release`).
- `docs/development/hooks.md` says "60 intents, 70 bindings"; `hooks.yaml` holds 64 hooks after
  this change (the count was already stale before it).
- `docs/development/catalogue-architecture.class.svg` is worth a look in a viewer, since it was hand-edited.
