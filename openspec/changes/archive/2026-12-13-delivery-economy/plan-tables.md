# PLAN tables: delivery-economy

Reference tables of [`design.md`](design.md), part of the PLAN. The decisions are in `design.md`;
this file holds only their rows.

## T-1: Files per stage

| Stage | Files |
|---|---|
| 1 | `skills/epic-delivery/scripts/merge-ready.sh` (new); `skills/epic-delivery/SKILL.md` (*Authority*, Quick Start, *Before you hand over*); `references/stage-loop.md` (Prepare, T3, step 6, check ledger); `agents/team-lead.md` (*Refuses*: the merge condition); `tests/features/agents/team-lead.feature` (the two merge rows); `skills/test-strategy/references/software.md` (the Full gates row); `tests/test_merge_ready.py` (new) |
| 2 | `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` (`reviews`, the `apply` criteria); `mods/navigator/types.d.ts`, `lib/workflow.ts`, `lib/dispatch.ts`; `skills/epic-delivery/SKILL.md` (*Review sets*); `references/stage-loop.md` (Prepare: tester condition, security-surface line, small-stage count; floor, one fix pass, the LARGE example); `references/team-and-briefs.md` (line 17: the lens-to-role rule; line 57: one result line per lens; tester brief with the security checklist, epic-end input); `tests/features/review-sets.feature` (rewritten before the build, task 2.1); `skills/test-strategy/references/architecture.md` (lines 9, 12), `use-cases/UC-W18-programming-team-lead.md` (line 83) (lens mentions only); `skills/meaningfy-code-review/SKILL.md` (three lenses, procedure, cap); `agents/code-reviewer.md`; `skills/session-retrospective/` (`SKILL.md`, `scripts/epic_report.py`: *Review cost*); `skills/test-strategy/references/software.md`, `documentation.md`, `inventory.md` (lens mentions only); `skills/writing-antipatterns/references/inversion-matrix.md`, `skills/meaningfy-release/references/supply-chain.md` (lens mentions, if any); `README.md`; `docs/development/README.md`, `workflows.md`; `docs/environment/navigator.md`; `tests/trigger_probes.yaml` |
| 3 | `mods/no-poll-loops/no-poll-loops.mjs`; `hooks.yaml`; `agent-runtime`'s enforcement data (path known after it merges); `skills/epic-delivery/references/stage-loop.md` (Prepare, T1), `assets/templates/builder-brief.md`; `skills/test-strategy/references/software.md`; `skills/project-setup/` (`scripts/scaffold.sh`, `assets/templates/root/Makefile.tmpl`, `pyproject.toml.tmpl`, `dot-gitignore`, new `assets/templates/test-queue/`, `references/testing-setup.md`) |

Every stage also: `CHANGELOG.md`, `make bundles`, `make skill-inventory`. Lines of `stage-loop.md`
about the navigator belong to `workflow-engine` and are not edited.

## T-2: Tests written, moved or rewritten

| Test | Lane that runs it | What it proves after the change |
|---|---|---|
| `tests/test_merge_ready.py` (new) | `make test`, CI | the script and the two commands of `stage-loop.md` with a stub `gh`: the 20 cases of [`inputs/merge-ready.trial.py`](inputs/merge-ready.trial.py), among them a skipped run, a queued run that fails, no run, a late push, a changed file seen from a subfolder, a job with no steps, a red check, a missing review and a failing `gh` |
| `mods/navigator/lib/workflow.test.ts` (review sets as data) | `make mods`, CI | the new sets; `epic_end` accepted, a malformed one reported; an old id reported with the D-14 map; `small_stage` with 0 reviewers accepted; `LENSES` equals the ids of `meaningfy-code-review`'s table (the invariant) |
| `mods/navigator/lib/dispatch.test.ts`, `lean.test.ts` (quota, over-spawn) | `make mods`, CI | ceiling 2 from MEDIUM, 3 on a risk from LARGE, 1 at SMALL; a small stage allows 0 reviewers; the old `small_stage` cases move to a fixture |
| `tests/test_session_retrospective.py` (*Review cost*) | `make test`, CI | the new section from a fixture of result lines and `agents.jsonl`: runs, tokens, findings per lens per stage; old `lens=L1+L2` lines still read |
| `mods/navigator/lib/epic-delivery-adversarial.test.ts` (set counts) | `make mods`, CI | same cases on the new counts |
| `tests/features/agents/team-lead.feature` | feature lint in `make validate` | the lead merges under `merge-on: local-gates` and refuses on a red check |
| `tests/features/agents/code-reviewer.feature` | feature lint in `make validate` | three lenses, accepted groups, refusal text, the D-14 answer to an old id, three-run deep review, the cap |
| `tests/features/epic-delivery.feature` (*Challenge and check scale…*) | feature lint in `make validate` | the rows of T-5, the small-stage skip, the tester on a security surface; the stale five-lens MEDIUM row goes |
| `tests/trigger_probes.yaml` (the two review probes) | `make test`, CI | same triggers, new wording |
| `mods/no-poll-loops/no-poll-loops.test.mjs` | `make mods`, CI | the three denied shapes with every `grep` spelling of D-9, and their near misses; every present case stays |
| `tests/test_project_setup_templates.py` | `make test`, CI | a scaffold without the flag keeps its lanes; with it, `make -n` shows the queue, and plain pytest under `CI=1` |
| `tests/test_test_strategy.py` | `make test`, CI | unchanged |

