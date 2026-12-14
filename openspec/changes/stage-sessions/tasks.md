> Derives from: EPIC `stage-sessions` (`proposal.md`). Each task: tests first, at most three files (generated files aside), one behaviour. `· small` marks a task for bundling (D-9). Impact: `offer` LOW, `thresholdsFrom` LOW (GitNexus, index 285 commits behind, indicative); no other task edits a code symbol.

## 1. Stage 1: session span, lead, gates (DEC-1, 2, 3, 4, 11, 12)

- [x] 1.1 `skills/epic-delivery/scripts/quiet-gate.sh`, `tests/test_quiet_gate.py`, `.gitignore`: verdict line plus at most 20 failure lines (keyword match, else the last 20 lines, `grep -a`), log to `.gates/`, exit mirrors, timeout, `+dirty` sha, stdout plus stderr within 25 lines (`design.md#d-1`, INV-2, INV-4)
- [x] 1.2 `skills/epic-delivery/scripts/merge-ready.sh` and `tests/test_merge_ready.py`: `local-gates` prints `ci:` state and no longer refuses on a failed check; file guard and review check stay; a missing, malformed, `+dirty` or rebased-away gate commit and a bad `<id>` are named refusals (`design.md#d-2`, INV-1, INV-2)
- [x] 1.3 `mods/quiet-tools/quiet-tools.mjs` and its test: warn when a command string is a gate or test run without `quiet-gate.sh` or a redirect (it cannot see inside a Makefile target; projects expose `make validate-quiet`) (`design.md#d-1`)
- [x] 1.4 `skills/guardrails/assets/session-thresholds.json`, `mods/navigator/lib/hygiene.ts`, `hygiene.test.ts`: `fresh_offer_at`; fresh at a `pr-merged` with an open unticked task and at a `phase-left` with a clean tree, no token floor; one offer per boundary (`design.md#d-3`)
- [x] 1.5 `skills/guardrails/SKILL.md` §6: a stage merge is a task boundary, fresh not compact (`design.md#d-4`) · small 15
- [x] 1.6 `skills/guardrails/SKILL.md` §5: a tool call returns a verdict line and the failures, the full output goes to a log (`design.md#d-1`) · small 10
- [x] 1.7 `skills/epic-delivery/SKILL.md` *Sessions* and `assets/templates/handover.md`: a stage merge ends the session and the turn (`design.md#d-4`)
- [x] 1.8 `skills/epic-delivery/SKILL.md` *The team*: the lead reads reports, `diff --stat` and the verdict line only (`design.md#d-6`) · small 10
- [x] 1.9 `skills/epic-delivery/SKILL.md` *Authority* and Prepare: default `merge-on: local-gates`, CI advisory, BREAKING note (`design.md#d-2`) · small 15
- [x] 1.10 `skills/epic-delivery/references/stage-loop.md` Merge: end the session, one-line fresh-session advice, CI state in the PR body, follow-up on red (`design.md#d-4`)
- [x] 1.11 `skills/epic-delivery/references/stage-loop.md` Challenge and Decide-and-fix: full gates once through `quiet-gate.sh`, again only if the fix changed code, no lead chores (`design.md#d-6`)
- [x] 1.12 `skills/epic-delivery/references/team-and-briefs.md`: builder card calls `quiet-gate.sh`, report holds the verdict line (`design.md#d-1`) · small 10
- [x] 1.13 `.github/workflows/validate.yml` and `tests/test_nightly_workflow.py`: nightly schedule, `needs`, job-level `issues: write`, open-issue search with a label (`design.md#d-5`)
- [x] 1.14 `tests/test_handover.py`: the hand-over fixture holds five headings, `Next` names a task, `Prompt` names the change, each `D-n` exists in `design.md` (`design.md#d-4`, INV-3)
- [x] 1.15 `tests/features/merge-policy.feature` and `tests/features/epic-delivery.feature`: scenarios of the stage-1 requirements only (scenarios tagged stage 2 or 3 wait) (`design.md#d-2`)
- [x] 1.16 project-setup's `.gitignore` template gains `.gates/`; `make bundles`, `make skill-inventory` (`design.md#d-1`)
- [x] 1.17 `CHANGELOG.md` line for the installer and a Quick Start worked example in `docs/` (`design.md#d-4`)

## 2. Stage 2: fewer fresh contexts (DEC-5, 6, 8, 9, 13)

