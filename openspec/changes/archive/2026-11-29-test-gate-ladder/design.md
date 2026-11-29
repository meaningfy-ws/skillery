# PLAN (design half): The gate ladder, and test sessions that do not collide

> Derived from EPIC "The gate ladder, and test sessions that do not collide" (`proposal.md`, DEC-1 to DEC-8).

## Context

- `test-strategy` has the principle (`SKILL.md:56-60`) but no rungs; `software.md:9, 35` name
  `test-fast` and `test-changed` only.
- `testing-setup.md:20-21` says "module-scoped". It is silent on the plugin, testmon and three lane
  conventions.
- `project-setup` prose: 24,570 of 24,576 bytes.
- Failure cases: `inputs/seeds/`.

## Goals / Non-Goals

**Goals:** one ladder every repository can cite, and a testing reference that keeps parallel
sessions apart. **Non-goals:** the no-gos.

## Decisions

DEC-1 to DEC-8 hold. The rule text is in the spec deltas (`specs/test-strategy/spec.md`,
`specs/lean-project-templates/spec.md`). Planning adds:

- **D-1 The section's place.** *The gate ladder* goes after the matrix in `software.md`. That keeps
  it clear of `harden-checks-and-tests`, which edits rows 34 and 45 (RISK-3).
- **D-2 The pointer** in *When a check runs*: "Which gate each role runs, and which runs queue:
  `references/software.md`, *The gate ladder*."
- **D-3 The citation** in `stage-loop.md` step 2: append `(rungs: test-strategy
  references/software.md, The gate ladder)` to the sentence that ends "(`test-strategy`, *When a
  check runs*)". Nothing else in `epic-delivery` changes.
- **D-4 The trim (DEC-5).** Write the additions first and measure the overflow with `make lint`
  (estimate: about 450 bytes). Then cut, in this order, until `prose_budget` passes:
  1. In `testing-setup.md`: the `test-changed` clause becomes "the task gate (`test-strategy`, *The
     gate ladder*)", and the coverage bullet's floor, which repeats D5 and the archetype table, goes.
  2. In `SKILL.md`: D5's row is cut to "pytest + pytest-bdd (`references/testing-setup.md`)".
  3. Repeated wording in the other `references/` files.

  Never cut a decision, a table row, a `Before you hand over` row or a Quick Start step. If step 3
  still leaves an overflow, the developer gets one question (error row 4).
- **D-5 The test (DEC-6).** It goes in `tests/test_test_strategy.py`, beside `one_home_errors`.
  `HOMES = {"--testmon-forceselect": software.md, "TestmonException": software.md,
  "COMPOSE_PROJECT_NAME": testing-setup.md}`. For each token, the set of files under `skills/` that
  contain it must equal `{home}`. That one assertion catches both a missing fact and a copy.

## Algorithm / approach

1. **The ladder** (`software.md`, D-1). One intro line: a rung is skipped when its result is certain
   (*When a check runs*), and `epic-delivery` applies the rungs to the stage loop.

   | Rung | Owner, moment | Runs | Queue |
   |---|---|---|---|
   | Narrow check | builder, each edit | the edited test file by name, and lint | no |
   | Task gate | builder, once per task, background | the tests the change selects (`make test-changed`) plus the non-test checks | no; its fast-lane fallback does |
   | Seed | lead, at stage start when builders follow, background | the fast lane with slow tests, no coverage, recording selection (`make test-seed`) | yes |
   | Full gates | lead, once per stage before the PR, once after the fix pass | every lane (`make check-all`) | yes |

   - **Queue line (DEC-7):** where the project has the queue (`rdf_persistence.testkit.run_queue`,
     one lock per user at `$XDG_CACHE_HOME/meaningfy/pytest.lock`), each heavy lane runs through it.
     Narrow runs and CI do not.
   - **Seed facts (DEC-3, DEC-8), for testmon 2.4.0:**
     - `-m` or `-k` turns selection off unless `--testmon-forceselect` is set;
     - beside pytest-cov with branch coverage on, it raises `TestmonException` and records nothing.
       So the seed runs without coverage, as its own run.
