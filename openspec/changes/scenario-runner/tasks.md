> Derives from: EPIC `scenario-runner` (`proposal.md`). Each task: tests first, at most three files (generated files aside), one behaviour. `· small <n>` marks a task for bundling, `n` the estimated added lines outside tests and docs; unmarked tasks keep their own builder because they touch spend or the login (1.2, 1.5, 1.6, 1.7, 1.8), are owner gates or model runs (2.x, 4.1 to 4.4), or are docs and features. Impact (GitNexus, index 64 commits behind, indicative) is pasted per task; a task with none edits no existing symbol. Riskiest task: 1.6. Tasks 2.2 and 4.2 to 4.4 run models and start only on the owner's dated rows `A-1` and `A-2` (X-7, `design.md#d-13`).

## 1. Stage 1: the runner core, no model run (DEC-1, 2, 3, 11, 14, 15, 17, 18, 19)

- [x] 1.1 `tools/scenarios/layout.py`, `tests/test_scenario_layout.py`, `tests/scenarios/policy.yaml`: load a scenario folder; fail on a missing file, a key outside `limits.yaml`'s four, a model alias, bare `Bash`; the test loads every folder under `tests/scenarios/` (`design.md#d-1`) · small 90
- [x] 1.2 `tools/scenarios/approvals.py`, `tests/test_scenario_approvals.py`, `openspec/changes/scenario-runner/inputs/approvals.md` (header row only): the fixed path from `--change`, the seven-column row, `*` refused, models and runs checked, estimate, per-run cap, `CI` refusal; the INV-1 property; a test that no file under `.github/` names `scenario_run` (`design.md#d-2`, INV-1)
- [x] 1.3 `tools/trigger_run.py`, `tests/test_trigger_run.py`: extract `scratch_env(home)` from `run_one`, behaviour unchanged; the test pins the environment keys (`design.md#d-4`) · small 10
  Impact: `run_one` LOW (1 direct caller, in Tests; 0 processes). `parse` is imported later, not edited (LOW, 1 direct).
- [x] 1.4 `tools/scenarios/measure.py`, `tests/test_scenario_measure.py`: from a digest folder, counts, models per role, tokens per `<phase>/<stage>`, `marks`, `start_tokens`; the token scan of transcripts; fixtures written by the test (`design.md#d-6`) · small 80
- [x] 1.5 `tools/scenarios/record.py`, `tests/test_scenario_record.py`: `covers_hash` with the scenario folder, `started` and final lines, append-only, `flock` refusal, spent with killed runs charged at their cap; one test per INV-2 path (`design.md#d-5`, `design.md#d-7`, INV-2)
- [x] 1.6 `tools/scenarios/home.py`, `tests/test_scenario_home.py`: sweep of leftover homes, `mkdtemp` outside the repository, login copy with missing and expired refusals, the deny settings, bundle install and input commit with stubbed commands, login removal in `finally` after an error (`design.md#d-3`, RISK-4)
- [x] 1.7 `tools/scenarios/session.py`, `tests/test_scenario_session.py`: the `claude -p` flags with the per-run cap, timeout, `parse`, the five statuses; a stub `claude` on `PATH` (`design.md#d-4`, INV-2 internal path)
  Impact: imports `scratch_env` and `parse` from `tools/trigger_run.py` (both LOW, see 1.3).
- [x] 1.8 `tools/scenarios/run.py`, `tools/scenario_run.py`, `tests/test_scenario_cli.py`: subcommand `run` (lock, sweep, approval, per run `started` line, home, session, score, digest as a command, measure, record, cleanup); exit 0, 1 on a non-`ok` run, 2 on refusal (`design.md#d-2`, `design.md#d-5`)
  Impact: `session_digest.py` is called as a command; no symbol edited.