No test is removed without a replacement in this table.

## T-3: Proof of the eight scenarios (DEC-13)

All files are in `tests/features/`.

| No. | Feature file | How it is proven | Task |
|---|---|---|---|
| 1 | `test-queue-for-parallel-sessions.feature` | by hand, two opted-in scaffolds on one machine; counts and log lines in `evidence/acceptance.md` | 3.8 |
| 2 | `wait-hook.feature` | `no-poll-loops.test.mjs` | 3.2 |
| 3 | `builder-heavy-lanes.feature` | tests of the enforcement data; its `@manual` scenario by hand | 3.3, 3.8 |
| 4 | `review-sets.feature` (three lenses, the small-stage skip, the scoped epic end, the tester on a security surface, the D-14 answer) | navigator tests for the sets; the reviewer's and the lead's answers by hand | 2.2, 2.9 |
| 5 | `review-report-cap.feature` | by hand, one review of a diff with planted findings | 2.9 |
| 6 | `merge-policy.feature` | `tests/test_merge_ready.py`; the report's wording by the checker of stage 1 | 1.2 |
| 7 | `unattended-escalation.feature` | by hand, one non-interactive session on a throwaway change | 1.6 |
| 8 | `delivery-baseline.feature` | by hand, after the owner's approval (O-2) | 3.8 |

## T-4: The two merge commands

`<n>` is the PR, `<gate-sha>` the commit named in the pasted result, `<id>` the change, `<scripts>` the
skill's `scripts/` folder. The merge method (`--merge`) follows the repository. Run from any folder
of the repository, in the background, after the push.

`merge-on: ci`:

```bash
sha=$(<scripts>/merge-ready.sh ci <n>) && gh pr merge <n> --match-head-commit "$sha" --merge --delete-branch
```

`merge-on: local-gates`:

```bash
sha=$(<scripts>/merge-ready.sh local-gates <n> <gate-sha> <id>) && gh pr merge <n> --match-head-commit "$sha" --admin --merge --delete-branch
```

Example 2 of the design, the #407 case: the PR lists one passing secret scan; the CI run is
`queued`. Before: the watch returned, the guard saw one pass, the PR merged. Now: the script waits
for the queued run; if it ends in failure, the confirmation refuses and nothing merges.

Evidence, 2026-12-12: the 20 stub cases pass (`python3 inputs/merge-ready.trial.py`); the `ci` form of
the script, read-only, prints the head commit of the merged PR #439. No real merge was made.

## T-5: The review sets

`reviews` in `epic-delivery.workflow.json` (D-5). `ux`, `check` and `checker` do not change;
`tester` keeps its text, its condition in `stage-loop.md` gains the security surface (DEC-18).
`challenge` says these sets in words: the small-stage skip, the scoped epic end, security with the
tester, and what the deep review is.

| Appetite | `reviewers`, `lenses` | `small_stage` | `epic_end` | `risk_reviewers` |
|---|---|---|---|---|
| TINY, SMALL | 1, `["correctness","design"]` | none | none | none |
| MEDIUM | 1, `["correctness","design"]` | none | `[["correctness"],["design"]]` | none |
| LARGE, VERY LARGE, HUGE | 1, `["correctness","design"]` | `{150, 0, []}` | the same | 3 (`correctness`, `design`, `security`) |

`matrix` and `model-matrix.json` do not change: model roles are keyed on roles (D-5).

## T-6: Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Put the merge inside the script | confirm in the script, merge in the command | it would pass the engine's merge gate unseen |
| Treat "no check listed" as green | need at least one run and one check | #337, #407 |
| Take a red Actions job as "did not run" without looking | count its steps | a real failure would merge |
| Add the epic-end set on top of the stage's run | run it in its place | pays twice for the same lenses |
| Feed the epic end the whole EPIC's diff | the scoped input of D-5 | re-reads code a stage run already passed |
| Skip a small stage's review and its checker | skip the review only | the four-eyes pass is the checker |
| Rename every `L[1-5]` match | rename lens mentions; list each kept level in the PR body | `architecture`'s and `test-strategy`'s levels are not lenses |
| Rename lens keys in the model matrix | keep it keyed on roles (D-5) | the matrix has no lens keys |
| Deny `timeout` or `tail -f` in general | deny the three shapes, test the near misses | a false denial stops a builder |