2. **`testing-setup.md`** (DEC-4):
   - **Datastores:** session-scoped testcontainers fixtures; one `COMPOSE_PROJECT_NAME=<prefix>-<uuid>`
     per session; a free host port passed to the compose file through a variable; torn down at
     session end; flushed per test; marked by path.
   - **Container plugin:** only the conftests of the container folders load it, from
     `pytest_configure` (`config.pluginmanager.import_plugin`), because pytest allows
     `pytest_plugins` only in the rootdir conftest. The unit lanes ignore those folders and run
     without testcontainers.
   - **Lanes:** add three conventions:
     - `slow` and `quarantine` are set per test with `@pytest.mark.<name>`, never stamped by folder;
     - `--cov` flags appear only in Makefile recipes, never in `pytest.ini` `addopts`, so narrow runs
       and the seed run without coverage;
     - tests that share state take one `xdist_group`, and every parallel lane runs with
       `--dist loadgroup`.
3. The pointer (D-2), the citation (D-3), the trim (D-4) and the test (D-5).

**Worked example (the replay, DEC-6).** rdf-persistence `AGENTS.md:72-86`:

| Their row | Derived from |
|---|---|
| Narrow checks | the narrow-check rung |
| Task gate | the task-gate rung |
| Test seed | the seed rung |
| Full gates (`check-all`, plus `test-containers` when adapters changed) | the full-gates rung ("every lane") |
| Docs gate, GitNexus | `epic-delivery`'s ledger, not a rung |

Their `fixtures.py:86-114` maps to item 2's datastore bullet. Their Makefile seed line passes
`--testmon-forceselect` with no `--cov`, as the seed facts say.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Restate when a run is skipped on a rung | cite *When a check runs* | one fact, one owner |
| Copy the ladder into `stage-loop.md` | the D-3 citation | RISK-1 drift |
| Cut a rule to fit the budget | cut repetition (D-4) | DEC-5 |
| Cite rdf-persistence file:line in skill text | state the rule | RISK-4 |

## Error matrix

| # | Failure | Detected by | Response | Fallback |
|---|---|---|---|---|
| 1 | No queue in the project | the queue line's "where" | lanes run unqueued | #363 brings it |
| 2 | No `test-seed`, no selection | `test-changed` absent | the stage loop's no-selection gate (edited test files) | the full gates |
| 3 | testmon past 2.4.0 changes a trap | the version beside the facts | re-check the spike, edit the rung | an issue |
| 4 | The trim still leaves the skill over 24,576 | `make lint` `prose_budget` | cut more (D-4) | ask the developer; no exception (DEC-5) |
| 5 | `harden-checks-and-tests` merges into `software.md` first | rebase conflict | keep both; D-1 places this after the matrix | — |
| 6 | Each xdist worker starts its own stack | worker count on the container lane | accepted: separate projects never collide | the container lane runs on one process |
| 7 | A free port is taken before compose binds it | the container start fails | the session fails, then re-runs | — |
| 8 | A token is quoted elsewhere (CHANGELOG, specs) | the D-5 test scans `skills/` only | not an error | — |

## Attack (inline, P-0006 at SMALL)

| Counterexample | Result |
|---|---|
| A uuid project is left behind when teardown fails | item 2: torn down at session end; error row 7 is fail-fast |
| CI also takes the lock | the queue line: CI does not queue (rdf-persistence `ifdef CI`) |
| The ladder contradicts the stage loop's no-selection case | error row 2: the loop owns it; the rung names the selection |

## Risks / Trade-offs

- **RISK-1** (possible, medium): the ladder and the stage loop drift. Mitigation: D-3 and the spec
  scenario that `epic-delivery` never restates the rungs.
- **RISK-2** (likely until #363, low): a project without the testkit reads "queue" and has none.
  Mitigation: "where the project has the queue" and the named module (DEC-7).
- **RISK-3** (possible, low): a merge conflict with `harden-checks-and-tests` in `software.md`.
  Mitigation: D-1.
- **RISK-4** (likely, low): rdf-persistence evolves. Accepted: the text states rules, not paths.
- **RISK-5** (possible, medium): testmon changes behaviour. Mitigation: the version is named.
- **RISK-6** (possible, medium): wording cuts cannot pay for about 450 bytes. Mitigation: the D-4
  order, then one question to the developer. No exception without one.

## Open Questions

None.
