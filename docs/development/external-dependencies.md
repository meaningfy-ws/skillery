# External-dependency register

**Audience: skillery contributors** — checking or recording an external dependency before
referencing it from a skill or bundle. Not install documentation: an installer following
[`setup.md`](../environment/setup.md) already gets the correct command; come here to double-check
what a dependency is, or to add a new dependency's row.

First-party artifacts (`skills/`, `agents/`, every bundle) ship from this repository, so they are
*not* in this register. This page covers the **external boundary**: third-party plugins,
skill-packs and MCP servers the catalogue references but cannot generate (DEC-11).

The two dependency tables below are generated from [`dependencies.yaml`](../../dependencies.yaml):
to add or change a row, edit its entry there and run `make skill-inventory`.

## External skill-packs / plugins

<!-- GENERATED:dependencies:plugins -->
| Dependency | Used by | Claude install |
|---|---|---|
| **superpowers** (optional, for contributors (writing-skills, brainstorming, review and subagent harness skills); switch it off otherwise, since three wrappers in meaningfy-core carry the same skill names) | contributors only (optional): `writing-skills` | plugin marketplace |
| **ponytail** (laziness/YAGNI discipline) | project-setup routing, CLAUDE.md | plugin marketplace |
| **stream-coding** (doc-first method) | clarity-gate, cosmic-python (external method) | plugin / repo skill |
| **commit-commands** (`commit-commands:commit`) | meaningfy-git-workflow | plugin command |
| **OpenSpec** (`@fission-ai/openspec`, the spine engine + `/opsx:*`) | the spine (project-setup, epic-planning, spec-stewardship) | `npm i -g @fission-ai/openspec@1.4.1`; `openspec update --tools claude` |
| **obsidian-skills** (`obsidian@obsidian-skills`: obsidian-markdown, obsidian-bases, obsidian-cli; MIT, [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills)) | every `vault-*` skill (mandatory for `vault-assistant`) | `/plugin marketplace add kepano/obsidian-skills` + `/plugin install obsidian@obsidian-skills` |
| **code-review** (read-only PR-review *runner*) | optional pair for `meaningfy-code-review` | `/plugin install code-review@claude-plugins-official` |
| **clingo** (the answer-set (ASP) solver run by formal-reasoning for finite rule sets; MIT, [potassco/clingo](https://github.com/potassco/clingo); its scripts need Python >= 3.11) | formal-reasoning (`scripts/run_rules.py`, `scripts/check_env.py`) | pip, as [the architecture bundle page](../bundles/meaningfy-architecture/README.md#reasoning-engines-for-formal-reasoning-optional) says |
| **SWI-Prolog** (the Prolog engine (`swipl`, with tabling) run by formal-reasoning for closure and competency questions; BSD-2-Clause, [swi-prolog.org](https://www.swi-prolog.org); its scripts need Python >= 3.11) | formal-reasoning (`scripts/run_rules.py`, `scripts/check_env.py`) | a system package per OS, as [the architecture bundle page](../bundles/meaningfy-architecture/README.md#reasoning-engines-for-formal-reasoning-optional) says |
| **Langfuse** (session traces, read by `rule-steward` for rule usage) | rule-steward (`rules.py stats`) | set `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` on the machine (see `docs/environment/setup.md`) |
| **Langfuse Claude Code plugin** (records every tool call and turn of a Claude Code session in Langfuse) | rule-steward (the only capture of rule usage; the catalogue ships no hook) | install the plugin and point it at the Langfuse server with the same keys |
| **Semgrep** (the static-rule engine that runs the Meaningfy rules of `quality/semgrep/`; LGPL-2.1, [semgrep/semgrep](https://github.com/semgrep/semgrep)) | project-setup templates (`make check-semgrep`), `quality/semgrep/`, `tests/test_quality.py` | pip, from `requirements-quality.txt` (skillery) or `make quality-tools` (a project) |
| **ls-lint** (the file-name linter behind `quality/ls-lint/`; MIT, [loeffel-io/ls-lint](https://github.com/loeffel-io/ls-lint)) | project-setup templates (`make check-layout`), `quality/ls-lint/`, `tests/test_quality.py` | the release binary on PATH (skillery, by hand) or `make quality-tools` (a project, checked against `scripts/quality/tools.sha256`) |
| **checkmake** (the Makefile linter behind `quality/checkmake/`; MIT, [checkmake/checkmake](https://github.com/checkmake/checkmake)) | project-setup templates (`make check-makefile`), `quality/checkmake/`, `tests/test_quality.py` | the release binary on PATH (skillery, by hand) or `make quality-tools` (a project, checked against `scripts/quality/tools.sha256`) |
| **Vale** (the prose linter behind `quality/vale/`, report-only; MIT, [errata-ai/vale](https://github.com/errata-ai/vale)) | technical-writing (the `verify` phase of the documentation workflow), `quality/vale/`, `tests/test_quality.py` | the release binary on PATH, then `vale sync --config <ini>` for the styles `quality/vale/external.json` pins |
| **Hypothesis** (the property-based testing library of the tester and, from stage 3 of `harden-checks-and-tests`, of `tests/test_quality_properties.py`; MPL-2.0, [HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis)) | project-setup templates (the `test` group, from stage 2 of `harden-checks-and-tests`); `tests/test_quality_properties.py` (from stage 3) | pip, from `requirements-quality.txt` (skillery) or the project's `test` group |
| **fermut** (the mutation testing tool of `make mutate-changed`, run by the tester in Critical projects; MIT OR Apache-2.0, [KovantAI/fermut](https://github.com/KovantAI/fermut)) | project-setup templates (`make mutate-changed`); the tester in Critical projects | pip, from `requirements-quality.txt` (skillery); a project's `make mutate-changed` fetches it with `uv run --with` |
| **beartype** (optional run-time check of a package's type hints, `make beartype-tests`; MIT, [beartype/beartype](https://github.com/beartype/beartype)) | project-setup templates (`make beartype-tests`) | none to install; `make beartype-tests` fetches it with `uv run --with` |
| **Schemathesis** (contract-driven API tests from an OpenAPI schema, used by the tester; MIT, [schemathesis/schemathesis](https://github.com/schemathesis/schemathesis)) | project-setup templates (the `test` group of a project with an API, from stage 2 of `harden-checks-and-tests`) | pip, in the project's `test` group |
| **agent-rules-books/meaningfy-building** (book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides) | lean-skills (cosmic-python and the engineering skills name them); skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill refactoring working-effectively-with-legacy-code a-philosophy-of-software-design clean-architecture --agent claude-code --global --yes` |
| **agent-rules-books/meaningfy-architecture** (book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides) | lean-skills (cosmic-python and the engineering skills name them); skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill domain-driven-design designing-data-intensive-applications patterns-of-enterprise-application-architecture release-it --agent claude-code --global --yes` |
| **wondel-ai-skills/meaningfy-sales** (sales and marketing method skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides) | skill-orchestration; the sales skills point there (from stage 3) | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill negotiation hundred-million-offers mom-test obviously-awesome jobs-to-be-done influence-psychology predictable-revenue monetizing-innovation storybrand-messaging one-page-marketing made-to-stick crossing-the-chasm scorecard-marketing --agent claude-code --global --yes` |
| **wondel-ai-skills/meaningfy-consulting** (strategy and management skills from Meaningfy's fork of wondelai/skills, routed by skill-orchestration) | skill-orchestration | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill good-strategy-bad-strategy high-output-management --agent claude-code --global --yes` |
| **wondel-ai-skills/meaningfy-core** (technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides) | skill-orchestration; technical-writing points there (from stage 3) | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
| **skills-cli** (the open Agent Skills CLI that installs the external skill sources) | the install commands of every entry with a bundle (setup docs) | run through npx, as each entry's command shows; set DO_NOT_TRACK=1 to turn its telemetry off |
<!-- /GENERATED -->

**Keeping the forks in step.** The forks are synced with upstream by hand and only on demand. Before a pin moves, every changed file of a registered skill is read in full again, its reading record is updated and any new conflict goes to the owner. Only the top-level skill folders are read and installed; the `plugins/*/skills/` copies in the wondel fork are not.

**The Meaningfy overrides need routing.** `skill-orchestration` states which Meaningfy rule wins over
each external skill, but the agent reads it only when it routes a goal: through "which skill for …"
or a Meaningfy skill that points there. A prompt that names an external skill directly ("use
hundred-million-offers to …") loads that skill alone, and its advice is not checked against our
rules. Ask which skill to use first. A hook that closes this gap is a planned follow-up.

> **gitnexus** and **context7** are MCP servers, not skill-packs; see the *MCP servers* table below.

## Adopted skill-authoring methods

The skill-development method ([`README.md`](README.md)) cites these instead of restating them.
Contributors read them; catalogue users need none of them.

| Method | What skillery adopts from it | Source / version read |
|--------|------------------------------|-----------------------|
| `writing-skills` (inside `superpowers`) | writing and testing one skill: baseline runs, RED → GREEN → REFACTOR, matching the form to the failure | [obra/superpowers `skills/writing-skills`](https://github.com/obra/superpowers/tree/main/skills/writing-skills), tested version 7.0.0 |
| `skill-creator` | behavioural and trigger evals on Claude Code, used as is | Claude marketplace `claude-plugins-official`, read 2026-10-26 |
| Agent Skills specification and guides | frontmatter format, body budget, description and evaluation method | [agentskills.io/specification](https://agentskills.io/specification), read 2026-10-26 |
| Claude Code skill and eval docs | must-hold rules become hooks; `claude plugin eval` (the on-demand workflow `.github/workflows/plugin-eval.yml`) | [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills), [plugin-evals](https://code.claude.com/docs/en/plugin-evals), read 2026-10-26 |
| OWASP Agentic Skills Top 10 | third-party content rules (AST01, AST02, AST03, AST05, AST07, AST10) | [owasp.org/www-project-agentic-skills-top-10](https://owasp.org/www-project-agentic-skills-top-10/), v1.0 (public review) |

## MCP servers

All MCP servers are **documented per-tool setup**, not generated (DEC-9). See
[`mcp-setup.md`](../environment/mcp-setup.md) for the per-tool templates.

<!-- GENERATED:dependencies:mcp -->
| MCP server | Transport | Notes |
|---|---|---|
| **GitNexus** | local (stdio) | `command` and `args` in `.mcp.json`. |
| **Atlassian / Rovo** (Confluence, Jira) | remote (http) | `type: http` + `headers`. |
| **Google Workspace** (Gmail, Drive, Calendar) | remote (OAuth) | per-product or gateway endpoint; OAuth. |
| **Odoo** | local | `odoo-mcp` CLI; credentials in its profiles (`odoo-mcp add-profile`). |
| **Overleaf** | local | one Overleaf project per contract; Tolic edits only the current contract's project. |
| **Neo4j** (per DB) | local | one server per database. |
| **MongoDB** | local | `mongodb-mcp-server`. |
| **Context7** (library docs) | local | `@upstash/context7-mcp`. |
| **Slack** | remote | interactively-authenticated; may be absent in headless/cron runs (documented caveat). |
| **Miro** | remote | interactively-authenticated; may be absent in headless/cron runs (documented caveat). |
<!-- /GENERATED -->
