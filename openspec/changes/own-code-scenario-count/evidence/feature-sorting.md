# Feature scenarios sorted by kind

## Base

Base commit: `8eaaa586c957195ae22d5117314c95c25435fa87` (`git merge-base HEAD origin/develop`,
2026-12-26). On it, `git ls-files 'tests/*.feature'` lists 63 feature files and COUNT (D-3 of
`design.md`) prints 623 lines, one per scenario; 133 of them are outlines.

The assumptions of D-1, checked on this commit before anything was sorted:

| Id | Result | Evidence |
|---|---|---|
| A-1 | holds | `openspec/changes/own-code-gate/proposal.md`, DEC-7: the files are first sorted into scenarios about code and scenarios about agents; whether the code scenarios become executable is decided after that |
| A-2 | holds | the `grep` of D-1 over `pyproject.toml`, `requirements-dev.txt` and `requirements-quality.txt` prints no line |
| A-3 | holds | the `grep` of D-1 over the 63 feature files prints no file |

## The rule

The rule of D-2 (`design.md`). The class comes from the first rule that fits, read on the scenario's
own steps, its `Examples` and the `Background` above it:

1. `manual`: `@manual` stands on the scenario, its `Rule:` or its `Feature:`.
2. `agent`: the actor of a `When` or `Then` step, or of an `And` or `But` under one, is an agent, a
   subagent, a model or a person (owner, developer, user, reader), and the step says what that actor
   does, says, asks, writes or decides.
3. `code`: every `When` and `Then` step is a command run, a program's output or exit code, or the
   presence or content of a file.

`Given` steps set a state and decide nothing; an outline is one scenario. In doubt between 2 and 3
the class is `agent`. A role name (lead, planner, reviewer, implementer, checker) is an agent; a tool
name (the lint, the hook, the script, the scaffold, the navigator) is a program. A step in the
passive with no actor falls under rule 3 only when what it reads or writes is a file. A scenario is
never sorted by its folder.

| Scenario | Decides | Class |
|---|---|---|
| `tests/features/agents/implementer.feature:26` | "When the implementer works on the task" | `agent` |
| `tests/features/assurance-profile.feature:13` | "Then the scaffold exits 1 with one line" | `code` |
| `tests/features/assurance-profile.feature:8` | "When the mutation row is read": passive, a file's content | `code` |

## The table

Tallied from `scenarios.tsv` by ROWS and TOTAL (D-3). `code`: a test runner could execute the
scenario. `of which proved`: `code` scenarios with a `Proved by` comment directly above them.
`agent`: the scenario says what an agent or a person does. `manual`: tagged `@manual`.

