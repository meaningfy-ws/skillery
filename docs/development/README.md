# Skills and Agents Development Method

How skills and agents are conceived, written, documented, tested, installed, improved and retired in
this catalogue — so that someone who did not write them can **install one bundle, understand what they
got, use it on the first try, and report what went wrong**. Everything here serves that reader.

> **Status:** working method, in force. The `skill-crafting-method` change compared it with the
> published methods: the governance rows stay skillery's own, the authoring and testing craft is
> cited from the methods below, and the method is not separated from this repo for now
> ([`catalogue-governance`](../../openspec/specs/catalogue-governance/spec.md)).

This document defines the method. The binding that mandates it is
[`AGENTS.md` → Method](../../AGENTS.md#method);
the structural references it routes to are listed in [§8](#8-where-things-live).

This folder is the method's one home; it is not a skill, is in no bundle and is never installed:
[`creating-skills.md`](creating-skills.md) (the authoring guide), [`skill-template.md`](skill-template.md),
[`agent-template.md`](agent-template.md), [`agent-skills-spec.md`](agent-skills-spec.md),
[`governance.md`](governance.md), [`catalogue-architecture.md`](catalogue-architecture.md), and how
this repo runs its own spine, hooks and releases.

---

## 1. Start from the person who installs it

Every skill and agent is written for three readers, in this order:

| Reader | What they need from you | Where they look |
|---|---|---|
| **The user** who installs a bundle | To know in one sentence what this does, when it fires, how to call it, and one worked example | The `description`, the Quick Start, the README's "I want to…" table |
| **The agent** that loads it | A description that triggers at the right moment, a lean body, detail on demand | Frontmatter, SKILL.md, `references/` |
| **The maintainer** who fixes it later | One owner per fact, a failure case, probes, a changelog line | `tests/`, the EPIC or PR, `CHANGELOG.md` |

If a change helps the agent but confuses the user, it is not done.

## 2. Principles

1. **One job.** A skill teaches one method; an agent does one job. "Review and fix" is two agents.
2. **Thin agents, thick skills.** An agent body carries role, job, dispatch contract and glue. Any
   reusable knowledge in an agent body is a defect: move it to the skill that owns it.
3. **One owner per fact.** A rule lives in exactly one skill; everything else cites it
   (`tests/ownership.yaml` is the tripwire). Duplication is the most common way a catalogue rots.
4. **Reference, don't copy.** External skills (superpowers, stream-coding, obsidian-skills, …) are
   dependencies, declared and linked. Vendor one only with the provenance note and the review set
   out below; never install from a directory sight-unseen.
   **Third-party content.** Read every file of an external skill, and every URL it tells the agent to
   read, before declaring or vendoring it (AST01). Pin it to a commit or content hash and record a
   provenance note: source, commit, licence, date, reviewer (AST02, AST07). A skill body never tells
   the agent to fetch and follow live remote instructions; snapshot them into `references/` (AST05).
   An agent gets the fewest tools its job needs, and a tool denial survives rendering to every CLI or
   is recorded as a gap (AST03, AST10). An agent that needs the project's code-intelligence tools may
   omit its tool list and inherit the session's, only if it denies `Agent`
   ([`agent-template.md`](agent-template.md)). Ids from the
   [OWASP Agentic Skills Top 10](https://owasp.org/www-project-agentic-skills-top-10/) (v1.0).
5. **Failure-first.** A skill or agent exists because an agent did something badly without it. That
   case is written down before the first line of the skill, and it becomes the acceptance test. The
   test is proportionate: a new skill, a boundary move or a discipline rule is proven by a behavioural
   baseline (the same scenarios without the skill, or with its previous version, then with it); a
   wording, link or description change is proven by probes only. How to run a baseline:
   superpowers [`writing-skills`](https://github.com/obra/superpowers/tree/main/skills/writing-skills)
   (7.0.0) and agentskills.io [*Evaluating skills*](https://agentskills.io/skill-creation/evaluating-skills).
6. **Trigger is the product.** The `description` is the only text the agent reads before deciding to
   load a skill. It says what the skill does and when to use it, in the imperative ("Use this skill
   when…"), in at most 320 characters for a `methodology` or `practice` skill and 200 for a `policy`
   or `template` skill, with a listed sum of 19,000 (`make lint` enforces them; the numbers stand
   once, in `tools/repo_lint/checks/listing.py`). A hidden skill (`disable-model-invocation: true`)
   is typed but never listed, so it has no cap. `metadata.type` names the skill's type
   (`facets.yaml` `skill_facets.type`). Add
   `Not for…` only where a near-miss probe needs it. Prove it with probes; the method is agentskills.io
   [*Optimizing descriptions*](https://agentskills.io/skill-creation/optimizing-descriptions).
7. **Progressive disclosure.** A skill has three tiers: a body read whenever it fires, references
   read when a pointer says so, and material (templates, scripts) never read as instructions, each
   within the budget of [the lean standard](creating-skills.md#the-lean-standard). Context is the
   scarcest resource.
8. **CLI-agnostic bodies.** A body names no CLI command forms or paths, so the text stays valid
   whichever agent CLI reads it (the `body_agnosticism` gate checks).
9. **Nothing secret, nothing local.** No hosts, credentials, ports, personal paths or client names in
   a skill or agent; method only.
10. **Installable or it does not exist.** A skill belongs to exactly one bundle; an agent to exactly
    one bundle; every external dependency is declared; a fresh install is the last check.
11. **A rule that must hold every time is a hook, not skill prose.** Declare its intent in
    [`hooks.yaml`](../../hooks.yaml), rendered per CLI; never in skill frontmatter
    `hooks`, which only Claude Code reads.
12. **Save effort on output, never on understanding.** A skill that tells an agent to do less (a
    minimal diff, a capped report, fewer runs) says what to cut from the output; reading, finding
    the cause and checking the result are never cut. The rule is *Diligence* in
    [`guardrails`](../../skills/guardrails).
13. **One session, one goal.** Each session is one iteration and states six fields before it starts:
    its goal, its inputs, its done condition, its stop condition, its output and its next trigger.
    State lives in files, so the next session starts from them. Why and which rules:
    [`token-economy.md`](token-economy.md).

## 3. Lifecycle — skills

**Change path.** New skill, rename, boundary move, retirement → an EPIC in `openspec/changes/`.
Wording, link, probe, or description tweak that moves no boundary → a direct PR from a feature branch.
When unsure, EPIC.

**How an EPIC is delivered.** skillery's own EPICs run the delivery loop of
[`epic-delivery`](../../skills/epic-delivery/SKILL.md): the main session leads, briefs the team,
reads each builder's reported `make validate` run. Builders run and report their own task gate; the
lead re-runs only on a named trigger. The lead runs `make validate` once before the stage's PR and
once after the fix round, and runs the loop scaled by the EPIC's appetite.

**Verification and validation.** As in any project ([`test-strategy`](../../skills/test-strategy/SKILL.md)),
agents verify and the owner validates. For skillery the two look like this:

| | Verification (built right?) | Validation (the right thing?) |
|---|---|---|
| What | `make validate`, the probes, the review, one fresh checker per stage | No scenario sign-off (R-0033): the traceability check, the acceptance demo and the clarity gate validate the scenarios. Acceptance: a **trial run** of the changed skill or agent on a real task or repo, shown against the EPIC's success measure. Validation review: at each release, did each EPIC since the last one deliver? |
| Who | agents | the owner decides; an agent prepares the evidence |
| Evidence | CI and the review findings | `evidence/acceptance.md` in the change (what was tried, where, the verdict, the date); review findings go into the next EPIC's `inputs/` |
| Docs | Docs a change makes false are fixed in the build; the `correctness` lens checks they agree with the change | Manuals and architecture pages are written in the docs stage after accept; the cold reader validates the task-oriented ones (`evidence/cold-read.md`). Rules: `epic-delivery` (`references/stage-loop.md`) and `technical-writing` |

A trial run replaces the acceptance demo: a skillery EPIC has no running application, but its skills
and agents can be used on real work.

**Name the type before you edit** an existing skill: it is recorded as `metadata.type`
(`methodology`, `practice`, `policy` or `template`; vocabulary in [`facets.yaml`](../../facets.yaml),
rule in [`catalogue-governance`](../../openspec/specs/catalogue-governance/spec.md)). Stay inside what
the type holds: a methodology fix changes its workflow file or phase prose; a practice fix its
procedure, principles or examples, a client-domain fact going to a reference file or profile; a
policy fix a rule, its id and its enforcement home; a template fix the copied file.

| # | Step | Produces | Route |
|---|---|---|---|
| 1 | **Decide it is a skill** — not an agent (acts), doc (narrates) or binding (mandates); not already owned; not already external | A one-line job statement | [`docs/development/governance.md`](governance.md), [`skill-inventory.md`](../skill-inventory.md), [`tests/ownership.yaml`](../../tests/ownership.yaml) |
| 2 | **Write the failure case** — the prompt, what came out, what should have | A dated note in the EPIC's `inputs/` or the PR | — |
| 3 | **Shape the boundary** — name, the `## Boundary & Related Skills` body section, owned facts, description-as-trigger | Frontmatter and boundary-section draft; `ownership.yaml` entries | [`docs/development/agent-skills-spec.md`](agent-skills-spec.md) |
| 4 | **Write it lean** — template, Quick Start with one worked example, "when not to use", details in `references/` | `skills/<name>/` | [`docs/development/skill-template.md`](skill-template.md), [`docs/development/creating-skills.md`](creating-skills.md) |
| 5 | **Prove it** — one positive probe, one near-miss probe for the closest neighbour; baseline or before/after per principle 5; evals with `skill-creator` (used as is) or the hand-started workflow `.github/workflows/plugin-eval.yml` | `tests/trigger_probes.yaml` entries; baseline or before/after in the PR | [`tests/trigger_probes.yaml`](../../tests/trigger_probes.yaml) |
| 6 | **Register and regenerate** — bundle (`bundles.yaml` + `make bundles`), the six facets, inventory, validate | Green `make validate` | [`AGENTS.md` → Maintain](../../AGENTS.md#maintain) |
| 7 | **Document for the user** — README "I want to…" row if it is a new entry point; CHANGELOG line in user language ("you can now…", not "refactored…") | README, CHANGELOG | [`README.md`](../../README.md) |
| 8 | **Ship** — conventional commit, PR, review; version only via the release flow | A release note users can read | [`skills/meaningfy-git-workflow`](../../skills/meaningfy-git-workflow), [`skills/meaningfy-release`](../../skills/meaningfy-release) |

## 4. Lifecycle — agents

Agents follow the same eight steps with four additions. The normative shape is
[docs/development/agent-template.md](agent-template.md).

- **Type before body.** Declare whether the agent is *delegated* (spawned for one job, returns a
  result), *lead* (plans, delegates, synthesises) or *scheduled* (runs unattended on a trigger,
  reports to a note or channel). The type decides what the dispatch contract must say and how each
  CLI renders it.
- **Dispatch contract, always.** Four short lists: what input it needs, what it returns, what side
  effects it may have, what it refuses. If the agent is fanned out (the `code-reviewer`, one run per lens or
  lens group), the contract states the unit of one run.
- **Report, always.** A `## Report` section says how the agent reports back: the base report of the
  `guardrails` skill plus the fields of its job, and what matters most.
- **Skills, not knowledge.** The `skills:` list is the agent's competence; the body may not restate
  a skill. If you find yourself writing method in an agent, stop and move it.
- **Tests in Gherkin, in this repo.** Scenario Outlines with Examples tables, values in the tables,
  variables in the step text, under `tests/features/`. An agent is "in" when its scenarios reference
  the installed skills by name.

Model names are family aliases (`opus`, `sonnet`, `haiku`).

## 5. Documentation standard — what every skill and agent must carry

A stranger must be able to use it from its own files, without asking the author.

**Every skill**

- `description`: what it does and when to use it (principle 6), listing the phrases that should
  fire it.
- **Quick Start**: the shortest path to a result, with one real worked example (input → output).
- **When not to use** (the boundary) and **Related skills** (cited by name, never restated).
- Detail in `references/`, each file named for its question (`principles-and-anti-patterns.md`, not
  `notes.md`), and linked from SKILL.md at the point of use.
- No "Overview" that repeats the description; no history; no TODOs (those are issues).

**Every agent**

- Description: the one job, and when a caller should pick this agent over doing it in the main
  thread.
- The dispatch contract (§4).
- Model and tools in frontmatter; bundle in `bundles.yaml`; nothing in the body that belongs in a skill.
- One example invocation in the README's build-loop or bundle table.

**Every bundle**

- One row in the README "What's inside" table: who installs it and why.
- Its external dependencies named with install commands, in `docs/environment/`.

**Every change users will notice**

- A CHANGELOG line written for the installer, not the author: what they can now do, what they must
  do (reinstall, rename), what went away and what replaces it.

## 6. Installability and reuse

- **One bundle per role ("the hat you wear").** A released skill is in exactly one; an agent in
  exactly one. Membership is declared once, in `bundles.yaml`.
- **Only released items are installable (hard rule).** A skill or agent listed in no bundle is work
  in progress: it may live on `develop`, the catalogue map lists it under "Unreleased (WIP)", nothing
  released may depend on it (`wip_isolation`), and the `releases` branch leaves it out.
- **One source, one release branch.** Every install reads the `releases` branch, which
  moves only at a release and carries the release tags: the Claude marketplace
  (`meaningfy-ws/skillery#releases`) and
  `npx skills add meaningfy-ws/skillery#releases`. How a release is cut and published:
  [`releasing.md`](releasing.md).
- **Declared dependencies.** External skills, MCP servers and tools a bundle needs are listed where
  the user installs (`docs/environment/setup.md`), with the exact command and the version that was
  tested.
- **Fresh-install check before release.** A clean machine or profile installs the bundle, lists the
  loaded skills, and runs one Quick Start. If the count or the names are not what the README says,
  it does not ship.
- **Versioning.** One `VERSION`; semver; breaking = a user must do something (reinstall, rename, move
  a file). Release notes repeat the CHANGELOG lines that need action, first.
- **Reuse test.** Before adding a skill, ask who the second user is. A skill with one user and one
  project is a project file, not a catalogue entry.

## 7. Feedback and improvement loop

Defects and ideas arrive as **GitHub issues**; they leave as probes, fixes, EPICs or a documented
"won't do". Templates under [`.github/ISSUE_TEMPLATE/`](../../.github/ISSUE_TEMPLATE/) ask for exactly
what the loop needs; the `skillery-feedback` skill teaches any agent to fill them from a session. A vault `kind: skill-change` note is a valid intake for a defect: its sections
are the defect form's fields, so copy it into a **Defect** issue field by field, then mark the note
`Filed #N`.

| I want to… | Open | It becomes |
|---|---|---|
| Report a skill or agent that misbehaved | **Defect** — the prompt, what came out, what should have, which CLI, which version | A failure case (§3 step 2) → a fix in the owning skill + a probe; or a line in a batch EPIC such as `fix-accumulated-skill-defects` |
| Report a skill firing when it shouldn't (or not firing) | **Defect**, tagged `trigger` | A near-miss probe + a description change |
| Ask for a new skill or agent | **Request** — the job, who the second user is, what exists today, the failure case | A triage decision: reference an external skill / extend an existing one / shape an EPIC / decline with reason |
| Report an install or docs problem | **Defect**, tagged `install` or `docs` | A direct PR |
| Propose a change to the method itself | **Request**, tagged `method` | An edit to this document via PR, or an EPIC if it changes a gate |

Rules of the loop:

- **Every defect is reproducible or it is a question.** The template asks for the prompt and the
  output; without them the issue is answered, not fixed.
- **Fix where the fact lives.** The owner is found through `skill-inventory.md` and
  `ownership.yaml`; the fix never lands in a second place.
- **No fix without a probe or a test.** A description change ships with a probe; an agent change
  ships with a scenario.
- **Triage weekly, batch small fixes.** Small defects are collected and shipped as one batch EPIC per
  cycle; trigger and docs fixes may go straight to PR.
- **Close with the release.** An issue is closed by the PR that fixes it and named in the CHANGELOG
  line, so the reporter can find the version that carries the fix.
- **Say no in writing.** A declined request gets a one-paragraph reason and, where it exists, the
  external skill or the existing skill that covers it.

## 8. Where things live

This is the register of every documentation view in the repo. A file under `docs/`, or `README.md`,
`AGENTS.md` or `CLAUDE.md`, that no row matches fails `make validate` (`doc_register_complete`).
A view is an exact path from the repo root, or a folder written `folder/**`, which covers every file
at any depth below it.

| View | Kind | Source or topic | Rendered by |
|---|---|---|---|
| `docs/index.md` | hand-written | The documentation site's home page; its role list is generated from [`bundles.yaml`](../../bundles.yaml) between `GENERATED` markers | `make skill-inventory` (that list) |
| `docs/bundles/**` | hand-written | One page per bundle and the chooser: purpose and uses written by hand; the blocks between `GENERATED` markers come from [`bundles.yaml`](../../bundles.yaml), [`dependencies.yaml`](../../dependencies.yaml) and the skill, agent and workflow files | `make skill-inventory` (those blocks) |
| `docs/skill-inventory.md` | generated | [`bundles.yaml`](../../bundles.yaml), [`facets.yaml`](../../facets.yaml), the skill and agent files | `make skill-inventory` |
| `docs/use-cases.md` | generated | the use-case catalogue [`architecture/use-cases/`](../../architecture/use-cases/) (one White use case per folder, `use_case_catalogue` check) and [`facets.yaml`](../../facets.yaml): the gap map by area | `make skill-inventory` |
| `docs/development/agent-roles.md` | generated | the role inventory [`role-inventory.json`](../../skills/guardrails/assets/role-inventory.json): each role's model, effort and tool ceiling | `make skill-inventory` |
| `docs/development/architecture-artefacts.md` | generated | the scaffold's [registry of artefacts](../../skills/project-setup/assets/templates/architecture/modules/architecture/examples/artefacts.csv): who confirms and what checks each artefact of a project | `make artefact-overview` |
| `architecture/modules/architecture/pages/index.adoc` | hand-written | the catalogue's conceptual model (class view source `docs/development/catalogue-architecture.class.puml`), where each class lives, the area↔domain mapping, the target structure and the built agents | — |
| `docs/development/catalogue-architecture.md` | hand-written | a pointer to the architecture index page | — |
| `docs/future-features.md` | hand-written | the features still to build: use cases, bundle, agents and skills to build, material needed and in hand, and the change (`use_case_changes_registered` checks every partial or missing use case's change is listed) | — |
| `docs/development/roadmap.html` | generated | [`openspec/roadmap.yaml`](../../openspec/roadmap.yaml) and the change folders under `openspec/changes/`, as a page for a browser: a fold per initiative with the priority groups of the roadmap file inside it (critical, normal, tickets, deferred) and a collapsed group of its implemented EPICs, a row per EPIC, a column per wave, a chip per stage (done, being built, ready, waiting) from its `tasks.md`, with progress figures, each EPIC's hand-over summary (first paragraph of `## Done`) and the archive log dated by folder name | `make roadmap` |
| `tests/evals/README.md` | hand-written | how to run trigger sets and outcome suites, isolated and within an approved spend | — |
| `README.md` | hand-written | What the catalogue is and how to install it | — |
| `AGENTS.md` | hand-written | The repo operating rules for any CLI, and the pointer `CLAUDE.md` adds to | — |
| `CLAUDE.md` | hand-written | Claude Code-only additions to `AGENTS.md` | — |
| `docs/development/README.md` | hand-written | How skills and agents are built, changed and accepted | — |
| `docs/practice/README.md` | hand-written | How the bundles chain; its list of all workflows and agents is generated between `GENERATED:bundle` markers | `make skill-inventory` (that list) |
| `docs/practice/roles-and-raci.md` | hand-written | Roles and who is accountable | — |
| `docs/environment/setup.md` | hand-written | Installing, verifying, updating and uninstalling; external dependencies; its external-skills table is generated from [`dependencies.yaml`](../../dependencies.yaml) | `make skill-inventory` (that table) |
| `docs/glossary.md` | hand-written | One sentence and a source link per term the other pages use before explaining it | by hand, when the source's definition changes |
| `docs/environment/openspec-setup-guide.md` | hand-written | Setting up OpenSpec in a project | — |
| `docs/bundles/vault-assistant/vault-assistant.md` | hand-written | Using the vault-assistant bundle | — |
| `docs/bundles/meaningfy-sales/sales-agent.md` | hand-written | Setting up and scheduling the sales agent | — |
| `docs/bundles/meaningfy-devops/devops-agents.md` | hand-written | Running the devops agents; the unattended runtime contract | — |
| `docs/bundles/meaningfy-core/communication.md` | hand-written | How the voice and communication skills fit together, what they cover, how to extend them | — |
| `docs/bundles/meaningfy-core/rules.md` | hand-written | How the three rule skills learn, apply and review the owner's rules, and what they need | — |
| `docs/environment/token-setup.md` | hand-written | Where session tokens go, which settings cut them, how to measure and roll back | — |
| `docs/rules/**` | generated | This repository's rules for agents, one note per rule (`P-NNNN`), approved by the owner | the rulebook script (`rules.py add --store repo`) |
| `docs/development/langfuse-deployment-spec.md` | hand-written | The Langfuse deployment rule-steward needs, specified for the infrastructure stacks repository | — |
| `docs/environment/langfuse-setup.md` | hand-written | Connect a machine to Langfuse: the plugin for the CLI and Claude Desktop, the user id, the read variables | — |
| `docs/environment/mcp-setup.md` | hand-written | The MCP servers the bundles use; its dependency table is generated from [`dependencies.yaml`](../../dependencies.yaml) between `GENERATED:dependencies` markers | `make skill-inventory` (that table) |
| `docs/development/external-dependencies.md` | hand-written | The external-dependency register; its tables are generated from [`dependencies.yaml`](../../dependencies.yaml) between `GENERATED:dependencies` markers | `make skill-inventory` (those tables) |
| `docs/environment/context-commands.md` | hand-written | The context commands and what each costs | — |
| `docs/environment/opencode-retired.md` | hand-written | Why the second CLI's distribution was retired and what a user of it does | — |
| `docs/practice/ai-coding/**` | hand-written | The AI-assisted build lifecycle and its role playbooks | — |
| `docs/practice/ai-consulting/**` | hand-written | The advisory runbook, methods and playbook | — |
| `docs/practice/ai-sales/**` | hand-written | The sales runbook, service offers and playbook | — |
| `docs/practice/engineering-standards/**` | hand-written | Engineering standards for Meaningfy code projects | — |
| `docs/practice/philosophy/**` | hand-written | Essays on working with an LLM | — |
| `docs/development/usage-reports/**` | hand-written | Dated usage reports of how the catalogue is used in real sessions | — |
| `docs/development/governance.md` | hand-written | Artifact types and placement rules | — |
| `docs/development/token-economy.md` | hand-written | The token economy: why, target shape, how each rule by id is kept and where it lives, and the reasoning; cites the requirement catalogue, never restates a rule | — |
| `docs/development/mods.md` | hand-written | The Mod type for developers: structure, state contract, bundling, checks | — |
| `docs/development/quality.md` | hand-written | The Quality check type for developers: add a Semgrep rule, an external source or a tool, and how skillery tests them | — |
| `docs/bundles/meaningfy-building/conformance-and-drift.md` | hand-written | How to run `make check-profile` and `make check-setup` in a scaffolded project and read their lines | — |
| `docs/bundles/meaningfy-building/architecture-records.md` | hand-written | How to keep, check and query the architecture records of a scaffolded project | — |
| `docs/bundles/meaningfy-navigator/navigator.md` | hand-written | Using the navigator mod (CLI and desktop): install, progress report, commands | — |
| `docs/development/orca-bot.md` | hand-written | The Orca bot `skillery-lead`: its soul, settings, hooks and automations, and how to re-create them | — |
| `docs/development/orca-bot-guide.md` | hand-written | Working with the bot: your part of an EPIC, what the bot picks up, when it needs you | — |
| `docs/development/orca-bot-new-project.md` | hand-written | Setting up a delivery bot for another repository | — |
| `docs/development/workflow-engine.md` | hand-written | Why skillery has its own workflow engine (navigator), how it works, its limits, and how it compares with LangGraph and other tools | — |
| `docs/development/agent-skills-spec.md` | hand-written | The skill file format and metadata | — |
| `docs/development/skill-template.md` | hand-written | The skill file template | — |
| `docs/development/creating-skills.md` | hand-written | Step-by-step authoring, structure, scripts, assets | — |
| `docs/development/agent-template.md` | hand-written | The agent contract (type, dispatch, body cap) | — |
| `docs/development/spine.md` | hand-written | How skillery runs its own spine (OpenSpec + the `meaningfy` schema) | — |
| `docs/development/workflows.md` | hand-written | The OpenSpec verbs and how superpowers lands in the spine | — |
| `docs/development/epic-change-memory-mapping.md` | hand-written | EPIC ≡ change, and memory = `openspec/specs/` + `context:` | — |
| `docs/development/lessons-loop.md` | hand-written | How lessons flow back into skills and specs | — |
| `docs/development/upgrading-to-5.md` | hand-written | How to upgrade a project from 2.x, 3.x or 4.x to the 5.x setup | — |
| `docs/development/releasing.md` | hand-written | Skillery's release convention: install only from the `releases` branch, tags on it, and the release steps | — |
| `docs/development/use-case-template.md` | hand-written | How a use case is written: the Cockburn core plus slices, artefacts, evidence and the feedback loop (`use_case_catalogue` checks its sections) | — |
| `docs/development/hooks.md` | hand-written | The hook intent register (`hooks.yaml`) and how to read it | — |
| `docs/development/hook-bindings.md` | hand-written | How each hook intent is bound on each CLI | — |
| `docs/environment/global-prompt.md` | hand-written | A developer's personal always-on routing prompt | — |
| `CONTRIBUTING.md` | hand-written | Submission checklist and PR process | — |
| `tests/ownership.yaml` | hand-written | Which skill owns which fact | — |
| `tests/trigger_probes.yaml` | hand-written | Trigger probes per skill | — |
| `facets.yaml` | hand-written | The facet vocabulary | — |
| `dependencies.yaml` | hand-written | The external dependency register: one entry per plugin, skill-pack, CLI tool or MCP server the catalogue references (`dependencies_register` check) | — |

Routing for questions the table does not answer by name:

- Placement rules: [`docs/development/governance.md`](governance.md); authoring:
  [`docs/development/creating-skills.md`](creating-skills.md); the agent contract:
  [`docs/development/agent-template.md`](agent-template.md).
- Fact ownership and probes: [`tests/ownership.yaml`](../../tests/ownership.yaml),
  [`tests/trigger_probes.yaml`](../../tests/trigger_probes.yaml); facets:
  [`facets.yaml`](../../facets.yaml); per-skill purpose, facets and dependencies:
  [`skill-inventory.md`](../skill-inventory.md).
- Operating rules: [`AGENTS.md`](../../AGENTS.md); installing:
  [`environment/setup.md`](../environment/setup.md).
- Commits, branches, PRs: [`skills/meaningfy-git-workflow`](../../skills/meaningfy-git-workflow);
  versions and releases: [`skills/meaningfy-release`](../../skills/meaningfy-release); roles:
  [`roles-and-raci.md`](../practice/roles-and-raci.md).

## 9. Definition of Done

A skill or agent change is done when every line below is true. It is the review checklist.

- [ ] A failure case is recorded (EPIC inputs or PR).
- [ ] One job; the description says what and when (principle 6); a `## Boundary & Related Skills`
      body section is present.
- [ ] Test proportionate to the change (principle 5): a baseline run for a new skill, a boundary move
      or a discipline rule; probes only for wording, links and descriptions.
- [ ] No fact is stated that another skill owns (`ownership.yaml` checked or updated).
- [ ] SKILL.md is lean; detail is in `references/`; Quick Start has one worked example.
- [ ] Agent: type declared, dispatch contract present, body holds no method, scenarios in
      `tests/features/`.
- [ ] Probes: one positive, one near-miss; before/after kept.
- [ ] Exactly one bundle; the six facets of `facets.yaml` declared; `make skill-inventory`; `make bundles` if membership
      or agent frontmatter changed; `make validate` green.
- [ ] Licence and provenance recorded for vendored or third-party content — per-skill `LICENSE.txt`
      where it differs from the repo's, `THIRD_PARTY_NOTICES.md`, and a provenance note (source,
      commit, licence, date, reviewer) per [principle 4](#2-principles).
- [ ] README row if it is a new entry point; CHANGELOG line in user language; issue referenced.
- [ ] Fresh install shows the expected skills (release-time).
- [ ] The iteration contract is stated (principle 13): goal, inputs, done, stop, output and next
      trigger.
- [ ] Scenario evidence is attached where `tests/scenarios/` holds a scenario for the change; a
      model spend to produce it happens only after the owner accepts the lead's proposal (X-12). A
      scenario with no baseline is a recorded skip: the decision in the change's `decisions-log.md`
      that cut it (`scenario-runner` D-40), and `affected` keeps listing it.
- [ ] EPIC: the PLAN passed its clarity gate (no scenario sign-off, R-0033); the trial-run acceptance recorded in `evidence/acceptance.md` before archive ([§3](#3-lifecycle--skills)).
