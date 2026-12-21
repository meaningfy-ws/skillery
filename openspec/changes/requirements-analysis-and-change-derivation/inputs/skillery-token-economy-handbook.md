# Skillery token economy handbook

Dec 14, 2026 · @Eugeniu Costetchi

## The meta principle

Token cost is context size times the number of turns that re-send it, and every turn after a cache expiry pays that size in full. An economical method therefore keeps each context small, short-lived and single-purpose, and keeps the state in the repository, not in any session.

Four rules follow from it:

1. **State lives in files, sessions are disposable.** The PLAN, the hand-over note, the PR body and `design.md` are the memory. A session that dies loses nothing.
2. **The coordinator routes, it does not read.** The coordinator's context is the most expensive in the system, because it is re-sent on every wake for the life of the session. It holds reports and verdicts, never code, diffs or test logs.
3. **One cold read per artefact.** Each diff, design or page is read in full by one fresh context with a clear question. A second full read needs a reason that the first could not answer.
4. **Machines check, agents judge.** Anything a deterministic tool can decide (tests, lint, CI, impact, the merge condition) runs quietly, its full output in a log file, and only its verdict and exact failures enter an agent's context. Local gates are the merge gate; CI is advisory.

The Skillery methodology is sound: shaping, the clarity gate, stages, four eyes and people validating. The cost comes from where its steps run, not from the steps.

## The meta mistakes across Skillery

The skills optimise for rigour and traceability, and leave cost to emerge from the topology. Seven patterns account for it.

| Mistake | Where it shows | Cost |
| --- | --- | --- |
| The session is the unit of work | `epic-delivery`: "one session runs an EPIC from its first stage to its archive"; `guardrails` §6 exempts the stage merge from its own fresh-session rule | Context grows across stages; compaction re-reads it; idle waits expire the cache |
| The coordinator does the work | The lead reads diffs, spot-checks, commits, runs full gates and impact, applies light chores | The most re-sent context fills with code and logs |
| Rigour by repeated cold reads | Reviewer, tester and checker each read the same stage diff in full; epic-end set reads it again | Three to four full reads per stage |
| Generate, then prune | The tester writes tests freely; a builder later sorts and deletes the ones not needed | Two contexts to produce discarded output |
| Checks run inside agents | `ci-lanes: partial` default: the lead runs the full gates at Challenge and again (T3); CI runs them a third time | Test output in context; waits that expire the cache |
| Granularity tuned for correctness only | `task_max_files: 3`, one builder per task, \~20k tokens setup per spawn (39k general-purpose) | A LARGE epic starts \~35 fresh contexts: roughly 1–2M input tokens of setup and re-reading |
| Runtime assumed, not designed | The team is Claude Code in-process subagents; the lead must stay alive while they run | No event-driven waking; no second engine; no off-hours runs |

A further pattern runs through all seven: each skill was tuned in isolation, so nobody owns the cost of a whole epic. The check ledger gives every check one owner, but no ledger gives every token one owner.

## Target shape: same method, economical execution

Keep every step of the method; change who runs it, how long they live and what they read. A coordinator lives for one stage, sleeps between events and dies at the merge; workers are disposable; CI is the gate; the repository is the only memory.

