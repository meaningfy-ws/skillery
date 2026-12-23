# Environment Setup — External Dependencies & Projection

**Audience:** anyone installing the Meaningfy skill catalog into their own machine or project.

Meaningfy skills are deliberately small and **reference** external skills rather than copying
them. This page is the single source for what to install and how to wire a project.

> **Install hierarchy.** [`README.md`](../../README.md) is the front door — it points here. This page is
> the reference: what to install, why, which version. The Claude Code runbook carries the literal
> step-by-step *how*: [`setup-claude.md`](setup-claude.md). You should not need to open
> anything else to install the catalogue. (If you're *extending* the catalogue rather than
> installing it, that's a different audience: start at
> [`AGENTS.md` → Maintain](../../AGENTS.md#maintain).)

## 1. Install the Meaningfy bundles

The catalogue runs on **Claude Code**. There are **seven role bundles**; install `meaningfy-core` plus the role(s)
you wear. An eighth, **workflow** bundle, `vault-assistant`, is only for people who keep a personal
Obsidian vault ([`vault-assistant.md`](vault-assistant.md)); `meaningfy-sales` needs Odoo and its config for the sales agent ([`sales-agent.md`](sales-agent.md)); `meaningfy-devops` needs the two infrastructure repositories checked out side by side and a `bw` session ([`devops-agents.md`](devops-agents.md)); `meaningfy-legal` needs a checkout of your contract repository, and the Overleaf MCP server is optional. The step-by-step install sequence (add marketplace/registry → install bundles → mandatory
deps → root binding → spine commands → docs/development/MCP → verify) is owned by the Claude Code runbook, [`setup-claude.md`](setup-claude.md); this
page does not restate it.

Each bundle pins the same root `VERSION`. The rest of this page (external deps
with their pinned versions, the user/project split, projection) is linked back to from the runbook
rather than restated there.

The **spine is a capability, not a bundle**: `meaningfy-building` carries the skills that drive it,
and the durable spine **assets** (`openspec/` + the forked schema, and `docs/development/` docs) are projected
into a repo by `project-setup`, not installed as a skill — see
[`../../spine/meaningfy-spine.md`](../development/meaningfy-spine.md).

## 2. External dependencies

Meaningfy skills reference these by name. They are **not** vendored here. This table is the
reference — **what** each one is, **why** it's needed, and its pinned **source/version**.
The exact install *command* is one sub-step of Step 4 in the runbook
([`setup-claude.md`](setup-claude.md#step-4--install-the-mandatory-external-dependencies)) —
not restated here, so the version number has exactly one home.

### Mandatory

| Component | Why Meaningfy uses it | Source / pinned version |
|-----------|----------------------|--------------------------|
| `ponytail` | YAGNI / minimal-code discipline — the routing target for "keep the code minimal, avoid over-engineering" (pairs with `cosmic-python`; wired into `project-setup`'s scaffolded `CLAUDE.md`). Ships `/ponytail`, `/ponytail-review`, `/ponytail-audit`, `/ponytail-debt` | [`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail) |
| `stream-coding` | The documentation-first delivery method (Work Shape → spec → generate-verify-integrate) | [`frmoretto/stream-coding`](https://github.com/frmoretto/stream-coding) — a single `SKILL.md`, not a plugin package; copied into `.claude/skills/stream-coding/` |
| `@fission-ai/openspec` | **The spec-spine engine.** OpenSpec is the artifact-lifecycle engine the Meaningfy spine is built on — it provides the `/opsx:*` slash-commands (`propose`, `explore`, `apply`, `sync`, `archive` on the core profile) and the change → durable-spec store | [`Fission-AI/OpenSpec`](https://github.com/Fission-AI/OpenSpec), npm `@fission-ai/openspec`. Pinned version: [`../../spine/openspec-version.txt`](../../openspec/openspec-version.txt) (currently `1.4.1`). See [`../../spine/README.md`](../development/spine.md) and [`../../spine/workflows.md`](../development/workflows.md) |

`superpowers` is no longer mandatory. `meaningfy-core` carries the three disciplines our skills
point to, as `test-driven-development`, `systematic-debugging` and `verification-before-completion`.
Only contributors who write skills need `superpowers`, for `writing-skills` (see below). If it is
installed, its same-named skills duplicate ours: switch it off unless you are contributing.

### The skill listing and its budget

Claude Code shows the model a listing of every installed skill, each as `- <bundle>:<name>:
<description>`. The listing has a budget of 1 % of the model's context. On a model with a 200,000-token
context that is about a fifth of what the catalogue's descriptions need, so a skill past the budget
shows its name only and its description cannot fire it. The setting that raises the budget is
`skillListingBudgetFraction`. The catalogue keeps descriptions short instead (caps in
[`creating-skills.md`](../development/creating-skills.md)), so each installer need not raise it.

To see which skills show a description and which show a name only, run from a clone of this repository:

```bash
python skills/session-retrospective/scripts/agent_audit.py listing
```

It prints counts and skill names, never text. To install the bundles, follow
[`setup-claude.md`](setup-claude.md).

### Bundle requirements

`meaningfy-building` requires `meaningfy-architecture`, and `meaningfy-sales` and `meaningfy-devops`
require `meaningfy-consulting`: install both. Other bundles need only `meaningfy-core`. The [catalogue map](../skill-inventory.md) lists every bundle's requirements.

### Reasoning engines (for `formal-reasoning`, optional)

The `formal-reasoning` skill in `meaningfy-architecture` runs rules on two engines. It never installs
them; install the one you need, on any CLI. Its scripts need Python 3.11 or later, and
`python scripts/check_env.py` in the skill folder reports what is present.

| Engine | Used for | Install |
|---|---|---|
| clingo (MIT) | rule sets: conflicts, dead rules, minimal fixes | `pip install "clingo>=5.8"` into the Python that runs the scripts (any OS) |
| SWI-Prolog (BSD-2-Clause) | closure, lineage, competency questions | a system package that puts `swipl` on PATH: `sudo apt-get install swi-prolog-nox` (Debian/Ubuntu), `brew install swi-prolog` (macOS), `conda install -c conda-forge swi-prolog` (linux-64), or the installer from [swi-prolog.org](https://www.swi-prolog.org/download/stable) (Windows) |

### Adopted skill-authoring methods (for contributors)

The skill-development method ([`docs/development/README.md`](../development/README.md)) cites these
instead of restating them. Contributors read them; catalogue users need none of them.

| Method | What skillery adopts from it | Source / version read |
|--------|------------------------------|-----------------------|
| `writing-skills` (inside `superpowers`) | writing and testing one skill: baseline runs, RED → GREEN → REFACTOR, matching the form to the failure | [obra/superpowers `skills/writing-skills`](https://github.com/obra/superpowers/tree/main/skills/writing-skills), tested version 7.0.0 |
| `skill-creator` | behavioural and trigger evals on Claude Code, used as is | Claude marketplace `claude-plugins-official`, read 2026-10-26 |
| Agent Skills specification and guides | frontmatter format, body budget, description and evaluation method | [agentskills.io/specification](https://agentskills.io/specification), read 2026-10-26 |
| Claude Code skill and eval docs | must-hold rules become hooks; `claude plugin eval` (the on-demand workflow `.github/workflows/plugin-eval.yml`) | [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills), [plugin-evals](https://code.claude.com/docs/en/plugin-evals), read 2026-10-26 |
| OWASP Agentic Skills Top 10 | third-party content rules (AST01, AST02, AST03, AST05, AST07, AST10) | [owasp.org/www-project-agentic-skills-top-10](https://owasp.org/www-project-agentic-skills-top-10/), v1.0 (public review) |

### Optional / recommended

| Component | Why | Source |
|-----------|-----|--------|
| `commit-commands` | Standardised commit / push / PR mechanics (`meaningfy-git-workflow` delegates here) | Claude marketplace `claude-plugins-official` |
| `code-review` | Read-only PR review *run* (pairs with the `meaningfy-code-review` checklist skill) | Claude marketplace `claude-plugins-official` (see [`external-dependencies.md`](../development/external-dependencies.md)) |
| `gitnexus-*` | Code intelligence; the impact check runs at planning, not at stage start or before the stage commit; the `implementer` and `code-reviewer` wrappers carry none | external plugin + MCP server — see **MCP servers** below |
| `context7` | Up-to-date library documentation via MCP | external MCP server — see **MCP servers** below |

> **Drift warning:** the repo validator **cannot detect** when an external skill is renamed
> or removed upstream — Meaningfy skills reference them by name only. If a referenced skill
> stops resolving, check this table against the current upstream names. Treat the *Mandatory*
> set as a release gate when adopting the bundles.

### The owner's rules (`meaningfy-core`: rulebook, rule-learner, rule-steward)

| Variable | Set where | Holds |
|---|---|---|
| `MEANINGFY_VAULT` | the shell profile of each machine, never in git | the vault root; lets a session in a code repository load the owner's rules. Not needed in a session started at the vault root. Also set it under the `"env"` key of `~/.claude/settings.json`, because the Claude Desktop Code tab may not read the shell profile |
| `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` | the same, never in git | the Langfuse server and the project keys `rule-steward` reads usage with |

Rule monitoring also needs the Langfuse Claude Code plugin pointed at the same server; the steps are in
[`langfuse-setup.md`](langfuse-setup.md). Without these
settings the steward stops and says so; loading and checking rules still work. The Langfuse
deployment is specified for the infrastructure stacks repository in
[`langfuse-deployment-spec.md`](../development/langfuse-deployment-spec.md).

When a session says the **routing policy is missing**, your global instructions
(`~/.claude/CLAUDE.md`) lack the routing sentence. Replace their rules
bullet with the one in [`global-prompt.md`](global-prompt.md) (the bullet starting "Your own rules");
`rules.py where` then reports `routing policy: present`. What the session block and the memory deny
do is in [`rules.md`](rules.md).

### MCP servers (optional)

Neither table above is the full MCP list — GitNexus and context7 are also MCP servers, but so are
five more this catalogue's skills/agents reference: **Atlassian** (Confluence/Jira), **Google
Workspace** (Gmail/Drive/Calendar), **Odoo**, **Neo4j**, and **MongoDB**. All seven, plus the
literal per-server install steps, are
one place: [`mcp-setup.md`](mcp-setup.md).

## 3. User level vs project level

Installation splits across two scopes. Put each thing where it belongs and avoid duplication.

| | **User / machine level** (install once) | **Project / repo level** (per repo) |
|---|---|---|
| **Skills** | Install the bundles + external skills (stream-coding, ponytail, OpenSpec; optional superpowers for contributors, commit-commands / code-review / gitnexus / context7) globally via `/plugin`, so every repo can reach them | Pin the bundles a given project actually uses; wire the `openspec/` instance via `project-setup` |
| **Root binding** | The global `~/.claude/CLAUDE.md` holds the durable coding prompt — engineering standards, layering rules, the *constitution* that applies everywhere | The repo `./AGENTS.md` holds the repo operating manual + routing (`./CLAUDE.md` points to it) (what this repo is, how to maintain/validate it), complementing — not restating — the global file |

**Why this split.** Skills are machine-wide tooling, so they live once at user level and propagate
through `/plugin update`; per-project pinning only records which of them a repo relies on. The
constitution (durable standards) is the same across all your work, so it belongs in the global
prompt; the repo file carries only what is specific and local, so the two compose without drift.

> **AGENTS.md-canonical.** `AGENTS.md` is the canonical root binding;
> `CLAUDE.md` is a thin pointer that tells Claude Code to read `AGENTS.md` and adds only
> Claude-specific addenda — there is no symlink between them (the `distribution` spec).
> The repo template is
> `project-setup`'s [`AGENTS.md.tmpl`](../../skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl);
> the personal one is [`global-prompt.md`](global-prompt.md).

## 4. Project projection (bootstrap)

Skills propagate through the marketplace (`/plugin update`). To project the agentic files
(`AGENTS.md` canonical + the thin `CLAUDE.md` pointer, no symlink), the `.claude/` layout, and the spine assets
(`openspec/` + the forked schema) into a repo, use the **`project-setup`** skill (in
`meaningfy-building`):

- It is an interview-driven scaffolder that creates the whole Meaningfy-standard repo (layout,
  root tool configs, tests, agentic files, the `openspec/` spine wiring, Antora docs, CI).
- It also runs in **brownfield mode** to gap-check and modernise an existing repo.
- Projection is via this skill **only** — there is no init script.

## 5. CI/CD external boundary (deployable repos)

For **deployable** application repos, delivery is split:

- **CI** (test / lint / guardrail / docs-publish) is owned by **`project-setup`** and scaffolded with
  the repo.
- **CD + release + the delivery contract** is owned by the **`ci-cd-delivery`** skill (app-repo side:
  versioned GHCR image, one reusable deploy mechanism, the deploy-trigger contract).

These are **DevOps-owned and out of the skill's automation scope** — documented as a boundary only:

- **`cloud-infrastructure`** — Terraform + Ansible VM provisioning/config (DevOps-manual; not automated here).
- **`infrastructure-stacks`** — Docker Compose stack deploys (rsync + `.env`-from-Secrets to VMs).
- **Vaultwarden** — secret source-of-truth (GitHub Secrets are the deployment copy); **bastion/SSH**
  is the break-glass path.

The CD building blocks and the DevOps decisions to ratify are in the
[`ci-cd-delivery`](../../skills/ci-cd-delivery/SKILL.md) skill.

## 6. Agents → skills migration note

Earlier versions of this repo shipped five sub-agents. The catalog now ships the **knowledge
as skills** plus thin agent wrappers (the list is the
[agent roster](../development/catalogue-architecture.md#agent-roster)).
The `docs/practice/ai-coding/` build lifecycle doc no longer names the older agents; the mapping below is
kept as historical reference for anyone who encounters the old names elsewhere:

| Old agent | Now |
|-----------|-----|
| `gherkin-writer` | the `bdd-gherkin` skill |
| `documenter` | the `technical-writing` skill, led by the `technical-writer` agent |
| `code-reviewer` | thin wrapper loading `meaningfy-code-review` (read-only, opus) |
| `epic-planner` | a lead (started as your session) loading `epic-planning`, `clarity-gate`, `bdd-gherkin`, external `stream-coding` |
| `implementer` | thin wrapper preloading only `cosmic-python`; the brief's builder card names `test-driven-development`, `verification-before-completion`, `systematic-debugging` and external `stream-coding` on need |
