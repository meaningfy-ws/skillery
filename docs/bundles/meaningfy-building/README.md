# meaningfy-building

<!-- GENERATED:bundle:summary -->
The delivery / developer role: product discovery, the spine build loop (epic-planning, epic-delivery, portfolio review, session retrospective, spec-stewardship, clarity-gate, BDD, code review, stage check), clean layered Python (cosmic-python, design by contract), test-suite care and UI testing, repo scaffolding and assurance tiers (project-setup, assurance-profile), CD/deploy (ci-cd-delivery), and the release lifecycle (meaningfy-release).

All bundles: [which one to install](../README.md). Terms: [glossary](../../glossary.md).
<!-- /GENERATED -->

## What it is for

Building clean, layered, well-tested Python through an AI build loop.

## What you can do

- Stand up a new repository and choose how much practice it enforces.
- Say what a product or feature must do and see it as screens.
- Shape an EPIC and its plan, then have a lean agent team deliver it.
- Review a change before its pull request.
- Write UI tests, or make a slow test suite quicker.
- Ship a service and cut a release.

<!-- GENERATED:bundle:install -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md), [`meaningfy-architecture`](../meaningfy-architecture/README.md).

First check that Node is on `PATH` (`node --version`): the hooks of `meaningfy-core` run on it, and without it they do not run. 23.6 or later covers every bundle.

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-architecture@meaningfy-skillery
/plugin install meaningfy-building@meaningfy-skillery
```

The `npx` commands below are typed in a terminal and need Node 22.20 or later (npm `engines`); `DO_NOT_TRACK=1` is POSIX-shell syntax, so in PowerShell set the variable first.

### External dependencies

#### Required

| Dependency | What it is | Install |
|---|---|---|
| **ponytail** | laziness/YAGNI discipline | plugin marketplace |
| **stream-coding** | doc-first method | plugin / repo skill |
| **OpenSpec** | `@fission-ai/openspec`, the spine engine + `/openspec-*` skills | `npm i -g @fission-ai/openspec@2.4.2` |
| **agent-rules-books/meaningfy-building** | book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill refactoring working-effectively-with-legacy-code a-philosophy-of-software-design clean-architecture --agent claude-code --global --yes` |

#### Optional

| Dependency | What it is | Install |
|---|---|---|
| **code-review** (optional) | read-only PR-review *runner* | `/plugin install code-review@claude-plugins-official` |
| **beartype** (optional) | optional run-time check of a package's type hints, `make beartype-tests`; MIT, [beartype/beartype](https://github.com/beartype/beartype) | none to install; `make beartype-tests` fetches it with `uv run --with` |

#### Installed by a project's own commands