| Element | Today | Target |
| --- | --- | --- |
| Session span | One session per EPIC, compaction after each merge | One fresh coordinator per stage, started from `handover.md` |
| Lead reads | Report, `diff --stat`, spot-checks, upstream findings, gate output | Report and `diff --stat` only; verdicts, never logs |
| Waiting | Lead stays alive while builders and gates run | Lead ends its turn; it is woken by a worker report or a CI event |
| Full gates | Lead runs them locally twice per stage, CI a third time | Local full gates are the merge gate (owner, 2026-12-14): green locally on the head commit, run once per stage and once after a fix pass that changed code; quiet output, verdict and exact failures only; CI advisory. Builders keep the narrow task gate |
| Builders | One per task | One per stage for small tasks in sequence; a separate one for the riskiest or a big task |
| Four eyes at MEDIUM+ | Reviewer + tester + checker, three full reads | Review (correctness lens absorbs traceability) + tester; a narrow verifier reads only the fix diff and accepted findings |
| Tester | Writes freely, later pruned | Names the existing test per invariant, writes only what is missing, in the right feature file |
| Impact analysis | At planning, at stage start and before the stage commit | Once at planning, pasted into `tasks.md` |
| Docs stage | Full LARGE review set | Cold reader and docs gate |
| Models | Builders and checkers on Sonnet; gate subagents inherit | Haiku for mechanical work, Sonnet for build and review, Opus only for shaping and hard calls; clarity gate on Sonnet |

## Role of Orca

Orca does not make a single worker cheaper: an Orca worker is a full Claude Code or Codex session with the same setup cost as a subagent. It removes the cost around workers: idle waiting, contexts that keep growing, and work that only runs while the laptop is open.

| Method element | Orca mechanism | What it saves |
| --- | --- | --- |
| Lead, one per stage | Orchestration Run: `run-create`, tasks from `tasks.md`, `worker-start`, then end the turn | No idle waits; woken only by `worker_done`, `ask` or a stop |
| Builder, fixer | Worker in the stage worktree (`--worktree current`), sequential; parallel only on disjoint files | Reports capped at 40 lines; output never enters the lead |
| Tester after the riskiest task | Worker in a child worktree (`--worktree new-child`), in parallel with the next builder | Parallelism without growing the lead |
| Reviewer, verifier, cold reader | Read-only workers, started in one batch | One cold read each |
| Developer questions (scope, breaking change) | Decision gates; "Needs you" on mobile | Only that task blocks; everything else carries on |
| Next stage | Bot automation on "PR merged", precheck: `handover.md` names a next stage | Fresh coordinator per stage, at zero cost when nothing is next |
| CI failure | Bot automation on a failed check, starts one fixer worker | No agent re-runs the suite |
| Second engine | `--agent codex` for builders and fixers; Claude for planning, review and the lead | Spreads load across two subscriptions |
| Off-hours runs | Remote Orca Server on a machine Meaningfy controls (Mac mini or VPS); Orca sells no hosting | Unattended stages run overnight under the skill's unattended rules |

Settings to change on every bot: turn off **Look around** (every 4 hours, 8 AM to 8 PM on weekdays by default) and set **Memory upkeep** to weekly. Epic state stays in the repository, never in the bot's `MEMORY.md`.

