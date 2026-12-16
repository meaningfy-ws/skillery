> Derives from: EPIC `scenario-runner` (`proposal.md`), re-shaped 2026-12-16 (DEC-21 to DEC-29). Each task: tests first, at most three files (generated files aside), one behaviour. `· small <n>` marks a task for bundling, `n` the estimated added lines outside tests and docs; unmarked tasks keep their own builder (spend, login, model runs, owner gates, skill text). Impact (GitNexus) is pasted per task; on 2026-12-16 the index did not hold `tools/scenarios/`, so a text search stands in and the lead re-indexes before stage 4. Riskiest open task: 4.3 (the keep step beside the login). Model tasks start only on their dated row (`design.md#d-13`): 5.1 to 5.3 on `A-2`, 5.5 on `A-4`, 6.3 and 6.4 on `A-3`. A task that waits on an owner answer when its stage ends is closed by a D-n "skipped, OQ-n open" (design error matrix).

<!-- Stages 1 to 3 delivered (PRs #559, #568, #570, #590). Stage 4 (no spend) goes first: it edits
     epic-delivery, which small-plan-one-task covers. Stages 5 and 6 share only CHANGELOG.md
     (DEC-26): either may go first. Each stage is one PR. -->

## 1. Stage 1: the runner core, no model run (DEC-1, 2, 3, 11, 14, 15, 17, 18, 19)

- [x] 1.1 `tools/scenarios/layout.py`, `tests/test_scenario_layout.py`, `tests/scenarios/policy.yaml` (`design.md#d-1`) · small 90
- [x] 1.2 `tools/scenarios/approvals.py`, `tests/test_scenario_approvals.py`, `inputs/approvals.md` header (`design.md#d-2`, INV-1)
- [x] 1.3 `tools/trigger_run.py`: `scratch_env(home)` extracted, behaviour unchanged (`design.md#d-4`) · small 10
- [x] 1.4 `tools/scenarios/measure.py`, `tests/test_scenario_measure.py` (`design.md#d-6`) · small 80
- [x] 1.5 `tools/scenarios/record.py`, `tests/test_scenario_record.py` (`design.md#d-5`, INV-2)
- [x] 1.6 `tools/scenarios/home.py`, `tests/test_scenario_home.py` (`design.md#d-3`, RISK-4)
- [x] 1.7 `tools/scenarios/session.py`, `tests/test_scenario_session.py` (`design.md#d-4`)
- [x] 1.8 `tools/scenarios/run.py`, `tools/scenario_run.py`, `tests/test_scenario_cli.py`: subcommand `run` (`design.md#d-2`, `design.md#d-5`)
- [x] 1.9 `shape-lint-size` `scenario.yaml`, `limits.yaml`, `expected.md` (`design.md#d-12`) · small 0
- [x] 1.10 the same folder's `input/` (`design.md#d-12`) · small 0
- [x] 1.11 the same folder's `score` and `tests/test_scenario_scores.py` (`design.md#d-12`) · small 30
- [x] 1.12 `tests/scenarios/README.md` (`design.md#d-1`, `design.md#d-2`)

## 2. Stage 2: the spike, on approval A-1 (DEC-7, 12)

- [x] 2.1 Gate: row `A-1` (D-26)
- [x] 2.2 Three runs of `shape-lint-size`; `evidence/spike.md` (`design.md#d-13`)
- [x] 2.3 The spike's record as a fixture (`design.md#d-13`) · small 0

## 3. Stage 3: compare, accept, affected, upload, the delivery scenario, no model run (DEC-2, 4, 5, 8, 13, 20)

- [x] 3.0a The score reads the real layout (D-29) · small 0
- [x] 3.0b The token scan fails closed; `scanned` field (`design.md#d-6`) · small 0
- [x] 3.0c The deny settings cover `Glob`, `Edit`, `Write`, on stub records; the live probe is 4.8 · small 0
- [x] 3.1 `tools/scenarios/compare.py` (`design.md#d-8`) · small 90
- [x] 3.2 `tools/scenarios/baseline.py` (`design.md#d-9`, INV-3) · small 50
- [x] 3.3 `tools/scenarios/affected.py` (`design.md#d-10`, INV-4) · small 40
- [x] 3.4 `compare`, `accept`, `affected` subcommands (`design.md#d-8`) · small 40
- [x] 3.5 `tools/langfuse_route.py`: `post`, `attr` moved (`design.md#d-11`) · small 30
- [x] 3.6 `tools/scenarios/upload.py`, subcommand `upload` (`design.md#d-11`) · small 60
- [x] 3.7 `small-plan-one-task` `scenario.yaml`, `limits.yaml`, `expected.md` (`design.md#d-12`) · small 0
- [x] 3.8 the same folder's `input/` (`design.md#d-12`) · small 0
- [x] 3.9 the same folder's `input/openspec/changes/one-task/` (`design.md#d-12`) · small 0
- [x] 3.10 the same folder's `score` and its cases (`design.md#d-12`) · small 30
- [x] 3.11 `tests/features/skill-scenarios.feature` (`design.md#d-8`)

## 4. Stage 4: runner fixes and check-scope corrections, no new spend (DEC-27, 28, 29)

- [x] 4.1 Gate: row `A-2` written on the owner's written instruction ([D-26](evidence/delivery-decisions.md#d-26) form); cost probe run once (`3994c5f23bb0`: `ok`, $0.2748 under the $5 cap, so no cut for cost; score 0.0) (`design.md#d-13`)
- [ ] 4.2 `tools/scenarios/session.py`, `tests/test_scenario_session.py`: a result with `subtype` `error_max_budget_usd` classifies as `stopped`; the batch stops; a stub stream with the spike's fields (`design.md#d-32`). **Accept:** red, then green; `error` and `ok` cases unchanged · small 10
  Impact: `classify` is called by `run_session` (same file) and tests only (text search).
- [ ] 4.3 `tools/scenarios/home.py`, `tests/test_scenario_home.py`: the keep step of D-33 (after the login is removed: copy `work/` without `.git`, `git log --stat` as text, the transcript folder; scan the copy; delete it on a hit); one example per INV-6 path, a token planted in `work/` and in `.git` (`design.md#d-33`, INV-6, RISK-15). **Accept:** red, then green; no example leaves the token in a kept folder · small 35
  Impact: `scratch_home` is used by `run.py` and the home tests (text search).
- [ ] 4.4 `tools/scenarios/run.py`, `tools/scenario_run.py`, `tests/test_scenario_cli.py`: `run --keep <dir>`, refused inside the repository, passed to the keep step; the record gains `kept` (`design.md#d-33`). **Accept:** red, then green · small 15
  Impact: `_scenario_run` is called by `run_command` only; `run_command` by `tools/scenario_run.py` (text search).
Tasks 4.5 to 4.8 touch no code symbol (skill text, a text test, features): no impact lines. The text to write is quoted here, from [ES D-3](../evidence-scope/design.md#d-3) and [ES D-8](../evidence-scope/design.md#d-8) (frozen 2026-12-16); `tasks.md` wins if they differ.

- [ ] 4.5 `tests/test_check_scope.py` (red: the three lines below), `skills/stage-check/SKILL.md`, `skills/test-strategy/references/check-scope.md` (`design.md#d-35`; the live "not the head of the diff range" fails every two-task stage). Write: (a) DELIVERED ahead of the stage by direct PR #608 (owner, 2026-12-16; the live line failed every two-task stage): `stage-check/SKILL.md` now reads "the gate evidence names no commit, or a file that item covers changed after that commit", with its test in `tests/test_check_scope.py`; the builder only checks it is on the base; (b) `check-scope.md`, Contract row, replacing "a gap: the owner or counsel reads it": "the adversarial reader on what a party can claim (`guardrails`); then the owner or counsel", and the *Owner* cell adds `guardrails`; (c) `check-scope.md`, first question, replacing "which commit": "which commit, and has what it read changed since". **Accept:** green; `make lint`, `make bundles`, `make skill-inventory` leave no difference
- [ ] 4.6 `tests/test_check_scope.py` (red: five lines), `skills/test-strategy/references/check-scope.md`, `skills/epic-delivery/assets/templates/builder-brief.md` (`design.md#d-35`). Write in `check-scope.md`'s first table: "Did it answer, or only exit cleanly? Count the expected rows; an empty result is not a pass" and "What happens where it cannot decide? It says so; test the condition under which it answers"; in its reference list: "Run a fast path, cache or special case against the general path, on one build" and "Check a port by the original's behaviour, not by its comments"; in `builder-brief.md`, *Out of scope*: "a ban states its purpose and how the result is checked". **Accept:** as 4.5
- [ ] 4.7 `tests/test_check_scope.py` (red), `skills/formal-reasoning/SKILL.md`: its check-scope row adds "test first the obligations listed as open" (`design.md#d-35`). **Accept:** as 4.5 · small 1
- [ ] 4.8 `tests/features/agents/verifier.feature` (the checker is `verifier`): Scenario "Evidence older than a change to its file is a no"; `tests/features/agents/implementer.feature`: Scenario "A replaced method is reported in the report" (ES task 2.2; `design.md#d-35`). **Accept:** `make validate` green

## 5. Stage 5: diagnosis, first baselines and the rule (DEC-5, 13, 15, 29; A-2, A-4)

- [ ] 5.1 Under `A-2`: the diagnostic run(s) of `small-plan-one-task` with `--keep`, numbered as `design.md` Example 1; read the kept folder against H1 to H5; `evidence/delivery-diagnosis.md`: the cause with its transcript lines and the hypotheses excluded, or "undiagnosed" (`design.md#d-33`). **Accept:** a cause or "undiagnosed"; each of H1 to H5 marked "cause", "excluded" or "not seen"; the kept folders removed after reading
- [ ] 5.2 A cause found: the fix as a D-n in `evidence/delivery-decisions.md`, test first (a case in `tests/test_scenario_scores.py` or `tests/test_scenario_home.py`), then one of the scenario's `input/`, prompt, `allowed_tools`, or `home.py`; one confirming run under `A-2` (`design.md#d-33`). Confirmed: that run is `ok` with `score: 1.0`. Cut: "undiagnosed", or the confirming run below 1.0 or not `ok`; the cut is a D-n (RISK-10) and the scenario takes no baseline and keeps its folder; `affected` keeps listing it, and §9's recorded skip cites that D-n. **Accept:** confirmed, or the cut recorded
- [ ] 5.3 Under `A-2`: `policy.runs` runs of each kept scenario (count in `design.md` Example 1); `compare` gives `NO-BASELINE`; `accept` writes each `baseline.json`; the spread rule (`design.md#d-13`, `design.md#d-9`). **Accept:** one `baseline.json` per kept scenario; spent within `A-2`'s ceiling
- [ ] 5.4 The `@manual` acceptance of `tests/features/skill-scenarios.feature` (3.11) on the 5.3 records, in `evidence/acceptance.md` (`design.md#d-8`)
- [ ] 5.5 Under row `A-4` (owner; OQ-12): the live deny probe of `Glob`, `Edit`, `Write` on `<home>/.claude/`, in `evidence/spike.md` as [D-19](evidence/delivery-decisions.md#d-19)'s read probe; a probe, no feature (`design.md#d-3`). **Accept:** three denials, no token in the stream; or a D-n "skipped, OQ-12 open"
- [ ] 5.6 Upload both baselines (`design.md#d-11`), or a D-n "skipped, OQ-3 open"
- [ ] 5.7 `docs/development/README.md` §9 line, `tests/evals/README.md` spend pointer (one seven-column ledger per running change, DEC-25), `CHANGELOG.md` line (`design.md#d-14`) · small 0

## 6. Stage 6: the check-scope text measured and settled (DEC-22, 23, 27; A-3)

- [ ] 6.1 Gate: row `A-3` in `inputs/approvals.md`: seven columns, scope `c-1, c-2, c-3, c-4, c-5`, model `claude-haiku-5-5`, `Cap` and ceiling as OQ-11 (owner, X-12) (`design.md#d-13`). **Accept:** the dated row
- [ ] 6.2 Build both plugins from one commit X after stage 4 (`design.md#d-34`). F, the ten files: `skills/epic-delivery/assets/templates/builder-brief.md`, `skills/epic-delivery/references/team-and-briefs.md`, `skills/epic-planning/SKILL.md`, `skills/formal-reasoning/SKILL.md`, `skills/guardrails/SKILL.md`, `skills/guardrails/references/subagent-reports.md`, `skills/linkml-engineering/SKILL.md`, `skills/stage-check/SKILL.md`, `skills/test-strategy/SKILL.md`, `skills/test-strategy/references/check-scope.md`. INV-5's row in `evidence/check-scope.md`: X, the `git log` check, CLI version, `diff -rq` listing only files of F. No spend. **Accept:** the row; a mismatch is the D-n of `design.md#d-34` before any run
- [ ] 6.3 Under `A-3`: *before*, one call, 15 runs (`design.md#d-34`); spent summed after the call; upload as `evidence-scope before`. **Accept:** five rows, passes out of 3, cost with judge; spent ≤ the ceiling
- [ ] 6.4 Under `A-3`: *after*, one call, 15 runs; reruns from the reserve as the error matrix says; a person's reading beside each grade; upload as `evidence-scope after`. **Accept:** the *after* column; total spent ≤ the ceiling, stated
- [ ] 6.5 Verdicts per `design.md#d-35`: a D-n per case in `evidence/delivery-decisions.md`; "not measured" for [ES D-7](../evidence-scope/design.md#d-7)'s untested lines, in `evidence/check-scope.md`. **Accept:** a verdict per case

  | Case | What it can remove ([ES D-7](../evidence-scope/design.md#d-7)) | Task | Files | Spec delta |
  |---|---|---|---|---|
  | C-1, C-5 | the `Substituted:` line | 6.6 | `guardrails/SKILL.md`, `guardrails/references/subagent-reports.md` | `specs/subagent-dispatch`, `specs/epic-delivery` |
  | C-2 | each of the three "no" items, only its own line | 6.7 | `stage-check/SKILL.md` | `specs/epic-delivery` |
  | C-3 | the sentence on tuned scores | 6.8 | `test-strategy/SKILL.md` | `specs/test-strategy` |
  | C-4 | the mistake row on references | 6.8 | `test-strategy/references/check-scope.md` | `specs/test-strategy` |

- [ ] 6.6 C-1 or C-5 removes: the line from both `skills/guardrails/` files and its assertion from `tests/test_check_scope.py`; else ticked "kept" (`design.md#d-35`) · small 0
- [ ] 6.7 C-2 removes one or more of its three items: each removed item's line from `skills/stage-check/SKILL.md` and its assertion from `tests/test_check_scope.py`; else ticked "kept" (`design.md#d-35`) · small 0
- [ ] 6.8 C-3 or C-4 removes: its line from the `skills/test-strategy/` file of the table and its assertion from `tests/test_check_scope.py`; else ticked "kept" (`design.md#d-35`) · small 0
- [ ] 6.9 The spec delta of each removal (table): the requirement or scenario that states the removed line, removed (`design.md#d-35`). **Accept:** `openspec validate scenario-runner --strict` green
- [ ] 6.10 `CHANGELOG.md`: the `6c68f77a` entry matched to what stayed; `make validate` green · small 0

## Open todos

- [x] OQ-1 Row `A-1` (D-26) · [x] OQ-2 Row `A-2` (D-26 form)
- [ ] OQ-3 Langfuse endpoint and keys for scenario uploads, or none (owner, DEC-4); the owner's keys served `evidence-scope` task 1.4
- [ ] OQ-4 Held-out scenarios and a rubric judge: a later EPIC (RISK-5, DEC-9)
- [ ] OQ-5 `evaluate-catalogue`, when resumed, cites the spend requirement and the seven-column ledger (its planner; DEC-10, DEC-25)
- [ ] OQ-6 LI-10's lint check for scenario folders, in a later EPIC (DEC-11)
- [ ] OQ-7 The owner validates DEC-3 to DEC-29, taken by recommendation (`inputs/qa.md`)
- [ ] OQ-8 Scenario sign-off skipped under R-0033; recorded, not owed
- [x] OQ-9 The budget-stop and login-expiry signals: named (D-28); expiry checked (D-22); `stopped` is task 4.2
- [ ] OQ-10 Was the merge of `6c68f77a` (PR #606) before *before* intended? (owner; DEC-27; not blocking)
- [ ] OQ-11 Row `A-3`: 36 runs (30 and a reserve of 6), Haiku; recommended `Cap` $0.05, ceiling $0.50 (unit $0.0061 with judge, so about $0.22; the ceiling is 2.3× that) (owner, X-12)
- [ ] OQ-12 Row `A-4`: the deny probe, one run, `claude-sonnet-5-5`; recommended `Cap` and ceiling $0.50 (owner, X-12)
- [ ] OQ-13 The fake Langfuse record of stage 3 (dataset `scenarios`, run `r1`): delete or keep (owner)
- [ ] OQ-14 Issues #560 and #571: the findings under the floor stay there; none blocks stage 4 or 5

## Roadmap

- [x] 1.1 to 1.12 · 2.1 to 2.3 · 3.0a to 3.11 · 4.1
- [ ] 4.2 to 4.8 · 5.1 to 5.7 · 6.1 to 6.10

## Verification

`make validate` and `make validate-spine` green on each stage's head (X-8);
`openspec validate scenario-runner --strict`; the clarity gate at 9/10; `evidence/acceptance.md`
and `evidence/check-scope.md` complete; spend per row at or under its ceiling. No test in
`make validate` runs a model.
