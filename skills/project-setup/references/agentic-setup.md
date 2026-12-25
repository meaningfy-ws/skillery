# Agentic setup

**D8.** `AGENTS.md` is the one source, CLI-agnostic. `CLAUDE.md` says
"read `AGENTS.md`", imports it with a line `@AGENTS.md` and adds only Claude Code guidance. Both are
regular, committed files: never a symlink either way, never two copies synced by a hook (they drift). Edit only `AGENTS.md`. The scaffolder reports
an existing symlink for reconciliation instead of replacing it.

**Global vs repo (DEC-12).** The global instructions (`~/.claude/CLAUDE.md`) carry the company standard. The repo `AGENTS.md` routes to it, to
the skills and to the spine, and records only repo facts (packages, datastores, archetype, our
libraries); it never restates the standard.

**Thin template.** One pointer line per skill, no pasted rule. *Project
specifics* holds the `Checks` gate table and names the `no-poll-loops` and `quiet-tools` mods of
`meaningfy-core` (no hook of our own). The GitNexus block lives in `AGENTS.md` only
(`make check-bindings`); `make reindex` runs `--skip-agents-md`. **Serena:** `.serena/project.yml`
lists `python`, and `typescript` with `--typescript` or a `frontend/`.

A repository can keep rules for agents of its own, in `docs/rules/`; the folder and the pointer
line it adds to `AGENTS.md` are owned by `rulebook` (`skills/rulebook/references/rule-model.md`,
Repository store). The repository opts in by approving its first rule; do not write the pointer by
hand.

**`.claude/` (D9)** holds optional thin `agents/`, project-specific `skills/` only (never a copied
skillery), and `memory/MEMORY.md`: ≤ 200 lines of stable patterns, key paths and spine pointers, no
session notes or epic detail. The use cases in `architecture/use-cases/` win over it, as
does `openspec/specs/` for a spec no `use-cases.csv` row names; the orientation index of record is `openspec/config.yaml`'s `context:`. Never reintroduce
`.claude/memory/epics/`: EPIC, PLAN and tasks live in `openspec/changes/`.

`.claude/settings.json` is committed and switches AI attribution off for everyone who works in the
repo (the rule is `meaningfy-git-workflow`'s):
`"attribution": { "commit": "", "pr": "", "sessionUrl": false }`. The scaffolder keeps an existing
file and reports one that leaves attribution on: add the block by hand, beside what is there.
