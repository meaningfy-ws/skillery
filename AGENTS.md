# Skillery — Repo Operating Manual

The canonical, CLI-agnostic **Binding** of this repo: it mandates and routes, and carries no reusable
knowledge. `CLAUDE.md` points here and adds only Claude Code guidance.

## What this repo is

A skills/agents/docs catalogue for **Claude Code** only ([retired second CLI](docs/modules/ROOT/pages/environment/opencode-retired.adoc)).
Every artifact is one of six types: Skill (`skills/`), Agent (`agents/`, [template](docs/modules/ROOT/pages/development/agent-template.adoc)),
Doc (`docs/`), Binding (root `AGENTS.md`, `CLAUDE.md`), Mod (`mods/`, [guide](docs/modules/ROOT/pages/development/mods.adoc)), Quality check (`quality/`);
placement is in [`governance.adoc`](docs/modules/ROOT/pages/development/governance.adoc). **A fact belongs to one skill and lives nowhere else.**
Enforced: `AGENTS.md` canonical, `CLAUDE.md` a thin pointer; strict YAML frontmatter; CLI-agnostic skill bodies;
one [`VERSION`](VERSION) and one [`bundles.yaml`](bundles.yaml). Installs come from the `releases` branch, Claude Desktop's from `main`, the default branch
([`releasing.adoc`](docs/modules/ROOT/pages/development/releasing.adoc)).

## Method

The method is [`development/index.adoc`](docs/modules/ROOT/pages/development/index.adoc); this binding mandates it.

- **Change path** ([§3](docs/modules/ROOT/pages/development/index.adoc#3-lifecycle-skills)). One change, one PR. Unsure: this. Breaking for installed users, or a new skill or agent → also a note of at most two pages in that PR. Does not fit one PR → an EPIC in `openspec/changes/` ([spine](docs/modules/ROOT/pages/development/spine.adoc)).
- **Before a merge.** Proof that fits, one independent review, `make validate` green on the head; changed behaviour tried in a real session, because no later step tries it. The owner's yes for a breaking change (a retirement too), an irreversible step or a release.
- **Branches.** Feature branch off `develop`, PR into `develop`; [`meaningfy-release`](skills/meaningfy-release),
  [`meaningfy-git-workflow`](skills/meaningfy-git-workflow) (conventional commits mandatory).
- **Issues.** GitHub closes an issue only from a PR into `main`, the default branch, so whoever merges into `develop` closes the issue by hand.
- **Failure-first.** No skill or agent is written or changed without a recorded failure case.
- **Proven triggers.** A description change ships a positive and a near-miss probe; a behavioural agent change ships a Gherkin scenario in `tests/features/`.
- **Docs in the change.** User docs and a CHANGELOG line; issues via [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/).
- **Done** is [§9](docs/modules/ROOT/pages/development/index.adoc#9-definition-of-done).

## Maintain

- **Skill** ([how](docs/modules/ROOT/pages/development/creating-skills.adoc)): after add, rename, re-bundle, re-describe or facet change run
  `make skill-inventory` ([map](architecture/modules/architecture/pages/catalogue-map.adoc)); declare the six [`facets.yaml`](facets.yaml) facets; keep a `## Boundary & Related Skills` body section.
- **Bundle:** each skill and agent sits in one bundle; run `make bundles`. **Never hand-write `bundles/` or generated files.**
- **Mod:** declared under `mods:`; `make mods`. **Hooks:** intent in [`hooks.yaml`](hooks.yaml) ([doc](docs/modules/ROOT/pages/development/hooks.adoc)).
- **Versioning:** [`VERSION`](VERSION) is the one source.
- **Repository setting:** one key of `skillery-conf.toml`, read through `skillery_conf.py`; absent means its default.
- **Validate:** `make lint` while editing; `make validate` before every PR, plus `make validate-spine` when `openspec/` changes (the CI workflow `validate` is off).

## Working conventions

- Never poll: one background command, wait for its notice.
- Edit with the edit tool, never `sed` or a script; generated files only by their generator.
- Never save effort on understanding (*Diligence*, `guardrails`); tools per activity: `guardrails` (`references/activity-tools.md`).
- Architecture: [`cosmic-python`](skills/cosmic-python). Subagents and context: `guardrails`. State success and failure first: [`test-strategy`](skills/test-strategy).
- **External method skills (`superpowers`) MUST land their artifacts in the spine**, never `docs/superpowers/`; writing-plans is SUPERSEDED by the PLAN ([map](docs/modules/ROOT/pages/development/workflows.adoc#superpowers-spine)).

GitNexus scope in this repo: the code in `tools/`, `tests/` and skills' `scripts/`. This block lives here only (not in
`CLAUDE.md`, a lint check enforces it); re-index with `npx gitnexus analyze --skip-agents-md`, which
leaves both files untouched.

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **skillery**. Delivery runs no `impact` or `detect_changes` at stage start or before the stage commit:

- At planning: each task's `impact({target, direction: "upstream"})` lines (at most ten) are pasted into `tasks.md`; the lead copies a task's lines into its brief; a HIGH or CRITICAL result splits the task as a `D-n` (`epic-delivery`, stage loop, Prepare).
- A new impact run only when a task's scope moves; builders and reviewers run no GitNexus tool.
- Without a lead, the session runs impact once before its first edit and the change check once before its commit, and brings a HIGH or CRITICAL result to the developer.
- Re-index with `npx gitnexus analyze --skip-agents-md`; it leaves this block untouched.
- Never rename with find-and-replace; use `rename`.

Resources, tools and CLI guides: `.claude/skills/gitnexus/`.

<!-- gitnexus:end -->

- **Rules:** this repository's rules for agents are in `docs/rules/`. At the start of an activity, load them with the rulebook skill; change them only through it, by pull request. Preferences and corrections go to the rulebook, never to the CLI's memory; project state goes to the spine and the repository's docs.