## T-7: Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Head commit has no run yet | run list empty twice, 60 s apart | start again, three times at most, then ask |
| Head commit never gets a run (`[skip ci]`, no workflow) | still empty after that | ask; recommend `local-gates` if CI cannot run there |
| A required review is missing under `local-gates` | `reviewDecision` | refuse; the developer gets the review |
| A run is cancelled or needs approval | conclusion not in the list | nothing merges; re-run it (`gh run rerun`) or ask |
| A push lands during the wait | `--match-head-commit` refuses | start again for the new head |
| `gh` fails or loses the network | non-zero exit at that link | read the PR state; if `MERGED`, stop; else start again |
| Code changed after the pasted local result | `git diff --quiet` exits 1 | run the full gates, paste again |
| `<gate-sha>` is unknown after a rebase | `git diff` exits 128 | run the full gates on the new head |
| The last build stage was not known in advance | the EPIC stops early | run the epic-end set before the demo (spec) |
| The epic-end input is too large for one run | the reviewer names files it did not read | split that run by folder, record a `D-n` |
| Old navigator reads a file with `epic_end` | file reported invalid | ship both in one release; the PR changes both |
| A repository's workflow override still names L1 to L5 | navigator reports it invalid, with the D-14 map | the repository renames; nothing runs on old ids |
| A brief to `code-reviewer` names L1 to L5 | the agent's contract | it answers with the D-14 map and the accepted groups |
| A small stage's line count is disputed (generated code, a moved file) | the lead's count in the PR body | the checker may ask for the run; one run, recorded as a `D-n` |
| "security surface: no" is wrong | the checker tests the line against the diff | the checker flags it; the tester runs before the merge |
| The tester is not briefed on a security surface | "security surface: yes" with no tester result line | the checker flags it; the tester runs before the merge |
| The epic-end input misses a file no run read | DEC-19 record: a later defect in that file | name it in `evidence/review-cost.md`; reopen DEC-17 with the owner |
| The seed fails or is still running | no swap; old data stays | builders' selection falls back to the fast lane; the lead reads the log once |
| Queue package missing or tag gone | `uv sync` fails at scaffold | remove `test-control.mk`, `test_lanes.py` and the two pins: the standard lanes return |
| The hook itself errors | its exit | allow the command (fail open) |

## T-8: Risks

| Risk | Likelihood, impact | Handling |
|---|---|---|
| RISK-1 the lighter set misses a defect; a security flaw may sit on `develop` until the epic end | medium, high | the tester attacks every security surface at its own stage; deep review on a recorded risk; DEC-19 measure |
| RISK-10 one `design` run loses focus over three former regions | medium, medium | it reports per catalogue id; the deep review keeps `design` alone; DEC-19 shows a drop in accepted design findings |
| RISK-11 diff-driven review misses what the walk caught | medium, medium | static checks skip the mechanical entries; DEC-19 compares accepted findings per lens with #391's counts |
| RISK-12 a skipped small stage hides a defect until the epic end | low, medium | the checker still runs; the epic end reads skipped stages in full |
| RISK-13 other repositories break on the renamed ids | medium, low | BREAKING line with the map; navigator names the map in its error |
| RISK-14 the navigator's ceiling of 2 at every stage does not warn about the old two runs per stage | medium, low | accepted: an upper bound, since the navigator does not know the last stage; the DEC-19 record shows the runs |
| RISK-2 a red CI goes unseen | low, high | opt-in; a check that ran red still stops; the report says CI did not run |
| RISK-3 the hook denies a legitimate command | low, medium | exact shapes, near-miss tests, fail open |
| RISK-4 `agent-runtime` slips or differs; both edit `stage-loop.md` and `hooks.yaml` | high, medium | stage 3 last; task 3.1; D-12 |
| RISK-5 testmon misses non-Python files; a seed per tree costs minutes | medium, low | accepted (R5); the full gates catch it; stated in the template |
| RISK-6 a heavy dependency in a scaffold | low, medium | opt-in |
| RISK-7 the cap hides a real Warning | medium, low | the count of left-out Warnings; the follow-up issue; the lift |
| RISK-8 a merge spoils `evaluate-catalogue`'s comparison | low, medium | none of its four scored artefacts is edited; task 3.1 checks again |
| RISK-9 `workflow-engine` merges with a gate the note commit breaks | medium, high | O-1 |

## T-9: Reviewer runs, worked example

A LARGE EPIC of three build stages, no risk; stage 1 parses uploads (a security surface), stage 2
adds 90 lines. Today 2 + 2 + 2 = 6 reviewer runs, each walking its whole region. New: 1 + 0 + 2 =
3 (50% fewer), plus the tester on stage 1 with the security checklist. The two epic-end runs read
stage 3's own diff, stage 2's full diff (skipped) and the files listed by at least two of the three
PRs, not the whole EPIC. Five stages, none small: 6 runs against 10 (40% fewer). One MEDIUM stage:
2 against 2 over the whole diff; only the procedure and the cap save. Token savings per run are
unknown until D-15's first record.