Orchestration is marked experimental in Orca and must be enabled under Settings → Experimental. Sources: [Orca bots quickstart](https://orca.dev/docs/bots), [Orchestration](https://orca.dev/docs/cli/orchestration), [Scheduled automations](https://orca.dev/docs/cli/automations), [Ways to run Orca](https://orca.dev/docs/ways-to-run).

## End-to-end workflow, brainstorm to merge

Decision (2026-12-14): improve the skills first, so they work in short iterations; add Orca bots second, to automate the hand-off between iterations. Skills alone already capture most of the savings; bots add the plumbing, not the steps.

| Phase | Who runs it | Session shape | Change from today |
| --- | --- | --- | --- |
| Brainstorm | Developer with an interactive session | Short, human-paced | None |
| Shape the EPIC (`proposal.md`) | `epic-planner`, Opus | One session per EPIC, ends at the saved proposal | Fresh session after the proposal instead of compaction |
| Plan and gate (`design.md`, `tasks.md`) | `epic-planner`; gate runs on Sonnet | One session, ends at the closing decision round | Impact pasted into `tasks.md`; stages may be marked bundled |
| Build, stage by stage | Coordinator per stage; builders, tester, reviewer, verifier as workers | One fresh coordinator per stage; ends at the merge | Replaces the single epic-long session |
| Accept, docs, archive | Coordinator for the close; developer validates | One session | Docs stage reviewed by the cold reader only |

The number of build stages follows the appetite: TINY and SMALL usually one stage, MEDIUM a few, LARGE and up several, HUGE split into EPICs first.

**What holds the automation.** No long-lived session orchestrates the others. Inside a stage, Orca wakes the coordinator on each `worker_done`; it releases that worker and starts the next. Between stages, triggers start a fresh coordinator: a merged PR or a failed check on GitHub, a schedule, Slack, Linear, or a webhook that any script can call when a session ends. Continuity lives in the repository and `handover.md`.

**Hermes and similar hosted agents** are worth it only for a hosted, always-on runtime; a Remote Orca Server that Meaningfy runs covers the same need.

## Iteration contract: one session, one goal

Every session in the method is an iteration with one precisely stated goal, and it ends when that goal is met or a stop is reached. The skills must state, for each session type:

1. **Goal**: one sentence, checkable ("stage 2 of `<id>` merged with CI green").
2. **Inputs**: the files it starts from, by path (the hand-over note, the PLAN, the stage's tasks); nothing from a previous conversation.
3. **Done condition**: the artefact or event that ends it (a saved `proposal.md`, a passing gate, a merge).
4. **Stop condition**: what ends it unfinished, written under *Open* in `handover.md`.
5. **Output**: the files it leaves behind for the next session.
6. **Next trigger**: what starts the next session (the developer, a merge, a CI event).

A session with no stated goal, or one whose goal spans several artefacts, is the anti-pattern this handbook targets.

## Agents: leads and workers

An agent is a role with a fixed definition (model, tools, skills it preloads, dispatch contract); the session that plays it stays short.

- **Lead.** A session persona that talks to the owner and coordinates one workflow. Under the iteration contract its goal is one phase or one stage, not the whole activity; in Orca it is the coordinator of one Run.
- **Worker.** A delegated agent with one narrow job and a short report; in Orca it is a worker in its own worktree. Orca's launch options take only model and effort, so the task spec names the agent file the worker follows.
- **Opponent.** A worker whose job is to attack another's output (reviewer, tester, verifier, adversarial reader); it gets an agent of its own rather than a general-purpose subagent, because a named agent has a fixed model, tools and report and a lower setup cost.
- **Every agent** declares its goal per session, the skills it loads, the minimum tools and MCP servers, and its model.

## Skillery-wide rules

Two rules the owner set on 2026-12-14, for every activity, not only coding.

**R1. Decide by recommendation, escalate only what cannot be undone.** Each activity pairs a proponent with an opponent, and their exchange produces a recommendation. A running session takes that recommendation, records it as a decision the owner reads afterwards, and asks only for a scope change, a breaking change or an irreversible step. In Orca, an escalation is a decision gate under *Needs you*; only that task waits.

**R2. Every activity has a proponent and an opponent.** The proponent produces the work; a fresh opponent attacks it from the side that would be hurt by it, and the proponent revises. The opponent reads once, cold, with stated criteria (meta principle, rule 3).

**R3. Systems of record first (owner's hard rule, 2026-12-15).** Never manage or organise in Markdown what a running system can hold. Operations live in their systems: projects, issues, work logs, OKRs and delegations in Jira; CRM, campaigns, accounting, HR, contracts and signatures in Odoo; rules in NocoDB. Markdown is for working: prose, brainstorming, sessions, drafts and artefacts, linking to the records it concerns. An agent that would create a list, a register or a tracker in the vault first checks whether Jira or Odoo holds that kind of record.

To make R2 enforceable: one rule in `guardrails` §5, a mandatory `## Review profile` in every skill that produces a deliverable (succeeds, fails, attack lines, the opponent's role or roles), and a lint check that fails a producing skill without one.

## How Skillery is organised today

Skillery has four layers of skill plus agents and mods; only eight skills carry a methodology, and each methodology lives in a machine-readable workflow file that the navigator mod reads.

| Layer | What it is | Examples | Count |
| --- | --- | --- | --- |
| Methodology owner | A skill with a `*.workflow.json`: phases, each with *succeeds* and *fails* criteria, gates and expected skills | `epic-planning` (shaping), `epic-delivery`, `architecture`, `conceptual-modelling`, `meaningfy-release`, `technical-writing` (documentation), `infrastructure-operations` (devops), `sales-operations` | 8 |
| Practice | One craft, invoked inside a phase; a workflow names it under `expect` | `cosmic-python`, `test-driven-development`, `bdd-gherkin`, `clarity-gate`, `meaningfy-code-review`, `estimation`, `proposal-writing` | about 30 |
| Reference | Policy or catalogue read by other skills (`invocation: reference`) | `guardrails`, `writing-antipatterns`, `stage-check`, `modelling-conventions`, `sales-pipeline-custody`, `vault-conventions` | 9 |
| Governance | Rules, routing and learning about the method itself | `rulebook`, `rule-learner`, `rule-steward`, `skill-orchestration`, `skillery-feedback`, `session-retrospective` | 6 |

Agents are roles that preload skills (`implementer` preloads `cosmic-python`). Mods are hooks (`rules-first`, `quiet-tools`, `no-shell-edits`, `no-poll-loops`, navigator). Skills link to each other through a *Boundary* section (Owns, Delegates, Related) and through `test-strategy`'s matrix codes (VAL, VER, ADQ, ROB, CLR, RSK). Two hubs carry the cross-cutting rules: `guardrails` for agent behaviour, `test-strategy` for how success is judged.

### What this means for the rework

- **The iteration goals already exist.** Every phase in every workflow file has *succeeds* and *fails* criteria. Make one session equal one phase (or one stage inside `apply`), and the phase's *succeeds* line is the session's goal. Today the prose says the opposite: one session runs the whole workflow.
- **The opponent is not part of the workflow model.** Only `epic-delivery` has a `reviews` block; documentation has a `cold-read` phase and modelling a `review` gate; sales, release, architecture and devops name no opponent. Add an `opponent` field per phase to the workflow schema, so the lint and the navigator can check R2 instead of each skill's prose.
- **A methodology is spread over many files.** A phase points to its owner, its references and its delegated skills, and an agent follows each pointer into its context. Each phase should list exactly what to load, so a short session reads only that.

## Skill types: four classes

Decision (2026-12-14): every skill has exactly one of four types. The test that keeps a type separate is that it is loaded differently; a candidate class that loads like an existing one merges into it.

| Type | Answers | Loaded | Holds | Examples today |
| --- | --- | --- | --- | --- |
| Methodology | When, in what order, with which goal and which opponent | Once, by the coordinator of a session; only the current phase's part | The workflow file (phases, *succeeds*/*fails*, gates, opponent per phase) and short prose | `epic-planning`, `epic-delivery`, `architecture`, `meaningfy-release`, `rulebook`, `skill-orchestration` |
| Practice | How to do one craft well | By the worker doing that craft, for one task | Procedure, principles, anti-patterns, worked examples | `cosmic-python`, `test-driven-development`, `bdd-gherkin`, `clarity-gate`, `estimation` |
| Policy | What must or must not happen, and the owner's preferences | Pasted into briefs, or applied by hooks; never read in full by a worker | Rules with ids, thresholds, hooks and checks that enforce them | `guardrails`, `writing-antipatterns`, `meaningfy-voice`, `infrastructure-security`, the mods |
| Template | Artefacts to copy as they are | Copied by a script or a worker; not reasoned over | Files, configurations, scaffolds, document skeletons | `project-setup` scaffolds, `epic-delivery` brief and hand-over templates |

Two candidate classes were merged:

- **Enforcement into Policy.** Hooks and code are a policy made mechanical; the rule and its hook live together.
- **Governance into Methodology.** Rule learning, routing and retrospectives are methodologies whose subject is the method itself.

Preferences are soft policy and live in the rulebook, not in a separate class.

### Rules that follow

- A skill that mixes types is split. `epic-delivery` today is methodology plus practice (briefs) plus template (`handover.md`, `builder-brief.md`) plus policy (authority, merge policy).
- A methodology skill names, per phase, the practice skills, policies and templates that phase loads, and nothing else.
- A policy skill keeps every number in one data file (as `guardrails` does with `session-thresholds.json`), so briefs and hooks quote it without loading prose.
- The type is a frontmatter field (`type: methodology | practice | policy | template`), replacing today's mix of `invocation` and `posture`, and the lint checks it.

## Skillery-level requirements

Skillery already governs its catalogue through `bundles.yaml`, `dependencies.yaml`, `facets.yaml`, `skill-budget.yaml`, `hooks.yaml`, `docs/development/governance.md` and the checks in `tools/repo_lint` (`make validate`). These requirements extend that governance; the current gaps are in the Skillery audit findings doc.

1. **SY-1 Core is the platform.** Every bundle depends on core; core holds policies, shared practices, the four types and the schemas (see core bundle requirements).
2. **SY-2 One schema.** The workflow schema (phases, goal, loads, opponent, next trigger) and the agent schema are defined once.
3. **SY-3 Lint.** CI enforces the skill, bundle and core requirements.
4. **SY-4 Acyclic dependencies.** A hard reference creates a declared, rendered dependency; a *Related* mention is soft and is never loaded.
5. **SY-5 Rules in one home.** The meta principle, R1 and R2 live in `guardrails`.
6. **SY-6 Cost observability.** Each session records tokens per phase, so baselines can be measured.

### What a complete bundle ships

A manifest with role and rendered dependencies; a README and CHANGELOG; skills, each of one type; per methodology a workflow file, its lead, worker and opponent agents, templates and scripts; hooks for the policies it enforces; evals; and the runtime binding for Orca.

## When a bundle is complete

A bundle is complete when a fresh, short session can pick up any of its jobs and finish it without asking the owner anything beyond R1's escalations. Six criteria make that checkable.

1. **C1 Role and dependencies.** One role in one sentence; every dependency declared and rendered, core included.
2. **C2 Complete methodologies.** Each has a workflow file; each phase states goal, loads, done condition, proponent, opponent and next trigger.
3. **C3 Agents per iteration.** Each agent has one goal per session, names the skills it loads and has the minimum tools.
4. **C4 Explicit economics.** A model per role and per phase, and structural limits a session can act on: sessions, workers and review runs per appetite. Token and money figures are measured baselines from the scenarios, never limits given to a session.
5. **C5 Runs unattended.** A decision policy (R1), escalation only for what cannot be undone, and an Orca binding for its triggers.
6. **C6 Proves itself.** Lint clean, trigger probes, README and CHANGELOG, and the scenario evidence below.

## Test-driven skill development

Decision (2026-12-14): every skill and bundle change is backed by empirical evidence from a mock scenario, compared across versions, the way test-driven development backs a code change.

**Where scenarios live.** In the Skillery repository under `tests/scenarios/<bundle>/<methodology>/<scenario-id>/`, next to the existing `tests/evals`, `tests/fixtures` and `tests/features`. Each methodology has at least one scenario.

**What a scenario holds.**

| File | Content | Example (building, delivery) |
| --- | --- | --- |
| `input/` | The seed the methodology starts from | A tiny repository with a gated SMALL PLAN |
| `expected.md` | What good looks like: outcomes, decisions, artefacts, the opponent's expected findings | PR merged, CI green, one Critical finding fixed, `handover.md` committed last |
| `limits.yaml` | Model per role and structural limits (sessions, workers, review runs); the runner adds the measured tokens and cost as the baseline | Lead on Sonnet, builders on Sonnet, mechanical edits on Haiku; 1 coordinator session, at most 4 workers |
| `score` | A deterministic check for code; a rubric for prose, scored by a judge | `make check-all` plus a rubric over the PR body |

**The loop.**

1. **Red.** Before changing a skill, write the new expected behaviour into a scenario and run it on the current version; it fails.
2. **Green.** Change the skill until the scenario passes.
3. **Replay.** A runner starts the methodology on every affected scenario in fresh headless sessions, with tracing on; each trace is tagged with skill, bundle version, scenario and phase.
4. **Compare.** Score, decisions taken, sessions, tokens and cost against the previous version's baseline, as an experiment in the telemetry tool.
5. **Gate.** The change merges only when no scenario's score drops, its structural limits hold, and measured cost rises no more than an agreed margin over the previous baseline (proposal: 15%), unless the increase is a recorded decision.

**Models yes, token budgets no.** Decision (2026-12-14): skills and agents state which model runs each role, because a session can act on that. They state no token or money budget, because nobody can estimate one well in advance and a session cannot act on a token count; `guardrails` already says the task definition bounds a run and no budget is added. Cost is controlled by structure (short sessions, few contexts, cheap models where they suffice) and checked after the fact against measured baselines.

Affected scenarios run on each pull request; the full set runs before a release. Scenarios stay small so the evals do not cost more than the savings they protect.

**Telemetry.** The `langfuse-observability` plugin (version 1.2.2) is already installed in this account; it traces Claude Code sessions and tags each trace with `skill:<name>`. Langfuse can be self-hosted on Meaningfy's servers and runs datasets and experiments. LangSmith offers the same features as a hosted service.

## Where workflows live

A workflow is data owned by one methodology skill, with its schema defined once for all of Skillery, overrides in each project repository, and two engines that run it: navigator inside a session, Orca between sessions.

| Layer | Lives in | Today |
| --- | --- | --- |
| Schema | Skillery, `docs/development/mods.md` (workflow files) and the `workflow_criteria` and `workflow_lead` checks | Phases, criteria, gates, expected skills, `deny` rules, `reviews`, variants, `activate` by skill, agent or command |
| Definition | The methodology skill's `assets/workflows/*.workflow.json`, in its bundle | Nine files: shaping, delivery, architecting, modelling, release, devops, sales, contract, documentation; one lead agent each |
| Override | The project repository's `docs/navigator/*.workflow.json` | Replace, `extends` one level, or add; sets `mode: strict` or loose |
| Engine inside a session | The navigator mod, its own bundle (`meaningfy-navigator`, about 1.1 MB of TypeScript, Claude Code hooks) | Detects the phase from loaded skills, file gates and commands; warns or blocks skipped steps and gates; plan drift; mark lines; spawn and review limits; lean-session advice |
| Engine between sessions | Orca bot automations and orchestration | Not yet connected |

**Navigator is valuable and should stay the in-session engine**: it already turns a workflow file into a state machine with gates. Two things change under the iteration contract:

- **It assumes one session walks many phases.** Its lean-session advice deliberately offers no fresh session at a stage merge inside an open EPIC (`docs/environment/navigator.md`, *Keeping the session lean*). Under the new rule a phase exit or a stage merge ends the session.
- **It has nothing to say about the next session.** A `next` field per phase (trigger and goal) in the workflow file would let navigator close the session cleanly at the done condition (hand-over written, committed) and let Orca read the same file to start the next one.

The workflow file then becomes the single contract that three readers share: the skill's prose explains it, navigator enforces it inside a session, Orca sequences it across sessions.

## Skill requirements by type

Decision (2026-12-14): requirements sit on three levels, bundle (C1–C6), every skill, and each skill type. Every skill meets the common set; its type adds the rest. The SK ids of the requirements table are cited where they match.

### Common to every skill

1. **One type** in frontmatter: methodology, practice, policy or template (SK-1).
2. **A clear trigger**: the description says when to use it and what it is not for, backed by trigger probes (SK-2).
3. **Lean loading**: within the size budget, and nothing loaded that its step does not use (SK-3).
4. **Resolvable links**: every skill, agent or file it names exists in its bundle or a declared dependency (SK-4).
5. **Named models**: for each role it describes, the model expected to run it; no token or money budget.

### What each type adds

| Type | Adds | Checked by |
| --- | --- | --- |
| Methodology | A workflow file in which every phase has a goal, what it loads, a done condition, a proponent and an opponent, a decision policy (R1: what is decided by recommendation, what escalates) and a `next` trigger (SK-5, SK-6, SK-7) | Workflow schema lint; navigator in the session |
| Practice | A short card a brief can paste, so a worker never loads the whole skill; a `## Review profile` with succeeds, fails and attack lines, so an opponent can attack the result (SK-5, SK-8) | Lint for the card and the profile; the opponent in use |
| Policy | An id for every rule, numbers in one data file, and for each rule its enforcement: a hook, the lint or a reviewer (SK-9) | Lint; hooks and quality checks cite the rule id |
| Template | A script that copies it exactly, so no agent retypes it from prose, and a test that the copy works (SK-10) | The copy test in CI |

### Evidence

Every methodology and every practice that produces a deliverable ships at least one mock scenario under `tests/scenarios/`, so each change is measured against the previous version (SK-11, test-driven skill development).

## Core bundle requirements

Core meets every bundle and skill requirement, plus six of its own, because every other bundle stands on it and its skills load into almost every session.

1. **CO-1 No dependencies.** Core requires no other Meaningfy bundle and names no skill outside itself, except as an example.
2. **CO-2 Defined once.** The four skill types, the workflow schema (with opponent, loads and `next`), the agent schema and the requirement ids live in core and nowhere else.
3. **CO-3 Ships the tooling.** The lint for SK, BU and CO requirements, the shared hooks (mods) and the scenario runner are core's.
4. **CO-4 Versioned contracts.** A change to a schema, a rule id or a threshold is a versioned change with a CHANGELOG entry; a breaking one names the bundles it affects.
5. **CO-5 Leanest bundle.** The strictest size budget: core skills load into most sessions, so every byte is paid many times. Policies are pasted into briefs as cards or enforced by hooks, not read in full.
6. **CO-6 Platform, not domain.** Core holds policies, shared practices and the method's own governance; a domain methodology (documentation, for example) moves to the bundle of its role or is justified as cross-cutting in a recorded decision.

## The deterministic linter

The requirements are checked by a deterministic script, not by an agent: it extends `make validate` (`tools/repo_lint`, about 90 checks today) with three layers, each a yes or no per skill, bundle or workflow.

1. **Schema layer.** Every skill's frontmatter and every workflow file is validated against a JSON Schema defined once in core: exactly one type, a trigger description, a model per role; per phase a goal, what it loads, a done condition, an opponent and a `next` trigger.
2. **Type layer.** The skill body is parsed for the sections its type requires: a methodology has its workflow file; a practice has its card and `## Review profile`; a policy has rule ids, each tagged with its enforcement (hook, lint, reviewer); a template has its copy script and a copy test. It also checks the size budget and that a scenario folder exists under `tests/scenarios/` for every skill that produces a deliverable.
3. **Dependency layer, an import linter for skills.** It extracts every reference (skill names in prose and links, the `loads` lists of workflow phases, the skills an agent preloads, the *Boundary* section), resolves each to its owning bundle, and checks against `bundles.yaml` and `dependencies.yaml`:
   - a hard reference into another bundle is declared in `requires`; a *Related* mention is soft and never loaded;
   - the bundle graph has no cycles, and core depends on nothing;
   - references respect the layers, as import-linter contracts do in Python: a practice, policy or template never points up into a methodology; a methodology may point down to all three.

The linter has its own fixtures of good and broken skills, so each check is proven to fail when it should; the missing trigger probes that today's lint does not catch are the first fixture.

## Hooks: inside a session and between sessions

Claude Code hooks fire inside one session (a tool call, a prompt, a stop, a compaction); Skillery's mods and the navigator use them, and they run unchanged in Orca workers, which are Claude Code sessions. Orca's triggers sit above sessions: Slack, Linear, GitHub events, Gmail, Google Calendar, schedules and webhooks start a run, and `worker_done` wakes a coordinator. Claude Code hooks enforce the rules within a session; Orca decides when sessions start and stop. Orca's native gateways are Slack and its own mobile app; Telegram, WhatsApp or Discord would need a webhook bridge in and an MCP server or Composio out.

## Anatomy view of Skillery

Decision (2026-12-14): the anatomy of Skillery is drawn from the linter's own dependency graph on every run, as a Mermaid or Graphviz file committed beside the docs, so the picture never drifts from the repository. No LinkML for now; it becomes worth it only if one model should generate the JSON Schema, the docs and an RDF view.

The meta-model the graph instantiates:

*Diagram: A phase loads skills, names its agents and triggers the next session (Skillery anatomy · the meta-model the linter checks)*

Every skill has a place: a practice, policy or template is loaded by at least one phase, and every phase loads at least one skill that says how to carry it out. The generated view has three zoom levels: bundles and their `requires`; one bundle's workflows, phases and agents; one phase with the skills it loads.

## Requirements for the linter and quality checks

The checkers are held to the same standard as the skills they check.

1. **LI-1 Deterministic.** No model call, no network; the same repository gives the same result.
2. **LI-2 Cites its requirement.** Every check names the requirement id it enforces (SK-, BU-, CO-, SY-, C-) and every failure message names the file, the rule and the fix.
3. **LI-3 Proven both ways.** Each check has a fixture that passes and a fixture that fails; a check with no failing fixture does not ship.
4. **LI-4 Blocking or advisory, declared.** Each check states its level; advisory notes have an owner and a date to become blocking or be dropped.
5. **LI-5 One requirement, one check.** A new requirement lands with its check in the same change; a retired requirement removes its check.
6. **LI-6 Coverage both ways.** A phase whose `loads` resolve to no executable skill fails as an orphan phase; a practice, policy or template that no phase loads and no agent preloads is flagged as an orphan skill.
7. **LI-7 Machine-readable output.** Results as JSON, so the anatomy view, the audit findings and CI annotations are generated from one run.
8. **LI-8 Fast and local.** Runs in seconds in CI and as a pre-commit hook.
9. **LI-9 Quality checks carry no rule text.** A quality check (Vale, Semgrep, ls-lint, checkmake in `quality/`) is configuration; the rule lives in its owning skill and the check's message cites it, as `governance.md` already requires.
10. **LI-10 Scenarios are separate.** The linter checks that scenarios exist and are well formed; running them (with a model and Langfuse) is the scenario runner's job, on pull requests and before releases.

## Open questions and next steps

This handbook holds the principles, the mechanics and the requirements. What each bundle and skill must change is in the [Skillery audit findings](https://claude.ai/artifact/3WzVwcPHLqJFzwoP34ba2f) doc, audited on 2026-12-14 against these requirements.

- [ ] Read the navigator mod's code and `docs/environment/navigator.md`: they ship in the meaningfy-navigator bundle, which is not installed in this session, so its role here rests on the workflow files only.
- [ ] Measure one real epic before and after, with `explain-usage` or Orca's usage tracking, to replace the rough 1–2M estimate with a number.
- [ ] Decide whether the narrow verifier keeps the name `checker` or becomes a new role in `role-inventory.json`.
- [ ] Decide which repositories get Codex as the builder engine.
- [ ] Choose the machine for the Remote Orca Server.
- [ ] Review the commercial agents (`sales-agent`, `proposal-writer`) against the same four rules.
- [ ] Draft the edits as one Skillery EPIC, shaped with `epic-planning`.
