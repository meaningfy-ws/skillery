# PLAN tables: delivery-economy

Reference tables of [`design.md`](design.md), part of the PLAN. The decisions are in `design.md`;
this file holds only their rows.

## T-1: Files per stage

| Stage | Files |
|---|---|
| 1 | `skills/epic-delivery/scripts/merge-ready.sh` (new); `skills/epic-delivery/SKILL.md` (*Authority*, Quick Start, *Before you hand over*); `references/stage-loop.md` (Prepare, T3, step 6, check ledger); `agents/team-lead.md` (*Refuses*: the merge condition); `tests/features/agents/team-lead.feature` (the two merge rows); `skills/test-strategy/references/software.md` (the Full gates row); `tests/test_merge_ready.py` (new) |
| 2 | `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` (`reviews`, the `apply` criteria); `mods/navigator/types.d.ts`, `lib/workflow.ts`, `lib/dispatch.ts`; `skills/epic-delivery/SKILL.md` (*Review sets*); `references/stage-loop.md` (floor, one fix pass, the LARGE example); `references/team-and-briefs.md`; `skills/meaningfy-code-review/SKILL.md`; `agents/code-reviewer.md`; `README.md`; `docs/development/workflows.md`; `docs/environment/navigator.md`; `tests/trigger_probes.yaml` |
| 3 | `mods/no-poll-loops/no-poll-loops.mjs`; `hooks.yaml`; `agent-runtime`'s enforcement data (path known after it merges); `skills/epic-delivery/references/stage-loop.md` (Prepare, T1), `assets/templates/builder-brief.md`; `skills/test-strategy/references/software.md`; `skills/project-setup/` (`scripts/scaffold.sh`, `assets/templates/root/Makefile.tmpl`, `pyproject.toml.tmpl`, `dot-gitignore`, new `assets/templates/test-queue/`, `references/testing-setup.md`) |

Every stage also: `CHANGELOG.md`, `make bundles`, `make skill-inventory`. Lines of `stage-loop.md`
about the navigator belong to `workflow-engine` and are not edited.

## T-2: Tests written, moved or rewritten

| Test | Lane that runs it | What it proves after the change |
|---|---|---|
| `tests/test_merge_ready.py` (new) | `make test`, CI | the script and the two commands of `stage-loop.md` with a stub `gh`: the 20 cases of [`inputs/merge-ready.trial.py`](inputs/merge-ready.trial.py), among them a skipped run, a queued run that fails, no run, a late push, a changed file seen from a subfolder, a job with no steps, a red check, a missing review and a failing `gh` |
| `mods/navigator/lib/workflow.test.ts` (review sets as data) | `make mods`, CI | the new sets; `epic_end` accepted, a malformed one reported |
| `mods/navigator/lib/dispatch.test.ts`, `lean.test.ts` (quota, over-spawn) | `make mods`, CI | ceiling 3 from MEDIUM, 4 on a risk from LARGE, 1 at SMALL; the `small_stage` cases move to a fixture |
| `mods/navigator/lib/epic-delivery-adversarial.test.ts` (set counts) | `make mods`, CI | same cases on the new counts |
| `tests/features/agents/team-lead.feature` | feature lint in `make validate` | the lead merges under `merge-on: local-gates` and refuses on a red check |
| `tests/features/agents/code-reviewer.feature` | feature lint in `make validate` | accepted groups, refusal text, four-run deep review, the cap |
| `tests/features/epic-delivery.feature` (*Challenge and check scale…*) | feature lint in `make validate` | the rows of T-5; the stale five-lens MEDIUM row goes |
| `tests/trigger_probes.yaml` (the two review probes) | `make test`, CI | same triggers, new wording |
| `mods/no-poll-loops/no-poll-loops.test.mjs` | `make mods`, CI | the three denied shapes with every `grep` spelling of D-9, and their near misses; every present case stays |
| `tests/test_project_setup_templates.py` | `make test`, CI | a scaffold without the flag keeps its lanes; with it, `make -n` shows the queue, and plain pytest under `CI=1` |
| `tests/test_test_strategy.py` | `make test`, CI | unchanged |
| `tests/test_session_retrospective.py` | `make test`, CI | unchanged: `lens=L1+L2` stays a legal old line |

No test is removed without a replacement in this table.

## T-3: Proof of the eight scenarios (DEC-13)

All files are in `tests/features/`.

| No. | Feature file | How it is proven | Task |
|---|---|---|---|
| 1 | `test-queue-for-parallel-sessions.feature` | by hand, two opted-in scaffolds on one machine; counts and log lines in `evidence/acceptance.md` | 3.8 |
| 2 | `wait-hook.feature` | `no-poll-loops.test.mjs` | 3.2 |
| 3 | `builder-heavy-lanes.feature` | tests of the enforcement data; its `@manual` scenario by hand | 3.3, 3.8 |
| 4 | `review-sets.feature` | navigator tests for the sets; the reviewer's answer by hand | 2.2, 2.8 |
| 5 | `review-report-cap.feature` | by hand, one review of a diff with planted findings | 2.8 |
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

Evidence, 2026-12-12: the 20 stub cases pass (`python3 inputs/merge-ready.trial.py`); the `ci` form of
the script, read-only, prints the head commit of the merged PR #439. No real merge was made.

## T-5: The review sets

`reviews` in `epic-delivery.workflow.json` (D-5). `ux`, `check`, `checker` and `tester` do not change.
`challenge` says these sets in words, with the security-surface condition on L1 and what the deep
review is.

| Appetite | `reviewers`, `lenses` | `epic_end` | `risk_reviewers` |
|---|---|---|---|
| TINY, SMALL | 1, `["L2","L3"]` (unchanged) | none | none |
| MEDIUM | 1, `["L2","L3"]` | `[["L2"],["L3","L4","L5"],["L1"]]` | none |
| LARGE, VERY LARGE, HUGE | 1, `["L2","L3"]` | the same | 4 |
