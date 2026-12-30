# Meaningfy Agent Skills (Skillery)

The company-wide home for working with LLM agents **consistently**: reusable agent **skills**, thin
**agents**, human **methodology & standards** docs, and the **binding templates** that wire them into
any project. Runs on **Claude Code**; the other CLI's distribution is retired, see
[`opencode-retired.adoc`](docs/modules/ROOT/pages/environment/opencode-retired.adoc).

**Start here:** pick your role below, then open your bundle's page; [which bundle to install](docs/modules/ROOT/pages/bundles/index.adoc)
lists them all. Terms: [glossary](docs/modules/ROOT/pages/bundles/glossary.adoc).

## What this is

A curated, self-validating catalogue. **Skills** carry reusable knowledge; **agents** are thin
execution wrappers; `docs/` is written for people (the development method, company practice, setup);
`project-setup` ships the agentic-file templates. The root binding is **`AGENTS.md`-canonical**:
`AGENTS.md` is the CLI-agnostic operating manual and `CLAUDE.md` is a
thin pointer that adds only Claude-specific guidance (no symlink between them). It also carries the
**spine** — *the durable, traceable spec backbone*
(an [OpenSpec](https://github.com/Fission-AI/OpenSpec) instance + a forked `meaningfy` schema under
[`openspec/`](openspec) and [`spine.adoc`](docs/modules/ROOT/pages/development/spine.adoc)) — that threads a requirement all the way to a commit.
External skills (stream-coding, superpowers for contributors, …) are **referenced, not copied**.

## Who it's for

Bundles are organised by the **role (hat) you wear** — install `meaningfy-core` plus your role(s):

- **Builders / developers** — clean, layered, well-tested Python driven through an AI build loop.
- **Architects / modellers** — system design and the living conceptual (domain) model.
- **Consultants** — advisory work: semantic-tech coaching, decision packages, executive communication.
- **Sales people** — proposals, estimates and the sales pipeline.
- **Operators** — servers and stacks as code, daily checks and incidents.
- **Legal** — contracts in your own contract repository. The bundle `meaningfy-legal` is deprecated: its skill and its
  agent live in the contract repository `meaningfy-ws/legal-agreements`, which is private, and the bundle leaves in the
  next major version: [what to do](docs/modules/ROOT/pages/bundles/meaningfy-legal/index.adoc).
- **Vault keepers** — a personal Obsidian vault. The bundle `vault-assistant` is deprecated, but keep using
  it: the plugin `vaultsmith`, whose repository is private, is to replace it and cannot do so yet. The bundle leaves
  in a major version, once the switch works: [what to do](docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc).

## What's inside

66 skills in **9 bundles: 7 role bundles, 1 workflow bundle and the `meaningfy-navigator` mod** — every skill and every agent lives in exactly one bundle (no duplication); the
table below is bundle-level only. For the per-skill picture — purpose, which cross-cutting concern
each one serves, and which skills depend on which — see
the [catalogue map](architecture/modules/architecture/pages/catalogue-map.adoc) (a generated map + tables, not hand-maintained).

<!-- GENERATED:bundle:table -->
| Bundle | Skills | What it holds | Also needs |
|---|---|---|---|
| [**meaningfy-core**](docs/modules/ROOT/pages/bundles/meaningfy-core/index.adoc) | `technical-writing` *(workflow)* · `explanatory-writing` · `writing-antipatterns` · `meaningfy-voice` · `live-conversation` · `meaningfy-git-workflow` · `guardrails` · `skillery-feedback` · `rulebook` · `rule-learner` · `rule-steward` · `corpus-repository` · `test-strategy` · `test-driven-development` · `systematic-debugging` · `verification-before-completion` · `skill-orchestration` · `executive-communication` | Cross-cutting basics everyone installs: clear technical writing, explanatory-writing craft, the writing antipatterns catalogue, the Meaningfy company voice, the Meaningfy git/PR workflow, agentic guardrails, talking with a person in a session (live-conversation), how to report a skill or agent problem to skillery, executive communication (decision requests and reports), your own rules for agents: load, learn and groom them (rulebook, rule-learner, rule-steward), working from a repository of house material by its own rules (corpus-repository), stating and checking how any work succeeds and fails (test-strategy), test-first development, systematic debugging, verification before completion, and finding which skill serves a goal (skill-orchestration). | — |
| [**meaningfy-consulting**](docs/modules/ROOT/pages/bundles/meaningfy-consulting/index.adoc) | `semantic-consulting-coach` · `decision-package` | The advisory role: semantic-technologies coaching and the Decision Package. | `meaningfy-core` |
| [**meaningfy-sales**](docs/modules/ROOT/pages/bundles/meaningfy-sales/index.adoc) | `proposal-writing` · `estimation` · `sales-pipeline-custody` · `sales-accounts` · `sales-qualification` · `sales-conversations` · `sales-operations` *(workflow)* | The commercial role: proposal and offer writing, estimation, and the sales pipeline (daily operations and custody, accounts, qualification, conversations), with a proposal writer and a sales agent. | `meaningfy-core`, `meaningfy-consulting` |
| [**meaningfy-architecture**](docs/modules/ROOT/pages/bundles/meaningfy-architecture/index.adoc) | `architecture` *(workflow)* · `conceptual-modelling` *(workflow)* · `modelling-conventions` · `linkml-engineering` · `formal-reasoning` · `concept-classification` · `living-specification` | The design / modelling role: system architecture (C4, ArchiMate/UML, ADRs, contracts), the living conceptual model, the shared modelling conventions, and the LinkML craft (LinkML → typed artefacts + OWL/SHACL). | `meaningfy-core`; optional: `meaningfy-building`, to keep decision records |
| [**meaningfy-building**](docs/modules/ROOT/pages/bundles/meaningfy-building/index.adoc) | `product-discovery` · `development-style` · `platform-realisation` · `epic-planning` *(workflow)* · `epic-delivery` *(workflow)* · `epic-portfolio-review` · `session-retrospective` · `spec-stewardship` · `clarity-gate` · `bdd-gherkin` · `meaningfy-code-review` · `stage-check` · `cosmic-python` · `design-by-contract` · `test-suite-care` · `ui-testing` · `project-setup` · `assurance-profile` · `ci-cd-delivery` · `meaningfy-release` *(workflow)* | The delivery / developer role: product discovery, the spine build loop (epic-planning, epic-delivery, portfolio review, session retrospective, spec-stewardship, clarity-gate, BDD, code review, stage check), clean layered Python (cosmic-python, design by contract), test-suite care and UI testing, repo scaffolding and assurance tiers (project-setup, assurance-profile), CD/deploy (ci-cd-delivery), and the release lifecycle (meaningfy-release). | `meaningfy-core`, `meaningfy-architecture` |
| [**meaningfy-devops**](docs/modules/ROOT/pages/bundles/meaningfy-devops/index.adoc) | `infrastructure-operations` *(workflow)* · `stack-operations` · `service-reliability` · `infrastructure-security` | The operations role: provision and change servers as code (infrastructure-operations), run and deploy stacks (stack-operations), monitor, check daily, answer incidents and back up (service-reliability), and keep access and secrets safe (infrastructure-security); with an interactive devops agent, an unattended watch and an infrastructure reviewer. | `meaningfy-core` |
| [**meaningfy-legal**](docs/modules/ROOT/pages/bundles/meaningfy-legal/index.adoc) | `contract-practice` *(workflow)* | The legal role: draft, revise and align contracts and propose clause changes in your own contract repository (contract-practice), with Tolic the lawyer, a lead who works there with you and never sends, signs or registers without your confirmation. Deprecated: its skill and its agent live in the contract repository meaningfy-ws/legal-agreements, which is private, and this bundle leaves skillery in the next major version. | `meaningfy-core` |
| [**vault-assistant**](docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc) | `vault-setup` · `vault-conventions` · `vault-project` · `vault-resume` · `vault-capture` · `vault-promote` · `vault-tidy` · `vault-planning` · `vault-daily` | The workflow bundle for people who keep a personal Obsidian vault: set it up (vault-setup), write notes one way (vault-conventions), run projects from charter to archive (vault-project, vault-resume, vault-capture), curate (vault-promote, vault-tidy), and keep a rhythm of plans and a morning note (vault-planning, vault-daily). Needs the external obsidian@obsidian-skills plugin and the company memory. Deprecated, but keep using it: the plugin vaultsmith, whose repository is private, is to replace it and cannot do so yet; this bundle leaves skillery in a major version, once the switch works. | `meaningfy-core` |
| [**meaningfy-navigator**](docs/modules/ROOT/pages/bundles/meaningfy-navigator/index.adoc) | the `navigator` mod | Keep Claude Code on the workflow: hooks that guard actions by the workflow's checks, a reminder, a progress line, plan drift warnings and hygiene prompts (Claude Code only, CLI and desktop). | `meaningfy-core` |
<!-- /GENERATED -->

Thin **agent** wrappers live in [`agents/`](agents/) — they pin a model + tools and load the skills
above, and ship with the bundle of their primary skill: `technical-writer` and `adversarial-reader`
with **`meaningfy-core`**; `epic-planner`, `team-lead`, `implementer`, `code-reviewer`, `verifier`,
`plan-attacker`, `gate-runner` and `release-manager` with **`meaningfy-building`**; `system-architect` and `conceptual-modeller` with
**`meaningfy-architecture`**; `proposal-writer` and `sales-agent` with **`meaningfy-sales`**; `devops-engineer`, `ops-watch` and
`infra-reviewer` with **`meaningfy-devops`**; `lawyer` with **`meaningfy-legal`**. `meaningfy-building` requires
`meaningfy-architecture` (install both); every bundle's requirements are in the
[catalogue map](architecture/modules/architecture/pages/catalogue-map.adoc).

**Workers.** An agent with a persona name is a *worker*: it walks the workflow of its primary skill,
a skill marked *(workflow)* above, and each workflow has one lead worker
([`workflows.adoc`](docs/modules/ROOT/pages/development/workflows.adoc#workflow-files)). What a worker is
and how one is written: [§ *Workers* of the agent template](docs/modules/ROOT/pages/development/agent-template.adoc#workers);
the agents: [the roster](architecture/modules/architecture/pages/index.adoc#agent-roster). A *workflow
bundle* such as `vault-assistant` is a different thing: a bundle for one personal routine.

> **The spine is a *capability*, not a bundle.** `meaningfy-building` carries the skills that drive
> it; the durable spine **assets** (`openspec/` + the forked schema + `docs/development/` docs) are *projected*
> into your repo by the `project-setup` skill. A spine repo reuses OpenSpec-native artifacts: an
> **EPIC** is the OpenSpec `proposal.md`; a **PLAN** is `design.md` + `tasks.md`.

## Installation

Runs on **Claude Code**.

**Start here:** [`setup.adoc`](docs/modules/ROOT/pages/environment/setup.adoc). It's the canonical
one install page: install, verify, update, uninstall and conflicts, with a link to what each bundle needs.

**Always install from the `releases` branch** — it holds only released skills and agents and moves
only at a release ([the convention](docs/modules/ROOT/pages/development/releasing.adoc)). `develop` carries unreleased
work: do not install from it. claude.ai, which Claude Desktop uses, has no branch field and reads
`develop` anyway; for released bundles, install in Claude Code with `#releases`.

```bash
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery        # then the bundles for your role
```

Pin one exact release with `#vX.Y.Z` instead of `#releases`.

> **Added the marketplace from `meaningfy-ws/skillery`, `#develop` or `#dist`?** It does not follow
> releases. Re-add it once: `/plugin marketplace remove meaningfy-skillery`, then
> `/plugin marketplace add meaningfy-ws/skillery#releases`, and reinstall your bundles.

## Getting started

**Skill or agent? The rule of thumb.**
- A **skill** is *on-demand knowledge / method* loaded into your **current** chat — "guide me through
  X". You keep the wheel.
- An **agent** is a *delegated worker* by default, in its **own fresh context** with a fixed role,
  model, and tools — "go do X and report back". It keeps your main context clean. Each agent declares
  a type: `delegated`, `lead` or `scheduled`.
- **skill = teach / guide me; agent = delegate a whole task.** The delegated agents (e.g. `implementer`,
  `code-reviewer`) each just load the relevant skills and run them in isolation; a lead
  (`epic-planner`, `team-lead`, …) is started as your session and works with you. How an agent is written: [`agent-template.adoc`](docs/modules/ROOT/pages/development/agent-template.adoc), next to the
  skill template [`skill-template.adoc`](docs/modules/ROOT/pages/development/skill-template.adoc).
- Example invocations: "use the code-reviewer agent with the `design` lens on this diff" (a stage review is one
  `correctness`+`design` run; three single-lens runs, with `security`, only for a recorded risk); "use the implementer agent on task 2.1 of change `<id>`" (it reports, you commit);
  start a session with the epic-planner agent and give it your seeds; it asks its questions directly.

**What do I reach for?**

*Everyone*

| I want to… | Reach for (in order) |
|---|---|
| Find which skill, ours or an external one, serves a goal, and which Meaningfy rule wins over it | `skill-orchestration` (one row per goal: the owning skill, the external help, the override) |
| Write docs / a README, or the manuals and architecture pages a change owes (cold-read checked) | `technical-writing` (the documentation workflow; its Quick Start has a worked example) |
| Write a clear explainer / blog-style explanation | `explanatory-writing` |
| Keep your rules for agents: load them, learn new ones, review them weekly | `rulebook` · `rule-learner` · `rule-steward`, in `meaningfy-core` (how they work: [`rules.adoc`](docs/modules/ROOT/pages/bundles/meaningfy-core/rules.adoc); settings in [`setup.adoc`](docs/modules/ROOT/pages/environment/setup.adoc); the Langfuse deployment they need: [`langfuse-deployment-spec.adoc`](docs/modules/ROOT/pages/development/langfuse-deployment-spec.adoc)) |
| Know how a piece of work (code, doc, post, offer, contract) will succeed or fail, and which checks it needs | `test-strategy` (the loop, the questions, the matrix per activity family) → the skill that owns each check |
| Report a skill or agent that did not work, or ask for a new one | `skillery-feedback` (drafts the issue on `meaningfy-ws/skillery`, you approve) |

*Builders / developers*

| I want to… | Reach for (in order) |
|---|---|
| Know the code rules (principles, anti-patterns, naming, exceptions, config, layering) | the **[code-principles catalogue](skills/cosmic-python/references/principles-and-anti-patterns.md)** — owned by `cosmic-python`, the single source; every skill/doc cites its `PR-`/`BP-`/`AP-` ids; the four contract entries are `design-by-contract`'s |
| Stand up a new repo | `project-setup` skill → scaffolds layout, tooling, tests, docs, CI, and the spine |
| Choose how much practice a project enforces | `assurance-profile` skill → the tier (Script, Standard, Critical) and which checks block, report or are off |
| Say what a product or feature must do and see it as screens | `product-discovery` skill (brainstorm, clickable prototype on model data as static pages or React, a seed) → `epic-planning` |
| Build one epic | [the build loop](docs/modules/ROOT/pages/bundles/meaningfy-building/index.adoc#way-of-working): an `epic-planner` session to shape it, then a `team-lead` session to deliver it (implementer → code-reviewer) |
| Check that a scaffolded project honours its quality profile, or has drifted from the current scaffold | [`conformance-and-drift.adoc`](docs/modules/ROOT/pages/bundles/meaningfy-building/conformance-and-drift.adoc) (`make check-profile`, `make check-setup`) |
| Keep, check and query a project's architecture records | [`architecture-records.adoc`](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc) (`make check-records`, `make records-rdf`) |
| Write or fix UI tests in Cypress or Playwright | `ui-testing` (nine rules, one line per tool, the accessibility, browser and broken-screen checks) → `bdd-gherkin` (the features) |
| Make a slow test suite quicker | `test-suite-care` (measure, map tests to scenarios, propose; you decide) → `cosmic-python` (the testing checklist); how to run it on a project: [`test-suite-audit.adoc`](docs/modules/ROOT/pages/practice/ai-coding/test-suite-audit.adoc) |
| Ship a service | `ci-cd-delivery` (deploy contract) |
| Cut / publish a release | `release-manager` session → `meaningfy-release` (versioning, release branches, PyPI, release notes) |

*Architects / modellers*

| I want to… | Reach for (in order) |
|---|---|
| Model a domain | `conceptual-modelling` (the living model + source decision) · `modelling-conventions` (shared craft) |
| Author LinkML / generate typed artefacts | `linkml-engineering` (LinkML → Pydantic/OWL/SHACL, custom templates, gates) |
| Design a system | `architecture` (C4, ADRs, contracts) |
| Find out what kind of thing each class of a LinkML model is | `concept-classification` (suggests a category under D3, UFO/OntoUML, gist, REA or OntoClean, with a mark of how far to trust it; you decide): [what you need and what it costs](docs/modules/ROOT/pages/bundles/meaningfy-architecture/index.adoc#classifying-the-classes-of-a-model-for-concept-classification-optional) |

*Consultants*

| I want to… | Reach for (in order) |
|---|---|
| Win / scope a client engagement | `semantic-consulting-coach` (think it through) → `proposal-writing` + `estimation` → `decision-package` (produce it) |
| Write a board paper / client note | `executive-communication` |

*Sales people*

| I want to… | Reach for (in order) |
|---|---|
| Groom the Odoo sales pipeline every day | `sales-agent` (scheduled; setup in [`sales-agent.adoc`](docs/modules/ROOT/pages/bundles/meaningfy-sales/sales-agent.adoc)) → `sales-operations` |
| Write a proposal | `proposal-writer` with `proposal-writing`, in `meaningfy-sales` (also needs `meaningfy-consulting`): [writing your first proposal](docs/modules/ROOT/pages/bundles/meaningfy-sales/index.adoc#write-your-first-proposal) |
| Qualify a lead or score a deal | `sales-qualification` (dossier, five Ps, MEDDPICC) → `sales-accounts` (who they are) |
| Prepare a sales meeting and its follow-up | `sales-conversations` (meeting plan, drafts) |

*Operators*

| I want to… | Reach for (in order) |
|---|---|
| Change, deploy, resize or retire a server or stack | `devops-engineer` (consent card before anything is applied) → `infrastructure-operations`, `stack-operations` |
| Check the fleet every day, answer alerts at night | `ops-watch` (scheduled; setup in [`devops-agents.adoc`](docs/modules/ROOT/pages/bundles/meaningfy-devops/devops-agents.adoc)) → `service-reliability` |
| Review an infrastructure PR or plan | `infra-reviewer` (read-only; you post its report on the PR) |

*Legal*

| I want to… | Reach for (in order) |
|---|---|
| Draft, revise or align a contract | a `lawyer` session (Tolic) started in your contract repository → `contract-practice` |


**The build loop, step by step** (one epic), is on the
[`meaningfy-building` page](docs/modules/ROOT/pages/bundles/meaningfy-building/index.adoc#way-of-working). How the bundles chain, with every
workflow and agent: [`practice/index.adoc`](docs/modules/ROOT/pages/practice/index.adoc).

## Uninstall & conflicts

See [`setup.adoc` → Uninstall and conflicts](docs/modules/ROOT/pages/environment/setup.adoc#5-uninstall-and-conflicts).

## Documentation

Three doors, by what you came to do.

### Install

Set up the catalogue on your machine, for Claude Code.

| Where | What | Read it when… |
|---|---|---|
| [`docs/environment/`](docs/modules/ROOT/pages/environment/setup.adoc) | machine/tooling setup: Claude Code setup, external dependencies, MCP servers, the `openspec/` setup guide | you're installing or extending the catalogue |

### Use

Start at your bundle's page: it has a worked example for each main job.

| Where | What | Read it when… |
|---|---|---|
| [`docs/bundles/`](docs/modules/ROOT/pages/bundles/index.adoc) | one page per bundle: install, first use, worked examples and way of working | you want to do your own job |
| [`docs/use-cases/`](docs/modules/ROOT/pages/use-cases/index.adoc) | every use case by audience and area: when to use it, what you get and what to start | you want to know what the catalogue can do for you |
| [`docs/practice/ai-coding/`](docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc) | the build-plane lifecycle + the OpenSpec runbook + DoD/quality gates + role playbooks | you're learning how we build with agents |
| [`development-style`](skills/development-style/SKILL.md) | the three development styles (`engineered`, `prototype-first`, `low-code`) and the gate between them | you're choosing how a repository will be built, or whether a prototype becomes a product |
| [`platform-realisation`](skills/platform-realisation/SKILL.md) | Appsmith, NocoDB and n8n set up, built and operated with their state kept in git ([first use](docs/modules/ROOT/pages/bundles/meaningfy-building/low-code.adoc)) | you're building or changing a `low-code` application on those platforms |
| [`docs/practice/ai-sales/`](docs/modules/ROOT/pages/practice/ai-sales/sales-runbook.adoc) | the sales runbook and DoD (the commercial [engagement lifecycle](skills/semantic-consulting-coach/references/engagement-lifecycle.md) ships with `semantic-consulting-coach`), and the sellable services catalogue (one page per Semantic Layer building block, or a named gap) | you're scoping or describing a commercial offering to a client |
| [`docs/practice/ai-consulting/`](docs/modules/ROOT/pages/practice/ai-consulting/advisory-runbook.adoc) | the Deep-tier advisory runbook, the consulting DoD, and the method docs (gap analysis, and four named-but-unowned technique stubs) | you're running or reviewing a Discovery & Onboarding Deep-tier engagement |
| [`roles-and-raci.adoc`](docs/modules/ROOT/pages/practice/roles-and-raci.adoc) | the six project roles and the RACI matrix, cited by every domain's playbooks | you want to know who is accountable for what |

### Develop

Change the catalogue itself: add or fix a skill, an agent or a bundle.

| Where | What | Read it when… |
|---|---|---|
| [`development/index.adoc`](docs/modules/ROOT/pages/development/index.adoc) | the skillery development method, its one home: how skills and agents are conceived, documented, tested, installed, improved and retired, the authoring guide and templates, governance, the catalogue model, and how to work in this repo | you're writing, changing, reviewing or reporting on a skill or agent, or deciding where something belongs |
| [`openspec/specs/catalogue-governance/`](openspec/specs/catalogue-governance/spec.md) | the governance contract the validator enforces | you need the rule behind a `make validate` failure |
| [`docs/practice/engineering-standards/`](docs/modules/ROOT/pages/practice/engineering-standards/index.adoc) | which skill owns each engineering standard; the code rules are the [code-principles catalogue](skills/cosmic-python/references/principles-and-anti-patterns.md) | you want the engineering standards |

*Contributors and bot owners*

| I want to… | Reach for (in order) |
|---|---|
| Find or add an executable check (Semgrep rule, ls-lint, checkmake, Vale) | [`quality/README.md`](quality/README.md) lists every check and its owning skill; [`quality.adoc`](docs/modules/ROOT/pages/development/quality.adoc) says how to add one |
| Understand what the voice and writing skills cover, or add a register, channel or genre | [`communication.adoc`](docs/modules/ROOT/pages/bundles/meaningfy-core/communication.adoc) |
| Understand how the workflow engine works, and why we do not use LangGraph | [`workflow-engine.adoc`](docs/modules/ROOT/pages/development/workflow-engine.adoc) |
| Have your EPICs delivered unattended from cron, without Orca | [`lead-without-orca.adoc`](docs/modules/ROOT/pages/development/lead-without-orca.adoc) |
| With Orca (optional), have the bot `skillery-lead` deliver your EPICs: your part, what it picks up, when it needs you | [`orca-bot-guide.adoc`](docs/modules/ROOT/pages/development/orca-bot-guide.adoc) |
| With Orca (optional), put any installed agent to work as a standing bot, on a schedule and with limits | [`standing-bot.adoc`](docs/modules/ROOT/pages/development/standing-bot.adoc) |
| With Orca (optional), install the bot: its soul, hooks and automations; or set one up for another project | [`orca-bot.adoc`](docs/modules/ROOT/pages/development/orca-bot.adoc) · [`orca-bot-new-project.adoc`](docs/modules/ROOT/pages/development/orca-bot-new-project.adoc) |

> The `docs/` pages are also published per release at <https://meaningfy-ws.github.io/skillery/>
> ([how](docs/modules/ROOT/pages/development/releasing.adoc#the-documentation-site)).

## Repository structure

```
skillery/
├── skills/        # flat: skills/<skill>/  (bundles group them in bundles.yaml)
├── agents/        # thin wrappers (no knowledge), each shipped with its primary skill's bundle
├── docs/          # development/ (the method's one home) · practice/ (company practice) · environment/ · use cases, catalogue map
├── architecture/  # the architecture records and use cases: what the catalogue serves (the golden thread's root)
├── openspec/      # live OpenSpec instance + forked `meaningfy` schema (skillery runs the spine on itself)
├── tools/ + tests/# the validator (make validate), the bundle renderer (make bundles)
├── bundles.yaml   # the one bundle definition: each skill and agent in exactly one bundle
├── bundles/       # GENERATED per-bundle plugin roots (committed copies; never hand-edit, run make bundles)
└── .claude-plugin/# RENDERED marketplace (7 role bundles, 1 workflow bundle, 1 mod bundle); make bundles — never hand-edit
```

## Contributing

How skills and agents are conceived, documented, tested, installed, improved and retired:
[`development/index.adoc`](docs/modules/ROOT/pages/development/index.adoc) (mandated by `AGENTS.md`). Report a defect or
ask for a skill/agent through the [issue templates](.github/ISSUE_TEMPLATE/).
Structural detail: [CONTRIBUTING.md](CONTRIBUTING.md) and the [Creating Skills guide](docs/modules/ROOT/pages/development/creating-skills.adoc).
Run `make validate` before opening a PR; the local run is the gate. The governance method is in
[`governance.adoc`](docs/modules/ROOT/pages/development/governance.adoc).

## Licensing

Apache 2.0 (see [LICENSE](LICENSE)), except a skill that carries its own `LICENSE.txt`: that licence governs
the skill. External dependencies are attributed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Support

Open an issue, or contact the maintainers at plumber@meaningfy.ws.
