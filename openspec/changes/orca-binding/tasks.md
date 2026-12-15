> Derives from: EPIC `orca-binding` (`proposal.md`, DEC-1 to DEC-13; `design.md` D-1 to D-8). Each task: tests first, at most three files, one behaviour. `· small <n>` marks a task for bundling, `n` its estimated added lines outside tests and docs. Impact: GitNexus `impact(upstream)`, index stale, indicative: every script and test below is a new symbol and no existing indexed symbol is edited, so each task reads "new symbols only". `make validate` and `make validate-spine` stay green after every task (X-8). `<skill>` is `skills/epic-delivery`.

## 1. Stage 1: the spike, go or no-go (DEC-11, DEC-13; waits for row O-1)

- [ ] 1.1 `openspec/changes/orca-binding/evidence/spike.md`, `openspec/changes/orca-binding/design.md` (`## Delivery decisions`): on the developer's machine, in a scratch repository with a TINY gated change of two tasks, run the checks S-1 to S-8 under row `O-1` ([`design.md#d-1`](design.md#d-1), [`#d-2`](design.md#d-2)); acceptance: each S row reads verified or refuted with its command and Orca's version, and one `D-n` records go (S-1, S-2, S-3, S-6 hold) or no-go. No-go: the lead logs the re-shape (DEC-13) and stages 2 and 3 do not start. Impact: none (no code).

## 2. Stage 2: the stage under Orca (DEC-9, DEC-10)

