# meaningfy-building

<!-- GENERATED:bundle:summary -->
The delivery / developer role: product discovery, the spine build loop (epic-planning, epic-delivery, portfolio review, session retrospective, spec-stewardship, clarity-gate, BDD, code review, stage check), clean layered Python (cosmic-python, design by contract), test-suite care and UI testing, repo scaffolding and assurance tiers (project-setup, assurance-profile), CD/deploy (ci-cd-delivery), and the release lifecycle (meaningfy-release).

All bundles: [which one to install](../README.md).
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

<!-- GENERATED:bundle:reference -->
## Install

Also needs [`meaningfy-core`](../meaningfy-core/README.md), [`meaningfy-architecture`](../meaningfy-architecture/README.md).

In Claude Code:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-architecture@meaningfy-skillery
/plugin install meaningfy-building@meaningfy-skillery
```

### External dependencies

How to set them up: [`setup.md`](../../environment/setup.md).

| Dependency | What it is | Install |
|---|---|---|
| **ponytail** | laziness/YAGNI discipline | plugin marketplace |
| **stream-coding** | doc-first method | plugin / repo skill |
| **OpenSpec** | `@fission-ai/openspec`, the spine engine + `/opsx:*` | `npm i -g @fission-ai/openspec`; `openspec update --tools claude` |
| **code-review** | read-only PR-review *runner* | `/plugin install code-review@claude-plugins-official` |
| **Semgrep** | the static-rule engine that runs the Meaningfy rules of `quality/semgrep/`; LGPL-2.1, [semgrep/semgrep](https://github.com/semgrep/semgrep) | pip, from `requirements-quality.txt` (skillery) or `make quality-tools` (a project) |
| **ls-lint** | the file-name linter behind `quality/ls-lint/`; MIT, [loeffel-io/ls-lint](https://github.com/loeffel-io/ls-lint) | the release binary on PATH (skillery, by hand) or `make quality-tools` (a project, checked against `scripts/quality/tools.sha256`) |
| **checkmake** | the Makefile linter behind `quality/checkmake/`; MIT, [checkmake/checkmake](https://github.com/checkmake/checkmake) | the release binary on PATH (skillery, by hand) or `make quality-tools` (a project, checked against `scripts/quality/tools.sha256`) |
| **Hypothesis** | the property-based testing library of the tester and, from stage 3 of `harden-checks-and-tests`, of `tests/test_quality_properties.py`; MPL-2.0, [HypothesisWorks/hypothesis](https://github.com/HypothesisWorks/hypothesis) | pip, from `requirements-quality.txt` (skillery) or the project's `test` group |
| **fermut** | the mutation testing tool of `make mutate-changed`, run by the tester in Critical projects; MIT OR Apache-2.0, [KovantAI/fermut](https://github.com/KovantAI/fermut) | pip, from `requirements-quality.txt` (skillery); a project's `make mutate-changed` fetches it with `uv run --with` |
| **beartype** | optional run-time check of a package's type hints, `make beartype-tests`; MIT, [beartype/beartype](https://github.com/beartype/beartype) | none to install; `make beartype-tests` fetches it with `uv run --with` |
| **Schemathesis** | contract-driven API tests from an OpenAPI schema, used by the tester; MIT, [schemathesis/schemathesis](https://github.com/schemathesis/schemathesis) | pip, in the project's `test` group |
| **agent-rules-books/meaningfy-building** | book rule sets from Meaningfy's fork of ciembor/agent-rules-books, routed by skill-orchestration with Meaningfy's overrides | `DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/agent-rules-books#893a88a6fce3a80c565bf39ac65021b43a8b2990 --skill refactoring working-effectively-with-legacy-code a-philosophy-of-software-design clean-architecture --agent claude-code --global --yes` |

## Skills

A **typed only** skill runs when you type its name; the agent never starts it on its own.

| Skill | What it does | Typed only |
|---|---|---|
| [`product-discovery`](../../../skills/product-discovery/SKILL.md) | Use when a business user wants to say what a product or feature must do and see it as screens before an EPIC is shaped ("brainstorm the product", "sketch the screens", "show it to me"); it talks it through, builds a clickable prototype on model data and leaves a seed. | — |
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
