# Setup — Install, Verify, Update, Uninstall

**Audience:** anyone installing the Meaningfy skill catalog into their own machine or project.

This is the one install page. Meaningfy skills are deliberately small and **reference** external
skills rather than copying them, so it also says what else to install and how to wire a project.
(If you're *extending* the catalogue rather than installing it, start at
[`AGENTS.md` → Maintain](../../AGENTS.md#maintain).)

## 1. Install

The catalogue runs on **Claude Code**. You need [Claude Code](https://docs.claude.com/claude-code)
(CLI, desktop or IDE). Follow the steps in order; each bundle's own extras are in
[section 3](#3-prerequisites-per-bundle).

### Step 1 — Check Node

```bash
node --version
```

Every user needs Node on `PATH`: the hooks of `meaningfy-core` run on it, and without it they do not
run and step 6 does not notice. [Versions](#needed-by-every-user) differ by what you install; 23.6
or later covers all of them.

### Step 2 — Add the skillery marketplace

```bash
/plugin marketplace add meaningfy-ws/skillery#releases
```

Keep the `#releases`: it is the only branch that holds released bundles. Without it the marketplace
tracks `develop`, which carries unreleased work. To pin one release, use `#vX.Y.Z`
(releases after 3.3.0). See [`releasing.md`](../development/releasing.md).

### Step 3 — Install the bundle(s) for your role

Everyone installs `meaningfy-core`; add the others only if that role is yours. Each bundle pins the
same root `VERSION`.

| Bundle | Install if you… |
|---|---|
| `meaningfy-core` | …do anything (cross-cutting basics) — **always install this one** |
| `meaningfy-building` | …build software with the spine |
| `meaningfy-architecture` | …design systems or model a domain |
| `meaningfy-consulting` | …do advisory work |
| `meaningfy-sales` | …write proposals and offers, or estimate work |
| `meaningfy-devops` | …operate servers and stacks |
| `meaningfy-legal` | …draft, revise or align contracts |
| `vault-assistant` | …keep a personal Obsidian vault (a workflow bundle) |
| `meaningfy-navigator` | …want to see, while you work, which change you are on and which skills run (a mod, no skills) |

`meaningfy-building` requires `meaningfy-architecture`, and `meaningfy-sales` and `meaningfy-devops`
require `meaningfy-consulting`: install both. Other bundles need only `meaningfy-core`. The
[catalogue map](../skill-inventory.md) lists every bundle's requirements.

```bash
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-building@meaningfy-skillery   # repeat with the other bundles you need
```

### Step 4 — Install the external skills of your bundles

Run the rows of [External skills of your bundles](#external-skills-of-your-bundles-per-role) for
each bundle you installed and the bundles it requires.

### Step 5 — Meet the prerequisites of your bundles

Do what [section 3](#3-prerequisites-per-bundle) says under each bundle you installed, and under
the bundles they require.

### Step 6 — Verify

```bash
/plugin
```

Confirm `meaningfy-core` (and any other bundle you installed) shows as **enabled**, and that each
bundle loads exactly its own skills and agents (skills / agents): `meaningfy-core` 17 / 2,
`meaningfy-consulting` 3 / 0, `meaningfy-sales` 7 / 2, `meaningfy-architecture` 6 / 2,
`meaningfy-building` 18 / 8, `meaningfy-devops` 4 / 3, `meaningfy-legal` 1 / 1,
`vault-assistant` 9 / 0, `meaningfy-navigator` 0 / 0 (`claude plugin details <bundle>` lists them).
With `meaningfy-building`, also run `/opsx:propose`: it should prompt you for a change description
rather than say the command is unknown.

**Testing a branch** (maintainers): every branch carries the committed `bundles/` tree, so
`#releases` moves only at releases ([`releasing.md`](../development/releasing.md)). To test
unreleased work, push a throwaway branch (after `make bundles`) and install that
(`/plugin marketplace add meaningfy-ws/skillery#<branch>`); never install from a local path — a
local-path marketplace does not load the bundles' agents.

## 2. External dependencies

Meaningfy skills reference these by name. They are **not** vendored here. These tables are the
reference — **what** each one is, **why** it's needed, and its pinned **source/version**.

### Needed by every user

**Node**, on `PATH`. The minimum depends on what runs on it:

| What runs on Node | Who has it | Minimum version |
|---|---|---|
| the hooks of `meaningfy-core`; the `lawyer-refusals` hook of `meaningfy-legal` | every user; legal | none stated |
| the `skills` installer of step 4 (`skills@1.8.1`) | bundles with external skills, `meaningfy-core` among them | 22.20 (npm `engines`) |
| OpenSpec, the pinned `1.4.1` | `meaningfy-building`, `meaningfy-devops` | 20.19 (npm `engines`); the unpinned install command takes the latest release, which needs 22.20 |
| the hooks of `meaningfy-navigator` | its users | 23.6 ([`navigator.md`](navigator.md)) |

### Needed by some bundles only

The install commands are under [`meaningfy-building`](#meaningfy-building).

| Component | Why Meaningfy uses it | Source / pinned version |
|-----------|----------------------|--------------------------|
| `ponytail` (`meaningfy-building`) | YAGNI / minimal-code discipline — the routing target for "keep the code minimal, avoid over-engineering" (pairs with `cosmic-python`; wired into `project-setup`'s scaffolded `CLAUDE.md`). Ships `/ponytail`, `/ponytail-review`, `/ponytail-audit`, `/ponytail-debt` | [`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail) |
| `stream-coding` (`meaningfy-building`) | The documentation-first delivery method (Work Shape → spec → generate-verify-integrate) | [`frmoretto/stream-coding`](https://github.com/frmoretto/stream-coding) — a single `SKILL.md`, not a plugin package; copied into `.claude/skills/stream-coding/` |
| `@fission-ai/openspec` (`meaningfy-building`, `meaningfy-devops`) | **The spec-spine engine.** OpenSpec is the artifact-lifecycle engine the Meaningfy spine is built on — it provides the `/opsx:*` slash-commands (`propose`, `explore`, `apply`, `sync`, `archive` on the core profile) and the change → durable-spec store | [`Fission-AI/OpenSpec`](https://github.com/Fission-AI/OpenSpec), npm `@fission-ai/openspec`. Pinned version: [`openspec-version.txt`](../../openspec/openspec-version.txt) (currently `1.4.1`). See [`spine.md`](../development/spine.md) and [`workflows.md`](../development/workflows.md) |

`superpowers` is not needed. `meaningfy-core` carries the three disciplines our skills point to, as
`test-driven-development`, `systematic-debugging` and `verification-before-completion`. Only
contributors who write skills need `superpowers`, for
[`writing-skills`](../development/external-dependencies.md#adopted-skill-authoring-methods). If it
is installed, its same-named skills duplicate ours: switch it off unless you are contributing.

### Optional / recommended

| Component | Why | Source |
|-----------|-----|--------|
| `commit-commands` | Standardised commit / push / PR mechanics (`meaningfy-git-workflow` delegates here) | Claude marketplace `claude-plugins-official` |
| `code-review` | Read-only PR review *run* (pairs with the `meaningfy-code-review` checklist skill) | Claude marketplace `claude-plugins-official` (see [`external-dependencies.md`](../development/external-dependencies.md)) |
| `gitnexus-*` | Code intelligence; the impact check runs at planning, not at stage start or before the stage commit; the `implementer` and `code-reviewer` wrappers carry none | external plugin + MCP server — see [MCP servers](#6-mcp-servers-optional) |
| `context7` | Up-to-date library documentation via MCP | external MCP server — see [MCP servers](#6-mcp-servers-optional) |

> **Drift warning:** the repo validator **cannot detect** when an external skill is renamed
> or removed upstream — Meaningfy skills reference them by name only. If a referenced skill
> stops resolving, check these tables against the current upstream names. Treat what a bundle
> needs as a release gate when adopting it.

### External skills of your bundles (per role)

These skills come from Meaningfy's forks of public skill sources. Install only the rows of the
bundles you installed and the bundles they require (for example `meaningfy-building` brings
`meaningfy-architecture`). These skills inform reasoning only; the `skill-orchestration` skill names
which one helps a goal and holds the Meaningfy overrides that win over it. Each command pins the
commit Meaningfy read and turns the installer's telemetry off with `DO_NOT_TRACK=1`; that is
POSIX-shell syntax, so in PowerShell set the variable first.

<!-- GENERATED:dependencies:external-skills-claude -->
| Bundle | Skills | Install |
|---|---|---|
| meaningfy-building | refactoring, working-effectively-with-legacy-code, a-philosophy-of-software-design, clean-architecture | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill refactoring working-effectively-with-legacy-code a-philosophy-of-software-design clean-architecture --agent claude-code --global --yes` |
| meaningfy-architecture | domain-driven-design, designing-data-intensive-applications, patterns-of-enterprise-application-architecture, release-it | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill domain-driven-design designing-data-intensive-applications patterns-of-enterprise-application-architecture release-it --agent claude-code --global --yes` |
| meaningfy-sales | negotiation, hundred-million-offers, mom-test, obviously-awesome, jobs-to-be-done, influence-psychology, predictable-revenue, monetizing-innovation, storybrand-messaging, one-page-marketing, made-to-stick, crossing-the-chasm, scorecard-marketing | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill negotiation hundred-million-offers mom-test obviously-awesome jobs-to-be-done influence-psychology predictable-revenue monetizing-innovation storybrand-messaging one-page-marketing made-to-stick crossing-the-chasm scorecard-marketing --agent claude-code --global --yes` |
| meaningfy-consulting | good-strategy-bad-strategy, high-output-management | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill good-strategy-bad-strategy high-output-management --agent claude-code --global --yes` |
| meaningfy-core | technical-documentation | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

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

It prints counts and skill names, never text.

## 3. Prerequisites per bundle

### `meaningfy-core`

Node, for its hooks ([versions](#needed-by-every-user)). Procedures are typed by you, not picked by the model:
`/meaningfy-core:rule-steward` (and, with `meaningfy-building`,
`/meaningfy-building:session-retrospective`).

For your own rules (`rulebook`, `rule-learner`, `rule-steward`):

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

### `meaningfy-consulting`

Nothing is required. No package document ships with it: name the package document, or its place,
when a skill asks.

### `meaningfy-sales`

Requires `meaningfy-consulting`. The sales agent needs Odoo and its config
([`sales-agent.md`](sales-agent.md)). No package document ships with the bundle: after installing,
write your offer catalogue from the
[example](../../skills/sales-operations/assets/offer-catalogue.example.md) and name that note in
`offer_catalogue` of your `sales-config.yaml` ([`sales-agent.md`](sales-agent.md), prerequisites 4
and 5). It says where each package document lives, and the skills read the package from there.

### `meaningfy-architecture`

Nothing is required.

#### Reasoning engines (for `formal-reasoning`, optional)

The `formal-reasoning` skill runs rules on two engines. It never installs them; install the one you
need, on any CLI. Its scripts need Python 3.11 or later, and `python scripts/check_env.py` in the
skill folder reports what is present.

| Engine | Used for | Install |
|---|---|---|
| clingo (MIT) | rule sets: conflicts, dead rules, minimal fixes | `pip install "clingo>=5.8"` into the Python that runs the scripts (any OS) |
| SWI-Prolog (BSD-2-Clause) | closure, lineage, competency questions | a system package that puts `swipl` on PATH: `sudo apt-get install swi-prolog-nox` (Debian/Ubuntu), `brew install swi-prolog` (macOS), `conda install -c conda-forge swi-prolog` (linux-64), or the installer from [swi-prolog.org](https://www.swi-prolog.org/download/stable) (Windows) |

### `meaningfy-building`

Requires `meaningfy-architecture`. Versions and sources are in
[section 2](#needed-by-some-bundles-only).

**ponytail:**

```bash
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

**OpenSpec**, the spine engine (`/opsx:*` commands):

```bash
npm i -g @fission-ai/openspec
```

**stream-coding:**

```bash
git clone https://github.com/frmoretto/stream-coding /tmp/stream-coding
mkdir -p ~/.claude/skills/stream-coding
cp /tmp/stream-coding/SKILL.md ~/.claude/skills/stream-coding/SKILL.md   # adjust the source path if the repo's layout differs
```

**In each repository that uses the spine:**

1. Confirm the root binding: `AGENTS.md` (the canonical operating manual) exists, and `CLAUDE.md`
   exists and points to it. A repository without them gets them from `project-setup` (step 3).
2. Register the spine commands:

   ```bash
   openspec update --tools claude    # registers /opsx:propose, /opsx:apply, …
   ```

3. Project the `meaningfy` schema: in the repository, ask Claude Code to run the **`project-setup`**
   skill (e.g. *"project the spine / set up openspec here"*). Step 2 registers only the commands;
   the forked schema is projected by this skill, not by a shell command. What gets projected and how
   to refresh the pinned copy:
   [`spine-projection.md`](../../skills/project-setup/references/spine-projection.md).
   `project-setup` also writes the hooks ([`hooks.md`](../development/hooks.md)).

### `meaningfy-devops`

Requires `meaningfy-consulting`. It needs the two infrastructure repositories checked out side by
side and a `bw` session ([`devops-agents.md`](devops-agents.md)). Infrastructure changes are
specified in the `openspec/` spine of `infrastructure-stacks`
([`change-shapes.md`](../../skills/infrastructure-operations/references/change-shapes.md)): install
OpenSpec as under [`meaningfy-building`](#meaningfy-building).

### `meaningfy-legal`

It needs a checkout of your contract repository, and Node for its `lawyer-refusals` hook: without
Node the refusals do not run. The Overleaf MCP server is optional.

### `vault-assistant`

It needs the `obsidian@obsidian-skills` plugin, Obsidian with its command line and more:
[`vault-assistant.md`](vault-assistant.md).

### `meaningfy-navigator`

Node 23.6 or later. Its archive check in delivery work runs `openspec validate`, which
`meaningfy-building`'s prerequisites install. See [`navigator.md`](navigator.md).

## 4. Update

Auto-update is off by default for most third-party marketplaces. To update by hand, in your shell,
refresh the marketplace and then update each bundle you have:

```bash
claude plugin marketplace update meaningfy-skillery
claude plugin update meaningfy-core@meaningfy-skillery   # repeat for each installed bundle
```

The new versions load at the next start of Claude Code, or in a running session after
`/reload-plugins`. Inside a session you can instead run `/plugin`, open the **Marketplaces** tab,
select `meaningfy-skillery` and choose **Update marketplace**. Source:
[Claude Code, discover and install plugins](https://code.claude.com/docs/en/discover-plugins), read
2026-12-23.

Before a major upgrade, read the [CHANGELOG](../../CHANGELOG.md)'s "Action required" notes; a project
on the spine also has [`upgrading-to-5.md`](../development/upgrading-to-5.md).

**Added the marketplace from `meaningfy-ws/skillery`, `#develop` or `#dist`?** It does not follow
releases. Re-add it once: `/plugin marketplace remove meaningfy-skillery`, then step 2 above, and
reinstall your bundles.

These commands do not update the external tools of section 2, and this page gives no update command
for them: follow each tool's own documentation.

## 5. Uninstall and conflicts

In your shell:

```bash
claude plugin uninstall meaningfy-building@meaningfy-skillery   # one bundle
claude plugin prune                                             # auto-installed dependencies left behind
claude plugin marketplace remove meaningfy-skillery             # the marketplace and its plugins
```

- `uninstall` acts on user scope unless you pass `--scope project` or `--scope local`.
- Uninstalling a plugin's last installation deletes its data directory
  (`~/.claude/plugins/data/<id>/`); `--keep-data` keeps it.
- To switch a bundle off and keep it: `claude plugin disable <bundle>@meaningfy-skillery`.

Sources, read 2026-12-23: Claude Code
[discover and install plugins](https://code.claude.com/docs/en/discover-plugins) and
[plugins reference](https://code.claude.com/docs/en/plugins-reference). The external tools of
section 2 are separate installs that these commands do not remove, and this page gives no removal
command for them.

### Conflicts

Skillery is additive — it rarely *conflicts*, but it can **overlap** with plugins you already have.
To check what you have, open the `/plugin` menu (or inspect `enabledPlugins` in
`~/.claude/settings.json`). `feature-dev` and `code-review` below are `@claude-plugins-official`
plugins.

| Situation | What it is | What to do |
|---|---|---|
| Upgrading from ≤ 2.11 | 3.0.0 changed the install layout (agents only in `meaningfy-building`; per-bundle plugin roots) | **Follow the action list** in the [CHANGELOG migration note](../../CHANGELOG.md#300---2026-10-26). |
| `feature-dev@claude-plugins-official` | official agents (code-architect/explorer/reviewer) overlapping `epic-planner`/`implementer`/`code-reviewer` | **Redundant, not breaking.** Optionally disable `feature-dev` to avoid two voices on the same task. |
| `code-review@claude-plugins-official` | a read-only review *runner* | **Keep** — complementary: it *runs*, `meaningfy-code-review` is the *checklist*. |
| `commit-commands@claude-plugins-official` | commit/push/PR mechanics | **Keep** — `meaningfy-git-workflow` delegates to it. |
| `meaningfy-building` without `stream-coding` / `ponytail` | external disciplines the bundle needs | **Install them** ([`meaningfy-building`](#meaningfy-building)). |

## 6. MCP servers (optional)

Section 2 is not the full MCP list — GitNexus and context7 are also MCP servers, but so are
others this catalogue's skills and agents reference, among them **Atlassian** (Confluence/Jira),
**Google Workspace** (Gmail/Drive/Calendar), **Odoo**, **Neo4j** and **MongoDB**. The full list and
the literal per-server install steps are in one place: [`mcp-setup.md`](mcp-setup.md).

## 7. User level vs project level

Installation splits across two scopes. Put each thing where it belongs and avoid duplication.

| | **User / machine level** (install once) | **Project / repo level** (per repo) |
|---|---|---|
| **Skills** | Install the bundles + external skills your bundles need (optional: superpowers for contributors, commit-commands / code-review / gitnexus / context7) globally via `/plugin`, so every repo can reach them | Pin the bundles a given project actually uses; wire the `openspec/` instance via `project-setup` |
| **Root binding** | The global `~/.claude/CLAUDE.md` holds the durable coding prompt — engineering standards, layering rules, the *constitution* that applies everywhere | The repo `./AGENTS.md` holds the repo operating manual + routing (`./CLAUDE.md` points to it) (what this repo is, how to maintain/validate it), complementing — not restating — the global file |

**Why this split.** Skills are machine-wide tooling, so they live once at user level and propagate
through [update](#4-update); per-project pinning only records which of them a repo relies on. The
constitution (durable standards) is the same across all your work, so it belongs in the global
prompt; the repo file carries only what is specific and local, so the two compose without drift.

> **AGENTS.md-canonical.** `AGENTS.md` is the canonical root binding;
> `CLAUDE.md` is a thin pointer that tells Claude Code to read `AGENTS.md` and adds only
> Claude-specific addenda — there is no symlink between them (the `distribution` spec).
> The repo template is
> `project-setup`'s [`AGENTS.md.tmpl`](../../skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl);
> the personal one is [`global-prompt.md`](global-prompt.md).

## 8. Project projection (bootstrap)

The **spine is a capability, not a bundle**: `meaningfy-building` carries the skills that drive it,
and the durable spine **assets** (`openspec/` + the forked schema, and `docs/development/` docs) are
projected into a repo, not installed as a skill — see
[`meaningfy-spine.md`](../development/meaningfy-spine.md). To project them, with the agentic files
(`AGENTS.md` canonical + the thin `CLAUDE.md` pointer, no symlink) and the `.claude/` layout, use
the **`project-setup`** skill (in `meaningfy-building`):

- It is an interview-driven scaffolder that creates the whole Meaningfy-standard repo (layout,
  root tool configs, tests, agentic files, the `openspec/` spine wiring, Antora docs, CI).
- It also runs in **brownfield mode** to gap-check and modernise an existing repo.
- Projection is via this skill **only** — there is no init script.

## 9. CI/CD external boundary (deployable repos)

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