| file | code | of which proved | agent | manual | total |
|---|---|---|---|---|---|
| tests/features/agents/adversarial-reader.feature | 0 | 0 | 6 | 0 | 6 |
| tests/features/agents/code-reviewer.feature | 1 | 0 | 25 | 3 | 29 |
| tests/features/agents/conceptual-modeller.feature | 0 | 0 | 5 | 1 | 6 |
| tests/features/agents/devops-engineer.feature | 0 | 0 | 4 | 0 | 4 |
| tests/features/agents/epic-planner.feature | 0 | 0 | 19 | 1 | 20 |
| tests/features/agents/gate-runner.feature | 0 | 0 | 6 | 0 | 6 |
| tests/features/agents/implementer.feature | 0 | 0 | 19 | 5 | 24 |
| tests/features/agents/infra-reviewer.feature | 1 | 0 | 2 | 0 | 3 |
| tests/features/agents/lawyer.feature | 0 | 0 | 3 | 0 | 3 |
| tests/features/agents/ops-watch.feature | 0 | 0 | 3 | 0 | 3 |
| tests/features/agents/plan-attacker.feature | 0 | 0 | 6 | 0 | 6 |
| tests/features/agents/proposal-writer.feature | 0 | 0 | 9 | 0 | 9 |
| tests/features/agents/release-manager.feature | 0 | 0 | 1 | 0 | 1 |
| tests/features/agents/sales-agent.feature | 0 | 0 | 24 | 0 | 24 |
| tests/features/agents/system-architect.feature | 0 | 0 | 6 | 2 | 8 |
| tests/features/agents/team-lead.feature | 1 | 0 | 5 | 0 | 6 |
| tests/features/agents/technical-writer.feature | 1 | 0 | 2 | 0 | 3 |
| tests/features/agents/verifier.feature | 0 | 0 | 5 | 0 | 5 |
| tests/features/architecture-as-docs.feature | 12 | 11 | 0 | 4 | 16 |
| tests/features/assurance-profile.feature | 11 | 11 | 0 | 1 | 12 |
| tests/features/builder-heavy-lanes.feature | 0 | 0 | 2 | 1 | 3 |
| tests/features/claude-only-distribution.feature | 0 | 0 | 0 | 3 | 3 |
| tests/features/commercial-portfolio.feature | 0 | 0 | 0 | 11 | 11 |
| tests/features/conformance-and-drift.feature | 9 | 9 | 4 | 0 | 13 |
| tests/features/delivery-baseline.feature | 0 | 0 | 0 | 2 | 2 |
| tests/features/development-styles.feature | 8 | 8 | 1 | 4 | 13 |
| tests/features/documentation-workflow.feature | 0 | 0 | 3 | 0 | 3 |
| tests/features/epic-delivery.feature | 6 | 0 | 48 | 5 | 59 |
| tests/features/flow-delivery.feature | 0 | 0 | 0 | 9 | 9 |
| tests/features/generic-task-profiles.feature | 0 | 0 | 0 | 3 | 3 |
| tests/features/head-to-tail-flow.feature | 3 | 3 | 10 | 0 | 13 |
| tests/features/initiative-flow.feature | 0 | 0 | 0 | 10 | 10 |
| tests/features/integrity-guard.feature | 9 | 9 | 1 | 0 | 10 |
| tests/features/merge-policy.feature | 4 | 0 | 15 | 0 | 19 |
| tests/features/mutation-on-changed-code.feature | 12 | 12 | 10 | 0 | 22 |
| tests/features/navigator-follows-the-work.feature | 6 | 0 | 18 | 0 | 24 |
| tests/features/own-code-architecture.feature | 6 | 6 | 0 | 2 | 8 |
| tests/features/own-code-gate.feature | 6 | 6 | 0 | 2 | 8 |
| tests/features/phase-opponents.feature | 0 | 0 | 0 | 4 | 4 |
| tests/features/platform-realisation.feature | 5 | 5 | 0 | 4 | 9 |
| tests/features/release_projection.feature | 2 | 0 | 1 | 0 | 3 |
| tests/features/review-report-cap.feature | 0 | 0 | 0 | 3 | 3 |
| tests/features/review-sets.feature | 5 | 0 | 1 | 5 | 11 |
| tests/features/roadmap-lead.feature | 0 | 0 | 0 | 9 | 9 |
| tests/features/role-inventory.feature | 0 | 0 | 0 | 7 | 7 |
| tests/features/rules-first-memory.feature | 0 | 0 | 2 | 0 | 2 |
| tests/features/shape-kinds.feature | 0 | 0 | 0 | 2 | 2 |
| tests/features/skill-listing.feature | 0 | 0 | 0 | 14 | 14 |
| tests/features/skill-orchestration.feature | 0 | 0 | 7 | 1 | 8 |
| tests/features/skill-scenarios.feature | 12 | 12 | 0 | 1 | 13 |
| tests/features/stage-automation.feature | 4 | 0 | 6 | 0 | 10 |
| tests/features/test-queue-for-parallel-sessions.feature | 1 | 0 | 0 | 2 | 3 |
| tests/features/unattended-escalation.feature | 0 | 0 | 0 | 3 | 3 |
| tests/features/wait-hook.feature | 0 | 0 | 2 | 0 | 2 |
| tests/features/workflow-engine.feature | 1 | 0 | 27 | 0 | 28 |
| tests/features/workflow-engine-orca-demo.feature | 0 | 0 | 0 | 6 | 6 |
| tests/manual/architecture-coverage.feature | 0 | 0 | 0 | 4 | 4 |
| tests/manual/architecture-records.feature | 0 | 0 | 0 | 3 | 3 |
| tests/manual/living-specification.feature | 0 | 0 | 0 | 2 | 2 |
| tests/manual/merge-starts-next-stage.feature | 0 | 0 | 0 | 3 | 3 |
| tests/manual/product-discovery.feature | 0 | 0 | 0 | 37 | 37 |
| tests/manual/roadmap-page.feature | 0 | 0 | 0 | 4 | 4 |
| tests/manual/strict-typing.feature | 0 | 0 | 0 | 6 | 6 |
| total | 126 | 92 | 308 | 189 | 623 |

## The second reading

The sample of D-4: every 15th line of `scenarios.tsv` whose class is not `manual`, 28 lines. One
read-only subagent got the rule above with its examples and the 28 paths and lines, not the
classes, and was told to open no file under `openspec/`. Its answer is `second-reading.tsv`.

Result, 2026-12-26: 28 of 28 classes agree (22 `agent`, 6 `code`), by the `grep -c` of D-4. The
threshold is nine in ten, 26 of 28: passed at the first reading, so no repeat was run and
`scenarios.tsv` was not changed.

The reader named a doubt on nine of the 28 and settled each as the sorter did. Five of the nine are
the case of the second delivery decision in `decisions-log.md`: an agent or a session runs a command
or writes a file, and a hook or a command answers.