- [ ] 2.1 `<skill>/scripts/orca/worker-spec.sh`, `tests/test_orca_worker_spec.py`: the D-3 spec and printed model, exit 1 writing nothing on a missing file or `model:`, exit 2 on usage; one example per INV-3 path ([`design.md#d-3`](design.md#d-3); INV-3) · small 30. Impact: new symbols only.
- [ ] 2.2 `<skill>/references/orca-runtime.md` (new), section "The stage under Orca": D-4 with the S-4 model form, D-6 with the S-5 result, the D-3 call; acceptance: `make lint` green and every command form appears in `evidence/spike.md` or in the Orca help named in `inputs/qa.md` F-5 to F-7 ([`design.md#d-4`](design.md#d-4), [`#d-6`](design.md#d-6)). Impact: none (docs).
- [ ] 2.3 `<skill>/SKILL.md` (*The loop of a stage*, *Unattended*), `<skill>/references/stage-loop.md` (Build): one sentence each pointing to `references/orca-runtime.md` when the session runs under Orca; no step of the loop changes; acceptance: `make lint` green, `SKILL.md` within its cap ([`design.md#d-8`](design.md#d-8); DEC-8). Impact: none (docs).
- [ ] 2.4 `tests/features/orca-runtime.feature` (new, `@manual`): scenarios "the lead ends its turn and is woken by worker_done", "a read-only worker that dirties the tree stops the stage", "an unattended question opens a gate and nothing merges" ([`design.md#d-4`](design.md#d-4), [`#d-6`](design.md#d-6); `specs/epic-delivery/spec.md`). Impact: none (feature).

## 3. Stage 3: between stages (DEC-5, DEC-6, DEC-7, DEC-12; task 3.6 waits for row O-2)

- [ ] 3.1 `<skill>/scripts/orca/next-stage.sh`, `tests/test_orca_next_stage.py`: discovery and guards of D-5 with a bare-remote git fixture and a stub `gh`; one example per INV-2 path; `git` or `gh` failing exits 2 ([`design.md#d-5`](design.md#d-5); INV-2) · small 45. Impact: new symbols only.
- [ ] 3.2 same two files: `--claim [<change>]` and `--release <change> <task>` under `flock`, the claims file of D-5 with its epoch field, a stale line dropped by `--claim`; one example per INV-1 path, the concurrent one with two processes ([`design.md#d-5`](design.md#d-5); INV-1) · small 30. Impact: new symbols only.
- [ ] 3.7 same two files: eligibility and liveness of D-9 (roadmap position, open PR, worktree state, claim age, the S-8 terminal check where S-8 held), with stub `gh`, `orca` and roadmap output; first read the roadmap command line's output and pin the call; one example per INV-2 and INV-5 path, Example 3 included ([`design.md#d-9`](design.md#d-9); INV-2, INV-5) · small 45. Impact: new symbols only.
- [ ] 3.8 same two files: `--stale-hours`, `--max-per-day` and `--max-live` of D-5; the daily and concurrent examples of INV-5 ([`design.md#d-5`](design.md#d-5); DEC-16) · small 20. Impact: new symbols only.
- [ ] 3.3 `<skill>/scripts/orca/automation.sh`, `tests/test_orca_automation.py`: prints the D-7 command (its `--max-per-day` and the prompt with the go or no-go line and the worktree reuse), argv pinned whole; a second `--repo` is a usage error; one example per INV-4 path ([`design.md#d-7`](design.md#d-7); INV-4) · small 25. Impact: new symbols only.
- [ ] 3.4 `<skill>/references/orca-runtime.md` (section "Between stages": D-5, D-7, the claim and release, and the session-end Prompt that starts with `--claim <id>`), `tests/features/orca-runtime.feature` (scenarios "a merged stage starts one lead on the next tick" and "a red base head starts nothing") ([`design.md#d-5`](design.md#d-5), [`#d-7`](design.md#d-7); `specs/orca-runtime/spec.md`). Impact: none (docs, feature).
- [ ] 3.5 `docs/environment/orca.md` (new), `CHANGELOG.md`: the D-8 page and one CHANGELOG line; its install steps start with disabling the `skillery-lead` "Next stage after merge" rule (DEC-14), then render the automation; acceptance: `make lint` green, the page names every no-go of X-9 as not bound ([`design.md#d-8`](design.md#d-8)). Impact: none (docs).
- [ ] 3.6 `openspec/changes/orca-binding/evidence/acceptance.md`: under row `O-2`, the developer runs `tests/features/orca-runtime.feature` in the scratch repository with the automation of 3.3 installed, one line per scenario (pass or fail, date, Orca and Claude Code versions) ([`design.md#d-2`](design.md#d-2); `epic-delivery` acceptance demo). Impact: none.

## Open todos (owner validation, R-0012)

- [ ] OT-1 Validate DEC-3 to DEC-13 (`proposal.md#key-decisions`), all by recommendation; a change to one is a logged re-shape.
- [ ] OT-2 Add rows `O-1` and `O-2` to `inputs/approvals.md` (models, sessions, estimate; X-7, `design.md#d-2`); without `O-1` the EPIC waits (RISK-5).
- [ ] OT-3 Decide the X-9 items: a Remote Orca Server, Codex as builder engine, outward channels, Orca Cloud event rules with a GitHub connector (`design.md#open-questions` OQ-2).
- [ ] OT-4 Validate the D-7 parameters (fifteen-minute tick, Sonnet lead) and D-4's fallback to subagents.
- [ ] OT-5 Re-audit 2.1 (builders commit) stays open: name the later EPIC that takes it (DEC-8, OQ-3).
- [x] OT-6 Settled by DEC-17: the appetite is LARGE and the roadmap row says LARGE (the owner, 2026-12-16).
- [ ] OT-8 Validate DEC-14 to DEC-16 (the bot rule as an interim bridge, the meaning of stalled, the caps) and OQ-4's values; add `Max per day` to the approvals row layout (`design.md#d-2`).
- [ ] OT-9 Before installing the automation, disable the `skillery-lead` "Next stage after merge" rule (DEC-14); step 1 of `docs/environment/orca.md` (task 3.5) says so.
- [ ] OT-10 `evidence/clarity-gate.md` predates DEC-14 to DEC-16: run the gate again on the amended PLAN before building.
- [ ] OT-7 Scenario sign-off skipped under R-0033 (`evidence/clarity-gate.md`); the acceptance demo (3.6) is the person's check.