- [x] 1.9 `tests/scenarios/meaningfy-building/epic-planning/shape-lint-size/` `scenario.yaml` (prompt: shape this EPIC, the owner is away, decide by recommendation, ask nothing, stop after `proposal.md`; tools `Skill Read Write Edit Glob Grep Bash(git *)`), `limits.yaml` (`lead` Opus, 1 session, 0 workers, 0 reviews), `expected.md` (`design.md#d-12`) · small 0
- [x] 1.10 the same folder's `input/AGENTS.md` and `input/seed.md` (the seed "the lint should flag a skill over 24 KB") (`design.md#d-12`) · small 0
- [x] 1.11 the same folder's `score` (4 checks ÷ 4: `proposal.md` exists, appetite named, no-gos non-empty, a `DEC-`; decisions = `DEC-` count) and `tests/test_scenario_scores.py` on a passing and a failing work folder (`design.md#d-12`) · small 30
- [x] 1.12 `tests/scenarios/README.md`: layout, commands, the approval row, login handling, what a verdict covers (`design.md#d-1`, `design.md#d-2`)

## 2. Stage 2: the spike, on approval A-1 (DEC-7, 12)

- [x] 2.1 Gate: the owner's dated row `A-1` in `inputs/approvals.md` (owner action; no agent writes it) (`design.md#d-13`)
- [x] 2.2 Run `shape-lint-size` three times under `A-1`; `evidence/spike.md`: cost per run, spread, `start_tokens` against the 47,017-token reference (DEC-12), statuses, the budget-stop field. Accepted only if each run's cost stayed within its cap (else RISK-8 is recorded and the batch stopped), the owner's own login still works after the runs (RISK-9), and no transcript holds the token, and a deliberate read of `<home>/.claude/.credentials.json` by the session's own file tools is denied (D-19); a PLAN change becomes a D-n under a new `## Delivery decisions` in `design.md` (`design.md#d-13`)
- [x] 2.3 `tests/fixtures/scenarios/spike-record.jsonl` and a case in `tests/test_scenario_compare.py` (or `test_scenario_record.py` when stage 3 has not run): the spike's real record parses and compares (`design.md#d-13`) · small 0

## 3. Stage 3: compare, accept, affected, upload, the delivery scenario, no model run (DEC-2, 4, 5, 8, 13, 20)

- [x] 3.0a Before any further model run (D-30): `shape-lint-size/score` reads `openspec/changes/*/proposal.md` and its prompt names `seed.md`; a score test on that layout (D-29) · small 0
- [x] 3.0b Before any further model run (D-30): the token scan in `run.py` fails closed when no token is read; the final record carries a `scanned` field and a token count; tests for both (`design.md#d-9`) · small 0
- [x] 3.0c Before any further model run (D-30): the deny probe covers `Glob`, `Edit` and `Write` as well as `Read` and `Grep`, recorded in `evidence/spike.md` · small 0
- [x] 3.1 `tools/scenarios/compare.py`, `tests/test_scenario_compare.py`: the D-8 order (`STALE`, `INSUFFICIENT`, tolerance, the DEC that names the scenario), the `covers:` line and non-`ok` count, on stub records; Example 2 as a test (`design.md#d-8`) · small 90
- [x] 3.2 `tools/scenarios/baseline.py`, `tests/test_scenario_baseline.py`: `accept` only for an allowed verdict; one example per INV-3 path (`design.md#d-9`, INV-3) · small 50
- [x] 3.3 `tools/scenarios/affected.py`, `tests/test_scenario_affected.py`: D-7 hashes against the baseline; the INV-4 property (`design.md#d-10`, INV-4) · small 40
- [x] 3.4 `tools/scenario_run.py`, `tests/test_scenario_cli.py`: subcommands `compare`, `accept`, `affected` and exit codes (`design.md#d-8`) · small 40
- [x] 3.5 `tools/langfuse_route.py`, `tools/trigger_upload.py`, `tests/test_langfuse_route.py`: `post` and `attr` moved; `main()` guard, command line unchanged (`design.md#d-11`) · small 30
  Impact: `post` LOW (1 direct caller, the module body), `attr` LOW (1 direct caller, the module body); 0 processes.
