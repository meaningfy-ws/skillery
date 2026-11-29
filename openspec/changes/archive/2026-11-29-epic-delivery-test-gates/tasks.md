# PLAN (tasks half): Run a test only when its result is uncertain

> Derived from EPIC "Run a test only when its result is uncertain" (`proposal.md`)

Before 1.1: rebase on `develop` after session `agent-skills-73`'s wording PR merges (design.md#d-6).

## 1. Stage 1 — one PR

- [x] 1.1 `test-strategy/SKILL.md`: the new *When a check runs* subsection and the two *Before you hand over* rows (DEC-2; design.md#d-1, design.md#algorithm--approach item 1). Acceptance: a search for "already know" over `skills/` finds the principle only in `test-strategy`; `epic-delivery` cites it by section.
- [x] 1.2 `epic-delivery/references/stage-loop.md` (DEC-3 to DEC-9; design.md#d-3, design.md#d-4, design.md#d-5, design.md#algorithm--approach items 2 to 4). Depends on 1.1.
  - Step 2: the narrow check, the task gate, the shared-worktree rule, the parallel-builders trade-off, T1 and T2.
  - Step 4: the fixer.
  - The three ledger rows.
  
  Acceptance: step 2 no longer says "the full gates by default", T1 and T2 no longer say "re-runs the task gate", and the ledger's *Task gate* row names the shared-worktree case.
- [x] 1.3 `epic-delivery/SKILL.md` and `references/team-and-briefs.md` (DEC-5, DEC-7; design.md#d-1). Depends on 1.2.
  - `SKILL.md`, the T1 row of *Before you hand over*: "Return the report for the field; re-run tests only if the outcome is in doubt".
  - `team-and-briefs.md`, *Parallel builders*: one sentence on the out-of-scope red check.
  
  Acceptance: neither file restates the principle.
- [x] 1.4 `assets/templates/builder-brief.md` and `agents/implementer.md` (DEC-8, DEC-9; design.md#d-2). Depends on 1.2.
  - The card: `**Worktree:**` gains `(shared with <task ids> | own)`, `**Gate:**` gains the shared-worktree form, *Goal* gains one red run per test file, and *Fixer only* runs only the failing ids.
  - `agents/implementer.md`: the report is the verification.
  
  Acceptance: each new line of the card points to `stage-loop.md` rather than restating it, and `make lint` passes.
- [x] 1.5 `guardrails/SKILL.md` (DEC-10; design.md#d-6, design.md#algorithm--approach item 6). Independent of 1.1 to 1.4.
  - *Waiting*: one sentence after `agent-skills-73`'s.
  - Subagent dispatch: a pointer to `epic-delivery` step 2.
  
  Acceptance: *Waiting* says that a gate always runs in the background, and `make lint` passes.
- [x] 1.6 Gherkin (DEC-12; design.md#algorithm--approach worked example). Depends on 1.2 to 1.4. The developer signs these off at the gate, through `specs/epic-delivery/spec.md`.
  - `tests/features/epic-delivery.feature`, the trigger outline:
    - row 207 becomes "a parallel builder touched the same file | runs only the tests that file selects and names T2";
    - a new row "a formatting-only fix after a green gate with its log | re-runs no test and commits".
  - The same file, a new scenario "Builders in a shared worktree run no test gate".
  - `tests/features/agents/implementer.feature`, a new scenario "A builder in a shared worktree reports, not fixes, another builder's red file".
  
  Acceptance: `make lint`'s feature-shape check passes.
- [x] 1.7 `evidence/replay.md`: the paper replay of `test-time-cuts` through the merged text (design.md#algorithm--approach worked example). Depends on 1.2 to 1.5. Acceptance: it counts one fast-lane-sized test run for the stage (four today), and no T1 test re-run for the formatting-only fix.
- [x] 1.8 Close-out (DEC-11). Depends on all.
  - A CHANGELOG `[Unreleased]` line for the installer: fewer test runs, and `AGENTS.md` can keep the full gates.
  - The follow-up issue for #390 item 7.
  - `make skill-inventory`, `make bundles`, `make validate` and `make validate-spine`.
  
  Acceptance: all are green, and the issue is linked in the PR body.

No test moves or is deleted. Row 207 changes in place and is still checked by `make validate`'s
feature-shape lint.

## Roadmap

- [x] 1.1 · [x] 1.5 → [x] 1.2 → [x] 1.3 · [x] 1.4 → [x] 1.6 · [x] 1.7 → [x] 1.8 (follow-up: #395)

## Verification

`make validate` and `make validate-spine` green; `evidence/replay.md` per 1.7's acceptance.

## Close

Accept (SMALL: the demo may be skipped, recorded in `evidence/acceptance.md`), then archive per
`spec-stewardship`. The PR body closes #390 and #393.
