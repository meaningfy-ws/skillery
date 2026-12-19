# EPIC: Assurance profile per project

**Parents:** seed `inputs/seeds/handover.md` WP 10 (its "Closes" cell is the failure case; the gap table ends at G9); owner decisions 1, 3, 9 of 2026-12-19
**Starts after:** none. Owns `CHECKS` in `project-setup`'s `Makefile.tmpl`; shares `Makefile.tmpl`, `AGENTS.md.tmpl`, `scaffold.sh` and `project-setup/SKILL.md` with `strict-typing` and `test-setup-lanes`: the second to land rebases.

## Why

A one-off script gets the spine, four layers, four test tiers and nine blocking checks; a critical
service gets no more. Five later EPICs add checks only some projects should run. Without a
per-project choice in the repository, each burdens every project or none.

## Appetite

MEDIUM: one new skill and its data, a tier flag and profile in the scaffold, tests, docs.

## Solution outline

- A policy skill `assurance-profile` holds the seed's four rules and the profile format; tiers,
  levels and the five questions are data in its `assets/`.
- One data file, its registry, says per concept who enforces it, its `make` target, and its level
  per tier.
- `scaffold.sh --assurance <tier>` writes `quality-profile.toml`, installs the registry, renders the
  Makefile's `CHECKS` (blocking) and `ADVISORY` (reporting) lines, names the tier in `AGENTS.md`,
  and leaves the spine, layers and test tiers out of a Script skeleton.
- `project-setup`'s interview gains group 3, which cites the skill.
- Reading load: the builder gains one `AGENTS.md` line (Script loses the spine and layer blocks);
  reviewer, checker, lead: no change.

## Key decisions

- **DEC-1** `assurance-profile` is a new `policy` skill in `meaningfy-building` (owner decision 1).
  So: `project-setup` gets the flag, one interview row and the templates, and states no tier fact.
- **DEC-2** The five questions and the derivation (all no: Script; yes to 3 or 5: Critical; else
  Standard) are data, `assets/questions.tsv`; the interview row cites the skill (round 2, 11 and 15).
- **DEC-3** Levels are the seed's table (owner decision 3), plus rows for the four checks it omits:
  bindings enforced everywhere; Semgrep advisory in Script; layout and Makefile hygiene off in
  Script; all enforced above (round 2, 15).
- **DEC-4** The registry is `skills/assurance-profile/assets/tiers.tsv`, one row per concept with
  an enforcer `make`, `tester` or `method`; only `make` rows have a target and reach a Makefile list.
  Because: scripts read it and none copies it; mutation is enforced by the tester, never in a gate.
- **DEC-5** `quality-profile.toml` holds `archetype`, `tier` and `[[override]]` tables (`check`,
  `level`, `reason`, `decision` when lower than the tier). Levels order `off < advisory <
  enforced`; tiers `script < standard < critical`.
- **DEC-6** The scaffold renders the lists once; `make check-all` runs `CHECKS` blocking, then
  `ADVISORY` reporting only. An override after scaffolding edits the profile and moves the target
  by the skill's procedure. Not: `make` reading the profile at run time, since a failed read would
  give an empty, passing gate.
- **DEC-7** The flag is `--assurance`, default `standard`; refused with doc-only, with `--minimal`
  (owner decision 9), and Script with `--ui-tool`, `--test-queue`, `--neo4j` or `--deployable`.
  Not: `--tier`, which `project-setup` already uses for import-linter and test folders.
- **DEC-8** A Script skeleton has no `openspec/`, `.importlinter`, layer folders, `model/`, test-tier
  folders, `MEMORY.md` or CI workflow (its CI checks `openspec/`) (round 2, 15).
- **DEC-9** Without the flag the lists are the Standard column's (today's nine, until later rows
  arrive); doc-only gets them with no profile.
- **DEC-10** The scaffold installs the registry as `scripts/quality/assurance-tiers.tsv`, for the
  guard (EPIC 4) and the profile check (EPIC 9).
- **DEC-11** A later EPIC adds a check by one registry row, one `Makefile.tmpl` target and, when
  the check ships a script, one install line in `scaffold.sh`; it may move its row, since list
  order is row order.
- **DEC-12** In Script the person states one `Done when:` line before the agent starts; the agent
  repeats it in its first reply and the pull request body (round 2, 15).
- **DEC-13** `project-setup`'s edits delete at least as many bytes as they add (round 2, 10): 198
  deleted, 187 added (D-8).
- **DEC-14** Proof: pytest on the scaffold per tier and on both data files, a `@manual` feature for
  a real `make check-all` per tier, three trigger probes, and a paid baseline scenario run as a task
  marked "show the owner before starting" (round 2, 13).
- **DEC-15** Prose stays small (round 2, 11): tier facts are data in `assets/`; the hand-over
  checks and the override rules are enforced by EPICs 4 and 9's checks, so the skill states each in
  one line. Expected later addition: `conformance-and-drift` moves `project-setup`'s gap-assessment
  rubric here (round 2, 10); the Boundary section allows it.

## Rabbit-holes

- TOML in Bash: the scaffold reads only an existing profile's `tier` line, by one fixed pattern.
- `check-quality`, `ci-quick` and `ci-full` stay tier-blind; `check-all` is the gate.
- Existing repositories get warnings only; migration is the modernisation path and EPIC 9.

## No-gos

- The scripts and targets of EPICs 4, 6, 8 and 9; moving the gap-assessment rubric (EPIC 9).
- Changing `--minimal`, the CI templates or doc-only output; a tier for doc-only.
- `make` reading the profile at run time; an automatic re-assessment check.
- Text in `meaningfy-core`, `cosmic-python` or `epic-delivery`; the initiative's shared no-gos.

---

## What Changes

- New `skills/assurance-profile/` (`SKILL.md`, `assets/tiers.tsv`, `assets/questions.tsv`).
- `project-setup`: `scripts/scaffold.sh`; templates `root/Makefile.tmpl`, new `root/quality-profile.toml.tmpl`, `agentic/AGENTS.md.tmpl`; `references/interview.md`; `SKILL.md`.
- Registration and docs: `bundles.yaml`, `README.md`, `skill-orchestration/references/meaningfy-building.md`, `tests/trigger_probes.yaml`, `CHANGELOG.md`.
- Tests: `tests/test_assurance_profile.py`, `tests/test_project_setup_templates.py`, `tests/features/assurance-profile.feature`, one scenario folder.

## Capabilities

### New Capabilities
- `assurance-profile`: the tiers, the registry, the profile file and the rendered gate lists.

### Modified Capabilities

## Impact

- `project-setup`; generated `bundles/`, `.claude-plugin/`, `docs/skill-inventory.md`.
- EPICs 4, 5, 6, 8 and 9 build on DEC-4, DEC-5, DEC-6, DEC-10, DEC-11 and D-10.