- [ ] 3.6 `tools/scenarios/upload.py`, `tests/test_scenario_upload.py`, `tools/scenario_run.py`: subcommand `upload`; spans, tags, ids from `run_id` distinct across runs and re-baselines; refusal without keys or on `invalid`; a test that no span holds the token; no network (`design.md#d-11`) · small 60
- [x] 3.7 `tests/scenarios/meaningfy-building/epic-delivery/small-plan-one-task/` `scenario.yaml` (prompt: deliver the change `one-task`; tools command-scoped `git`, `pytest`), `limits.yaml` (`lead`, `implementer`, `code-reviewer` Sonnet; 1 session, at most 3 workers, at most 1 review), `expected.md` (`design.md#d-12`) · small 0
- [x] 3.8 the same folder's `input/AGENTS.md` ("no remote: end the stage at the gated commit and `handover.md`, no PR"), `input/src/tiny/__init__.py`, `input/tests/test_tiny.py` (`design.md#d-12`) · small 0
- [x] 3.9 the same folder's `input/openspec/changes/one-task/` `proposal.md`, `design.md`, `tasks.md`: a gated SMALL PLAN of one task (`design.md#d-12`) · small 0
- [ ] 3.10 the same folder's `score` (3 checks ÷ 3: `pytest` green, the task ticked, `handover.md` in the last commit) and its cases in `tests/test_scenario_scores.py` (`design.md#d-12`) · small 30
- [ ] 3.11 `tests/features/skill-scenarios.feature`: one scenario per spec scenario, each naming its proving test file; one `@manual` acceptance: both scenarios run under an approval, compared and accepted (`design.md#d-8`)

## 4. Stage 4: first baselines and the rule, on approval A-2 for 4.2 to 4.4 (DEC-5, 13, 15)

- [ ] 4.1 Gate: the owner's dated row `A-2` in `inputs/approvals.md` (owner action) (`design.md#d-13`)
- [ ] 4.2 Under `A-2`: `small-plan-one-task` once as a cost probe; if it exceeds its cap or the probe shows the scenario too large, cut it as a D-n before 4.3 (`design.md#d-13`, RISK-10)
- [ ] 4.3 Under `A-2`: `policy.runs` runs of each scenario; `accept` writes both `baseline.json`; the D-13 spread rule applied to `runs` (`design.md#d-9`)
- [ ] 4.4 The `@manual` acceptance of 3.11, recorded in `evidence/acceptance.md` (`design.md#d-8`)
- [ ] 4.5 Upload both baselines when OQ-3 is answered; otherwise the OQ-3 todo stays open (`design.md#d-11`)
- [ ] 4.6 `docs/development/README.md` §9 line, `tests/evals/README.md` spend pointer to `tests/scenarios/README.md`, `CHANGELOG.md` line (`design.md#d-14`) · small 0

## Open todos

- [ ] OQ-1 Row `A-1` for the spike: three runs of `shape-lint-size` on Opus; the owner sets cap, ceiling and models, no unit cost exists yet (X-7) (`design.md#d-2`)
- [ ] OQ-2 Row `A-2` for the baselines, from the spike's unit cost (owner, X-7) (`design.md#d-2`)
- [ ] OQ-3 Langfuse endpoint and keys, or no upload (owner, DEC-4) (`design.md#d-11`)
- [ ] OQ-4 Held-out scenarios and a rubric judge: a later EPIC (RISK-5, DEC-9) (`design.md#d-8`)
- [ ] OQ-5 `evaluate-catalogue`'s re-derived PLAN cites the spend requirement and drops its own (its planner, DEC-10) (`design.md#d-2`)
- [ ] OQ-6 LI-10's lint check for scenario folders, in `lint-contract`'s form, in a later EPIC (DEC-11) (`design.md#d-1`)
- [ ] OQ-7 The owner validates DEC-3 to DEC-20, taken by recommendation while away (`inputs/qa.md`) (`design.md#dec-16`)
- [ ] OQ-8 Scenario sign-off skipped under R-0033; recorded, not owed (`inputs/qa.md`) (`design.md#d-12`)
- [ ] OQ-9 The budget-stop field and the login-expiry signal (design OQ-6): task 2.2 names both, then 1.6 and 1.7 check them (`design.md#d-4`)

## Roadmap

- [x] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7 · 1.8 · 1.9 · 1.10 · 1.11 · 1.12
- [ ] 2.1 · 2.2 · 2.3 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 3.8 · 3.9 · 3.10 · 3.11 · 4.1 · 4.2 · 4.3 · 4.4 · 4.5 · 4.6

## Verification

`make validate` and `make validate-spine` green on each stage's head commit (local gates, X-8);
`openspec validate scenario-runner --strict`; the clarity gate at 9/10; stage 4's `@manual`
acceptance in `evidence/acceptance.md`. No test in `make validate` runs a model.