- [x] 2.1 `skills/epic-planning/SKILL.md` step 6: paste each task's impact lines into `tasks.md` (`design.md#d-6`) · small 10
- [x] 2.2 `skills/epic-planning/SKILL.md` step 6: mark small tasks `· small <n>` with the estimated added lines (`design.md#d-9`) · small 10
- [x] 2.3 `skills/epic-planning/SKILL.md` step 6: two adjacent stages merge only when their combined lines stay within the small-stage limit and neither holds the riskiest task (`design.md#d-10`) · small 10
- [x] 2.4 `skills/epic-delivery/references/stage-loop.md` Prepare and `AGENTS.md` GitNexus block: no `impact` at stage start or before the commit (`design.md#d-6`)
- [x] 2.5 `skills/epic-delivery/references/stage-loop.md` Build and `references/team-and-briefs.md`: bundled builder for a task list (`design.md#d-9`)
- [x] 2.6 `skills/meaningfy-code-review/` correctness lens: traceability to briefs, decisions and scenarios (`design.md#d-8`)
- [x] 2.7 `skills/stage-check/SKILL.md`: the verifier's narrow procedure over the fix diff and accepted findings (`design.md#d-7`)
- [x] 2.8 `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` and `mods/navigator/lib/epic-delivery-workflow.test.ts`: the check entry names the verifier from MEDIUM; the workflow role `checker` and the result line stay (`design.md#d-7`)
- [x] 2.9 `skills/epic-delivery/references/stage-loop.md` Check and the check ledger: the verifier after the fix pass, one result line (`design.md#d-7`)
- [x] 2.10 `skills/epic-delivery/references/team-and-briefs.md` tester brief: name or write the proving test per invariant (`design.md#d-11`)
- [x] 2.11 `skills/epic-delivery/references/stage-loop.md`: remove the post-hoc test sort (`design.md#d-11`) · small 10
- [x] 2.12 `tests/features/epic-delivery.feature`: scenarios of the stage-2 deltas (`design.md#d-9`)
- [x] 2.13 `make bundles`, `make skill-inventory`, `CHANGELOG.md` line (`design.md#d-9`)
- [ ] 2.14 (deferred, D-27) `epic-delivery.workflow.json` and `mods/navigator/lib/epic-delivery-workflow.test.ts`: the three identical LARGE-and-up review entries collapsed into one (`design.md#d-7`); runs before 2.13
## 3. Stage 3: lean, named agents (DEC-7, 10)

- [x] 3.1 `skills/guardrails/assets/role-inventory.json`, `bundles.yaml`, `tests/features/role-inventory.feature`: rows `attacker`, `gate-reader`, `verifier` (`design.md#d-12`)
- [x] 3.2 `agents/plan-attacker.md` and `tests/features/agents/plan-attacker.feature` (`design.md#d-12`)
- [x] 3.3 `agents/gate-runner.md` and `tests/features/agents/gate-runner.feature` (`design.md#d-12`)
- [x] 3.4 `agents/checker.md` renamed `agents/verifier.md`, its feature renamed, `bundles.yaml` (`design.md#d-12`)
- [x] 3.5 `epic-delivery.workflow.json` (`roles.checker.describe` also matches `verifier`, `matrix.checker` is `verifier`), `mods/navigator/lib/epic-delivery-workflow.test.ts`, `dispatch.test.ts`: a verifier spawn counts as the check, no TypeScript change (`design.md#d-7`, RISK-6)
- [x] 3.6 `skills/epic-planning/SKILL.md` steps 7–8 dispatch `plan-attacker` and `gate-runner` (`design.md#d-12`) · small 15
- [x] 3.7 `skills/epic-delivery/references/stage-loop.md` and `team-and-briefs.md`: dispatch `verifier` and `gate-runner` by name (`design.md#d-12`)
- [x] 3.8 `agents/team-lead.md` and its feature: goal one stage merged, loads `epic-delivery` only, tools per the audit (`design.md#d-13`)
- [x] 3.9 `agents/epic-planner.md` and its feature: shaping and planning as two sessions (`design.md#d-13`)
- [x] 3.10 `agents/implementer.md` and its feature: takes a task list, tools per the audit (`design.md#d-13`)
- [x] 3.11 `agents/code-reviewer.md` and its feature: tools per the audit (`design.md#d-13`)
- [x] 3.12 `make bundles`, `make skill-inventory`, `CHANGELOG.md` line, archive (`design.md#d-12`)

## Open todos

- [x] OQ-1 DEC-11's verbose-output check lives in `quiet-tools`; the navigator part is dropped (owner took the recommendation) (`design.md#d-1`)
- [ ] OQ-2 One week after stage 1 merges, re-run `token_anatomy.py` and compare with 43 % (owner) (`design.md#d-4`)
- [ ] OQ-3 Allow the owner's `--admin` merge in branch protection on repositories that adopt local gates (owner) (`design.md#d-2`)

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 1.5 · 1.6 · 1.7 · 1.8 · 1.9 · 1.10 · 1.11 · 1.12 · 1.13 · 1.14 · 1.15 · 1.16 · 1.17 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6 · 2.7 · 2.8 · 2.14 · 2.9 · 2.10 · 2.11 · 2.12 · 2.13 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 3.8 · 3.9 · 3.10 · 3.11 · 3.12

## Verification

`make validate` green on each stage's head commit (local gates), `openspec validate stage-sessions --strict`, the clarity gate at 9/10, and the success measure re-run one week after stage 1.
