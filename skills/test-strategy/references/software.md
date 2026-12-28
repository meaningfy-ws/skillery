# Software: the matrix

Checks on code, tests, projects and their delivery. Manual acceptance checks, such as the acceptance demo, are `@manual` Gherkin features (`bdd-gherkin`).

| Question | Check | Technique owner | Tool | Moment | Decided by | Status |
|---|---|---|---|---|---|---|
| VAL | CHK-26 Acceptance demo *(provisional)* | `epic-delivery` | the use case, run live | after the last build stage | the developer | exists |
| VER | CHK-1 Test-first loop | `test-driven-development` | the test runner | each task | the verifier | exists |
| VER | CHK-2 Testing checklist (rules 1-22) | `cosmic-python` | pytest | writing and reviewing tests; the developer's lanes (`make test-fast`, `make test-changed`) | the verifier | exists |
| VER | CHK-3 Test tiers, markers and the marker-injection hook | `project-setup` | `--strict-markers`, marker hook | each test | the verifier | exists |
| VER | CHK-6 One-minute code structure check | `cosmic-python` | reading | per function or class | the verifier | exists |
| VER | CHK-7 Code review against standards | `meaningfy-code-review` | reading | before PR approval | the verifier | exists |
| VER | CHK-8 Import-linter architecture guardrails | `project-setup` | `make check-architecture` | commit; CI | the verifier | exists |
| VER | CHK-9 Quality pyramid and Makefile gates | `project-setup` | `make` targets | commit; `make check-all`; after scaffolding | the verifier | exists |
| VER | CHK-10 Traceability check | `bdd-gherkin` | scenario-to-test comparison | before each PR | the verifier | exists |
| VER | CHK-11 Gherkin quality checks and use-case traceability | `bdd-gherkin` | checklist | after writing features | the verifier | exists |
| VER | CHK-13 Review lens `correctness`, spec correctness and tests, spec conformance and docs agree | `meaningfy-code-review` | reviewer subagent | per stage, on the PR | the verifier | exists |
| VER | CHK-14 Review lens `design`, principles and clean code | `meaningfy-code-review` | reviewer subagent | per stage, on the PR | the verifier | exists |
| VER | CHK-15 Review lens `design`, fit, elegance and refactoring | `meaningfy-code-review` | reviewer subagent, the brief's impact result | per stage, on the PR | the verifier | exists |
| VER | CHK-16 Review procedure per lens | `meaningfy-code-review` | one `correctness`+`design` run per stage, the epic-end set, three runs on a recorded risk (`epic-delivery.workflow.json`, `reviews`) | before the PR | the verifier | exists |
| VER | CHK-18 Checker brief (four-eyes pass) | `epic-delivery` | fresh checker subagent | once per stage, after fixes | the verifier | exists |
| VER | CHK-19 Reviewer brief | `epic-delivery` | read-only reviewer subagent | once per stage, on the PR | the verifier | exists |
| VER | CHK-20 Narrow checks and task gate, with the re-run triggers T1 and T2 | `epic-delivery` | `make` targets | per edit; per task | the verifier | exists |
| VER | CHK-21 The lead's full gates | `epic-delivery` | `make` targets | before the PR; after the fix round | the verifier | exists |
| VER | CHK-22 Diff reading | `epic-delivery` | the lead reads the diff | each task | the verifier | exists |
| VER | CHK-23 Failing-tests fixer round | `epic-delivery` | fixer subagent, failing tests only | after a failing run | the verifier | exists |
| VER | CHK-25 Clean-tree check before the fix round | `epic-delivery` | `git status` | before the fix round | the verifier | exists |
| VER | CHK-27 Library dependency rule | `epic-delivery` | `design` lens, reviewer brief | build; review | the verifier | exists |
| VER | CHK-28 CI on each push | `project-setup` | CI jobs on `make` targets | each push | the verifier | exists |
| VER | CHK-29 Spec-projection validation and modernisation verify | `project-setup` | `openspec validate`, `make` | project setup; modernisation | the verifier | exists |
| VER | CHK-30 Scaffold Definition of Done | `project-setup` | checklist, `make check-all` | after scaffolding | the verifier | exists |
| VER | CHK-31 Modernisation gap assessment | `project-setup` | `scaffold.sh --dry-run`, rubric | modernising a repository | the verifier | exists |
| VER | CHK-150 Wider Ruff selection | `cosmic-python` | Ruff; "Checked by" column | each push, in the project's CI | the verifier | exists |
| VER | CHK-151 Meaningfy Semgrep rules | `cosmic-python` | Semgrep; "Checked by" column | each push, in the project's CI | the verifier | exists |
| VER | CHK-152 ls-lint and checkmake checks | `project-setup` | ls-lint, checkmake | each push, in the project's CI | the verifier | exists |
| VER | CHK-158 Import-contract check | `project-setup` | `make check-architecture` (import-linter `layers` contract with `exhaustive = true`, `scripts/quality/check_contracts.py`) | every PR | the verifier | exists |
| ADQ | CHK-2 Testing checklist (rules 1-22) | `cosmic-python` | pytest | writing and reviewing tests; the developer's lanes (`make test-fast`, `make test-changed`) | the checker | exists |
| ADQ | CHK-4 Coverage gate | `project-setup` | `fail_under = 80` | `make check-all` | the checker | exists |
| ADQ | CHK-11 Gherkin quality checks and use-case traceability | `bdd-gherkin` | checklist | after writing features | the checker | exists |
| ADQ | CHK-13 Review lens `correctness`, spec correctness and tests, testing contract | `meaningfy-code-review` | reviewer subagent | per stage, on the PR | the checker | exists |
| ADQ | CHK-18 Checker brief (four-eyes pass) | `epic-delivery` | fresh checker subagent | once per stage, after fixes | the checker | exists |
| ADQ | CHK-31 Modernisation gap assessment | `project-setup` | 13-dimension rubric | modernising a repository | the checker | exists |
| ADQ | CHK-145 Test suite audit | `test-suite-care` | `phase_times.py`, `overlap.py` | on request | the developer | exists |
| ADQ | Not covered: weekly mutation runs dropped, nobody named to read them; the tester runs mutation on changed code in the Critical tier (`epic-delivery`) | none yet | none yet | none yet | the developer | accepted |
| ROB | CHK-5 Property-based and stateful tests (Hypothesis), Schemathesis, instead of the examples | `cosmic-python` | Hypothesis, Schemathesis | writing tests | the adversary | exists |
| ROB | CHK-12 Review lens `security`, security and safety | `meaningfy-code-review` | reviewer subagent | per stage, on the PR | the developer, on the findings | exists |
| ROB | CHK-17 Adversarial tester brief (property, stateful and Schemathesis methods; writes only what nothing covers) | `epic-delivery` | tester subagent | on its condition (`stage-loop.md`, Prepare) | the adversary | exists |
| ROB | CHK-153 Tester's stateful and contract-driven properties | `epic-delivery` | Hypothesis (`RuleBasedStateMachine`), Schemathesis | on the tester's condition (`stage-loop.md`, Prepare) | the adversary | exists |
| CLR | whether a reader can act on the code and its tests | none yet | none yet | none yet | the cold reader | gap → none yet |
| RSK | CHK-12 Review lens `security`, security and safety | `meaningfy-code-review` | reviewer subagent | per stage, on the PR | the developer, on the findings | exists |
| RSK | CHK-24 Impact check in Prepare | `epic-delivery` | the project's impact tool | per stage, before the first build | the developer, on a high or critical result | exists |
| RSK | CHK-25 Clean-tree check before the fix round | `epic-delivery` | `git status` | before the fix round | the adversary | exists |
| RSK | CHK-27 Library dependency rule | `epic-delivery` | `design` lens, reviewer brief | build; review | the adversary | exists |