| Dependency | What it is | Install |
|---|---|---|
| **Semgrep** | the static-rule engine that runs the Meaningfy rules of `quality/semgrep/`; LGPL-2.1, [semgrep/semgrep](https://github.com/semgrep/semgrep) | pip, from `requirements-quality.txt` (skillery) or `make quality-tools` (a project) |
| **ls-lint** | the file-name linter behind `quality/ls-lint/`; MIT, [loeffel-io/ls-lint](https://github.com/loeffel-io/ls-lint) | the release binary on PATH (skillery, by hand) or `make quality-tools` (a project, checked against `scripts/quality/tools.sha256`) |
| **checkmake** | the Makefile linter behind `quality/checkmake/`; MIT, [checkmake/checkmake](https://github.com/checkmake/checkmake) | the release binary on PATH (skillery, by hand) or `make quality-tools` (a project, checked against `scripts/quality/tools.sha256`) |
| **Hypothesis** | the property-based testing library of the tester and, from stage 3 of `harden-checks-and-tests`, of `tests/test_quality_properties.py`; MPL-2.0, [HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis) | pip, from `requirements-quality.txt` (skillery) or the project's `test` group |
| **fermut** | the mutation testing tool of `make mutate-changed`, run by the tester in Critical projects; MIT OR Apache-2.0, [KovantAI/fermut](https://github.com/KovantAI/fermut) | pip, from `requirements-quality.txt` (skillery); a project's `make mutate-changed` fetches it with `uv run --with` |
| **Schemathesis** | contract-driven API tests from an OpenAPI schema, used by the tester; MIT, [schemathesis/schemathesis](https://github.com/schemathesis/schemathesis) | pip, in the project's `test` group |

### External skills of the bundles it needs

| Dependency | What it is | Install |
|---|---|---|
| **agent-rules-books/meaningfy-architecture** | book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill domain-driven-design designing-data-intensive-applications patterns-of-enterprise-application-architecture release-it --agent claude-code --global --yes` |
| **wondel-ai-skills/meaningfy-core** | technical-documentation from Meaningfy's fork of wondelai/skills, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes` |
<!-- /GENERATED -->

## Prerequisites

Requires `meaningfy-architecture`. OpenSpec needs Node 22.20 or later (npm `engines`). Install these once on your machine, after the plugins above, then run the `npx` commands of the tables above.

1. **ponytail**, in Claude Code:

   ```bash
   /plugin marketplace add DietrichGebert/ponytail
   /plugin install ponytail@ponytail
   ```

2. **OpenSpec**, the spine engine (`/openspec-*` skills), in a terminal:

   ```bash
   npm i -g @fission-ai/openspec@2.4.2
   ```

3. **stream-coding**, in a terminal:

   ```bash
   git clone https://github.com/frmoretto/stream-coding /tmp/stream-coding
   mkdir -p ~/.claude/skills/stream-coding
   cp /tmp/stream-coding/SKILL.md ~/.claude/skills/stream-coding/SKILL.md   # adjust the source path if the repo's layout differs
   ```

Then take the path that fits your repository.

### A new repository

1. Open Claude Code in an empty folder and say what you are building. [`project-setup`](../../../skills/project-setup/SKILL.md) interviews you, shows the plan, waits for your yes and scaffolds the repository, with `AGENTS.md`, `CLAUDE.md`, `openspec/` and the `meaningfy` schema ([what gets projected](../../../skills/project-setup/references/spine-projection.md)). A Script-tier skeleton gets no `openspec/`, so steps 3 and 4 do not apply to it.
2. In a terminal, in the new folder, run `make install`, then `make check-all`. The repository uses [uv](https://docs.astral.sh/uv/getting-started/installation/); if it was not installed when scaffolding, install it and run `make lock` first.
3. Register the spine commands:

   ```bash
   npx -y @fission-ai/openspec@2.4.2 init --tools claude --profile core
   ```

4. Check: run `/openspec-propose` in Claude Code. It should prompt you for a change description rather than say the command is unknown.

### An existing repository

1. Open Claude Code in the repository and ask for [`project-setup`](../../../skills/project-setup/SKILL.md), for example *"project the spine / set up openspec here"*. It [modernises the repository](../../../skills/project-setup/references/modernizing-existing-projects.md) as a shaped change that you approve before any of it lands, assessing first with a dry run that writes nothing. While the change is applied, run `make check-all` after each commit and do not go on while it is red.
2. Once `openspec/` is there, register the spine commands:

   ```bash
   npx -y @fission-ai/openspec@2.4.2 init --tools claude --profile core
   ```

3. Check: run `/openspec-propose` in Claude Code, as above.

<!-- GENERATED:bundle:verify -->
## Verify

After every command above, verify the install: [`setup.md`, Step 6](../../environment/setup.md#step-6--verify).
<!-- /GENERATED -->

## First use

For a new repository, open a session in an empty folder and say what you are building; [`project-setup`](../../../skills/project-setup/SKILL.md) interviews you and scaffolds it. For work in an existing repository that has the spine, start the planner and give it your seeds; it asks its questions directly:

```
claude --agent meaningfy-building:epic-planner
```

To hand the gated plan over, start the team lead in the repository and name the change whose plan passed the clarity gate (its `evidence/clarity-gate.md` records a pass), for example `run this epic: <change-id>`:

```
claude --agent meaningfy-building:team-lead
```

By default the lead commits, pushes, opens the pull request and merges without asking; you can withdraw that for one named EPIC ([authority](../../../skills/epic-delivery/SKILL.md#authority)). One session runs one stage: the stage's merge ends the session, the lead writes the line to start a fresh one with, and after the last stage a fresh session runs the close.

To release, start the release manager and say what to release or hotfix, for example `cut a release`:

```
claude --agent meaningfy-building:release-manager
```

## Worked examples

In a Claude Code session, type the sentence with your own facts.

| To | Type | What happens |
|---|---|---|
| Stand up a repository | `A REST API for order processing, on PostgreSQL, that we deploy.` | [`project-setup`](../../../skills/project-setup/SKILL.md) interviews you, you confirm, and it scaffolds the layout, tests, agent files, `openspec/`, docs and CI. |
| Say what a product must do | `Our clerks lose track of requests; show me.` | [`product-discovery`](../../../skills/product-discovery/SKILL.md) asks, reads back, waits for your go, then builds screens on example data. |
| Shape an EPIC | to the planner: `the lint should flag a skill over 24 KB` | [`epic-planning`](../../../skills/epic-planning/SKILL.md) asks its questions in rounds, capped by appetite, writes the proposal, then derives, attacks and gates the plan, and closes with one decision round. |
| Deliver it | to the team lead: `run this epic: <change-id>` | [`epic-delivery`](../../../skills/epic-delivery/SKILL.md) prepares one stage, briefs builders, checks their reports and merges its pull request; the merge ends the session, and you start a fresh one for the next stage. |
| Review before a pull request | `pre-PR review` | [`meaningfy-code-review`](../../../skills/meaningfy-code-review/SKILL.md) reviews the change through its lenses. |
| Write a UI test | `write a UI test: a user logs in, then filters the list of orders by status` | [`ui-testing`](../../../skills/ui-testing/SKILL.md) writes the scenario and its test, with stable selectors, no fixed waits and an accessibility check. |
| Speed up a slow test suite | `our tests take too long` | [`test-suite-care`](../../../skills/test-suite-care/SKILL.md) measures, maps tests to scenarios and proposes; you decide what lands. |
| Ship a service | `how do we deploy this repo` | [`ci-cd-delivery`](../../../skills/ci-cd-delivery/SKILL.md) sets the release job that pushes an image and the deploy request in `infrastructure-stacks`. |

<!-- GENERATED:bundle:reference -->
## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`product-discovery`](../../../skills/product-discovery/SKILL.md) | Use when a business user wants to say what a product or feature must do and see it as screens before an EPIC is shaped ("brainstorm the product", "sketch the screens", "show it to me"); it talks it through, builds a clickable prototype on model data and leaves a seed. | — |
| [`development-style`](../../../skills/development-style/SKILL.md) | Use to choose a repository's development style at setup (engineered, prototype-first, low-code) or at its promotion gate: "can we build from this prototype?", "promote it", "record the fate decision". | — |
| [`epic-planning`](../../../skills/epic-planning/SKILL.md) | Shape an EPIC from human seeds, then derive its clarity-gated PLAN (design and tasks), Shape-Up style. | — |
| [`epic-delivery`](../../../skills/epic-delivery/SKILL.md) | Use when a gated PLAN is ready to be delivered by a lean agent team, or when asked how that delivery runs: 'run this epic', 'who does what in the stage loop', 'acceptance demo'. | — |
| [`epic-portfolio-review`](../../../skills/epic-portfolio-review/SKILL.md) | Review all open EPICs of a spine repo together against a facts report, group them into clusters, and apply the owner decision on merges and deferrals. | — |
| [`session-retrospective`](../../../skills/session-retrospective/SKILL.md) | Use this skill after an EPIC is archived, or before a decision about delivery cost or process (for example how much testing a stage deserves), to review where agent-session time and money actually went: run the digest and report scripts over the CLI's local transcripts, then read the signals and the rounds table instead of guessing. | yes |
| [`spec-stewardship`](../../../skills/spec-stewardship/SKILL.md) | Steward the living specs after an EPIC is authored: archive completed changes, merge spec deltas into specs/, groom the durable store. | — |
| [`clarity-gate`](../../../skills/clarity-gate/SKILL.md) | Quality gate for specifications before they drive implementation. | — |
| [`bdd-gherkin`](../../../skills/bdd-gherkin/SKILL.md) | Write BDD Gherkin feature files and fabricate test data from a specification. | — |
| [`meaningfy-code-review`](../../../skills/meaningfy-code-review/SKILL.md) | The Meaningfy pre-PR review: its modes, lenses and dispatch contract, and a catalogue-complete procedure over the cosmic-python region each lens owns. | — |
| [`stage-check`](../../../skills/stage-check/SKILL.md) | Use when checking a finished delivery stage or briefing its checker: 'check this stage against its briefs', 'four-eyes pass', 'stage verdict'. | — |
| [`cosmic-python`](../../../skills/cosmic-python/SKILL.md) | Clean Architecture and Cosmic Python guidance for layered, well-tested Python systems. | — |
| [`design-by-contract`](../../../skills/design-by-contract/SKILL.md) | Use when a task names an INV- row or a port, or its fake, and a Python contract must be placed or kept: 'add a postcondition for INV-3', 'where does this invariant live', 'a fake returns the wrong object, which contract catches it', 'an adapter adds a precondition'. | — |
| [`test-suite-care`](../../../skills/test-suite-care/SKILL.md) | Use when a test suite has grown slow or large and must shrink without losing a specified feature: 'our tests take too long', 'which tests can we drop'. | — |
| [`ui-testing`](../../../skills/ui-testing/SKILL.md) | Use when you write, fix or review UI, end-to-end, Cypress or Playwright tests: 'write a Playwright test for the login page', flaky waits, accessibility checks. | — |
| [`project-setup`](../../../skills/project-setup/SKILL.md) | Scaffold or modernise a Meaningfy-standard repo and project the spine into it: uv, cosmic-python layers, TDD and BDD tests, AGENTS.md, openspec, CI and docs. | — |
| [`assurance-profile`](../../../skills/assurance-profile/SKILL.md) | Use to choose or change a project's assurance tier (Script, Standard, Critical) and its quality-profile.toml: which checks block, report or are off. | — |
| [`ci-cd-delivery`](../../../skills/ci-cd-delivery/SKILL.md) | Continuous Delivery for Meaningfy application repos: the deploy request and release standard. | — |
| [`meaningfy-release`](../../../skills/meaningfy-release/SKILL.md) | The Meaningfy release lifecycle: semantic versioning, GitFlow release and hotfix branches, changelog and release notes, PyPI Trusted Publishing. | — |

## Agents

| Agent | Type | What it does |
|---|---|---|
| [`epic-planner`](../../../agents/epic-planner.md) | `lead` | Vasile the planner runs two kinds of session: a shaping session turns the person's seeds into an EPIC, then its clarity-gated PLAN (≥9/10), as an OpenSpec change; a portfolio review, a session of its own, reads all open EPICs against the facts and applies the person's merge and deferral decisions. |
| [`team-lead`](../../../agents/team-lead.md) | `lead` | Radu the team lead delivers a gated PLAN with a lean agent team: runs the epic session, briefs the workers, checks each stage. |
| [`implementer`](../../../agents/implementer.md) | `delegated` | Ionut the implementer implements one task of an OpenSpec change, or a bundle of small tasks, as tested production code, test-first. |
| [`code-reviewer`](../../../agents/code-reviewer.md) | `delegated` | Mircea the reviewer reviews a change through one review lens (correctness, design or security) and reports prioritised findings; read-only. |
| [`verifier`](../../../agents/verifier.md) | `delegated` | Paula the verifier checks one finished stage of an OpenSpec change against its briefs, decisions and spec scenarios; read-only. |
| [`plan-attacker`](../../../agents/plan-attacker.md) | `delegated` | Lazar the plan attacker attacks one PLAN as the planner's opponent and reports counterexamples; read-only. |
| [`gate-runner`](../../../agents/gate-runner.md) | `delegated` | Dorin the gate runner reads one PLAN as the independent reader, scores it against the clarity gate and reports the gaps; read-only. |
| [`release-manager`](../../../agents/release-manager.md) | `lead` | Nelu the release manager cuts a release: chooses the version, prepares the changelog, runs the release or hotfix branch and publish steps. |

## Workflows

| Workflow | Skill | Lead | Phases |
|---|---|---|---|
| EPIC shaping | [`epic-planning`](../../../skills/epic-planning/SKILL.md) | `epic-planner` | explore → variants → decide → propose → design → revise |
| EPIC delivery | [`epic-delivery`](../../../skills/epic-delivery/SKILL.md) | `team-lead` | ready → apply → accept → archive |
| Release | [`meaningfy-release`](../../../skills/meaningfy-release/SKILL.md) | `release-manager` | branch → bump → validate → merge → publish → back-merge |
<!-- /GENERATED -->

## Way of working

One EPIC at a time, on the [build lifecycle](../../practice/ai-coding/build-lifecycle.md):

1. **Say what it must do** (optional). [`product-discovery`](../../../skills/product-discovery/SKILL.md) turns a product talk into a clickable prototype and a seed. It is experimental.
2. **Shape** with [`epic-planner`](../../../agents/epic-planner.md): [`epic-planning`](../../../skills/epic-planning/SKILL.md) writes the EPIC and its plan, [`bdd-gherkin`](../../../skills/bdd-gherkin/SKILL.md) the scenarios, and [`clarity-gate`](../../../skills/clarity-gate/SKILL.md) scores the plan.
3. **Deliver** with [`team-lead`](../../../agents/team-lead.md), following [`epic-delivery`](../../../skills/epic-delivery/SKILL.md): builders write tested code on [`cosmic-python`](../../../skills/cosmic-python/SKILL.md), then each stage is reviewed ([`meaningfy-code-review`](../../../skills/meaningfy-code-review/SKILL.md)) and checked ([`stage-check`](../../../skills/stage-check/SKILL.md)) as the appetite sets ([review sets](../../../skills/epic-delivery/assets/workflows/epic-delivery.workflow.json)).
4. **Close**: [`spec-stewardship`](../../../skills/spec-stewardship/SKILL.md) archives the change into the living specs.
5. **Release** with [`release-manager`](../../../agents/release-manager.md) and [`meaningfy-release`](../../../skills/meaningfy-release/SKILL.md).

The build loop, step by step, with its OpenSpec verbs (full map in [workflows](../../development/workflows.md)):

| # | Step | OpenSpec verb | Driven by |
|---|------|-------------|-----------|
| 1 | Gather seeds + elicit (incl. test-scenario interview) | `explore` | **epic-planner** lead (asks you in the session) ◦ `epic-planning` |
| 2 | Shape the EPIC (= `proposal.md`) | `propose` | **epic-planner** lead ◦ `epic-planning` |
| 3 | Derive the PLAN (`design.md` + `tasks.md`) **+ author `.feature` scenarios** (design-phase artifact) | — | **epic-planner** lead ◦ `epic-planning` **+ `bdd-gherkin`** |
| 4 | Gate the PLAN (≥9/10, **incl. scenario coverage**) | — | `clarity-gate` skill |
| 5 | Deliver stage by stage: **step definitions + code** (TDD, layered), review and check scaled to the appetite, the lead commits | `apply` | `epic-delivery` (the lead) → **implementer** agent ◦ `cosmic-python` + `test-driven-development` |
| 6 | Review lenses, dispatched within each stage of step 5 (not a separate later step) | `verify` (opt-in, enabled with `openspec config`) | **code-reviewer** agent ◦ `meaningfy-code-review` |
| 7 | Acceptance demo (per EPIC, when it delivers or changes a use case), then merge deltas into the living specs | `sync` / `archive` | `epic-delivery` + `spec-stewardship` skill |

BDD scenario authoring is a **design-phase** activity (the `.feature` files are a PLAN artifact the clarity gate scores for coverage); only **step definitions** are written at implement time.

**Runbooks and playbooks:** [the OpenSpec runbook](../../practice/ai-coding/openspec-runbook.md), [working with agents](../../practice/ai-coding/working-with-agents.md), [the quality gates](../../practice/ai-coding/dod-quality-gates.md), [auditing a slow test suite](../../practice/ai-coding/test-suite-audit.md), and by role: [Developer](../../practice/ai-coding/playbooks/developer.md), [Work Shaper](../../practice/ai-coding/playbooks/work-shaper.md), [Solution Builder](../../practice/ai-coding/playbooks/solution-builder.md), [Solution Shipper](../../practice/ai-coding/playbooks/solution-shipper.md). To move an existing project to the 5.x setup, follow [upgrading to 5](../../development/upgrading-to-5.md).

**Project checks:** [conformance and drift](conformance-and-drift.md) · [architecture records](architecture-records.md).

## The spine: a capability, not a bundle

The **spine** (*the durable, traceable spec backbone*) is **not** a marketplace bundle you install. It is two things working together:

1. **A capability**: the lifecycle-driving skills, all shipped in this bundle: [`epic-planning`](../../../skills/epic-planning/SKILL.md), [`spec-stewardship`](../../../skills/spec-stewardship/SKILL.md), [`clarity-gate`](../../../skills/clarity-gate/SKILL.md), [`bdd-gherkin`](../../../skills/bdd-gherkin/SKILL.md), [`meaningfy-code-review`](../../../skills/meaningfy-code-review/SKILL.md) and [`cosmic-python`](../../../skills/cosmic-python/SKILL.md).
2. **Projected assets**: the live OpenSpec instance, the forked `meaningfy` schema (under [`openspec/`](../../../openspec)) and the [spine conventions](../../development/spine.md). The [`project-setup`](../../../skills/project-setup/SKILL.md) skill projects them into a target repository; they are not installed as a skill.

So: install `meaningfy-building` to get the skills; run `project-setup` to lay the spine assets into your repository. There is no `meaningfy-spine` plugin.