## The gate ladder

A rung is skipped when its result is certain (`test-strategy`, *When a check runs*), and `epic-delivery` applies the rungs to the stage loop.

| Rung | Owner, moment | Runs | Queue |
|---|---|---|---|
| Narrow check | builder, each edit | the edited test file by name, and lint | no |
| Task gate | builder, once per task, background | the tests the change selects (`make test-changed`) plus the non-test checks | no; its fast-lane fallback does |
| Seed | lead, at stage start when builders follow, background | the fast lane with slow tests, no coverage, recording selection (`make test-seed`) | yes |
| Full gates | lead, once per stage before the PR, once after the fix pass (not under `merge-on: ci` with `ci-lanes: all`: the CI runs on the head commit are that run) | every lane (`make check-all`) | yes |

- **Queue.** Where the project has the queue (`rdf_persistence_test_control.run_queue`, one lock per user at `$XDG_CACHE_HOME/meaningfy/pytest.lock`), each heavy lane runs through it. Narrow runs and CI do not.
- **Seed only where it is used.** The seed runs only where builders will run the selection it records. A stage the lead does alone is not seeded.
- **A seed that passed stands.** On the commit being gated, a passed seed is that commit's unit and feature result. Do not run `make test-fast` before the full gates.
- **One full gate.** The full gates are one `make check-all`. Do not run it and then its lanes again by hand, such as `make test-unit` or `make test-feature`.
- **Seed facts, for testmon 2.4.0.**
  - `-m` or `-k` turns selection off unless `--testmon-forceselect` is set.
  - Beside pytest-cov with branch coverage on, it raises `TestmonException` and records nothing. So the seed runs without coverage, as its own run.
