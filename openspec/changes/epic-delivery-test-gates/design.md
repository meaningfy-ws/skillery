# PLAN (design half): Run a test only when its result is uncertain

> Derived from EPIC "Run a test only when its result is uncertain" (`proposal.md`, DEC-1 to DEC-12).

## Context

Three rules still run tests whose result is already known:
- the default task gate is the full gates (`stage-loop.md:36-37`);
- T1 and T2 re-run the task gate unconditionally (`stage-loop.md:45-50`, ledger `:176`,
  `SKILL.md:142`);
- parallel builders in one worktree each run a change-based gate over every builder's edits
  (`stage-loop.md:32-33`, `team-and-briefs.md:113`).

`test-strategy` re-runs unconditionally (`SKILL.md:141, 143`). `guardrails` *Waiting*
(`SKILL.md:98-100`) puts a command in the background only when it is longer than the timeout, but a
queued gate's length is not known in advance. The failure cases are in `inputs/seeds/`.

## Goals / Non-Goals

**Goals:** each test runs once per stage in the full gates, plus narrow runs whose result is
uncertain. The principle lives in `test-strategy` and its application in `epic-delivery`.
**Non-goals:** the proposal's no-gos.

## Decisions

The EPIC's DEC-1 to DEC-12 hold. The rule text is the spec deltas, `specs/epic-delivery/spec.md` and
`specs/test-strategy/spec.md`, and this file does not repeat it. Planning adds:

- **D-1 Placement.**
  - The principle (DEC-2): a new *When a check runs* under `test-strategy` *Rules*, cited from
    `epic-delivery` and never restated there.
  - DEC-3 to DEC-9: `stage-loop.md` (step 2, step 4, the ledger) and the builder card.
  - `team-and-briefs.md`, *Parallel builders*: only DEC-7's out-of-scope sentence.
  - `guardrails`: DEC-10 and one pointer.
- **D-2 How the brief marks the worktree.** The card's `**Worktree:**` line gains
  `(shared with <task ids> | own)`. Its `**Gate:**` line reads `<task gate>` for an own worktree and
  `narrow and non-test checks only (shared worktree)` for a shared one.
- **D-3 What T2 runs.** The project's change-based selection on the shared file alone (for example
  `make test-changed` with that file). With no selection, the test files that import the file or are
  named after it. The run is narrow and unqueued.
- **D-4 Who names "needs early feedback".** The lead, in Prepare, as a `D-n` with one line of why,
  at any appetite. The riskiest task of LARGE and up counts without a `D-n`.
- **D-5 "Shared" means concurrent.** Builders who work one after another in one worktree keep the
  normal task gate: each sees only its own change on top of committed work.
- **D-6 Order with the parallel branch.** PR #394 (`feat/learned-rules-into-skills`, session
  `agent-skills-73`) edits the same `guardrails` *Waiting* bullet, the Worktrees paragraph of
  `team-and-briefs.md` and the CHANGELOG `[Unreleased]` block. It merges first; this branch rebases
  on it before task 1.1, and DEC-10's sentence goes after theirs.

## Delivery decisions

- **D-7 The lead edits inline.** Every task is a rewording of at most about ten lines in a file the
  lead read while planning, so the lead applies the edits with Edit and briefs no builder: a brief
  would re-read the same context. The commit bodies say `lead-fixed: task <n>`.

## Attack (inline, P-0006 at SMALL)

| Counterexample | Result |
|---|---|
| Two builders in sequence in one worktree lose their gate | D-5; the spec says "in parallel" |
| Fixers in one batch share a worktree | error row 6; no change |
| An own worktree has no selection data | error row 7 |
| Text pins the old rules | only `epic-delivery.feature:206-207` and `stage-loop.md:37, 50, 176`, in tasks 1.2 and 1.6 (searched tests, tools, mods, agents, docs) |
| A parallel branch edits the same bullets | D-6 |

## Algorithm / approach

Where each piece goes (the rule text is the spec deltas):

1. `test-strategy` *When a check runs*. It says:
   - "A test run whose result you already know is not run; the next gate that runs it anyway is
     its evidence."
   - "A non-test check (lint, types, architecture, docs) may be re-run."
   
   The two *Before you hand over* rows read "re-run the checks whose result is now uncertain".
2. `stage-loop.md` step 2 holds:
   - the narrow check, the task gate and the shared-worktree rule;
   - T1 and T2, with the T1 example kept: the count is unchanged after two tests were added, so the
     outcome is in doubt and the tests re-run;
   - the parallel-builders bullet, which states the trade-off. A shared worktree gives one test run
     per stage, with failures found later. An own worktree gives a per-task gate, but needs its own
     environment and, for a change-based gate, its own selection data.
3. Step 4: the fixer runs only the failing test ids.
4. Ledger rows:
   - *Narrow checks*: the edited test file and lint.
   - *Task gate*: the shared-worktree case, which runs the non-test part only.
   - *Evidence before a claim*: the T3 or CI report on the head commit, with no new run.
5. The builder card (D-2) holds one red run per test file or parametrised table.
   `agents/implementer.md` says the task-gate report is the verification.
6. `guardrails`:
   - *Waiting*: a gate always runs in the background.
   - Subagent dispatch: a pointer to step 2.

**Worked example (the replay, DEC-12).** The `test-time-cuts` stage: four builders in one worktree,
and task 1.3 edits `tests/conftest.py` and `pytest.ini`.
- **Today:** four queued fast-lane runs (about 50 min), plus T2 re-runs.
- **New text:**
  - The card marks the worktree shared, so the four builders run lint, types and architecture only.
  - T2 runs `tests/conftest.py`'s selection once, narrow.
  - The full gates run once at Challenge.
  - Result: one fast-lane-sized run instead of four.
- **T1 case:** a formatting-only fix after a green gate with its log. No test re-runs.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Restate the principle in `epic-delivery` | cite `test-strategy`, *When a check runs* | one fact, one owner (D-1) |
| Write a list of "certain" cases | give the principle, T1 to T3 and the `stage-loop.md` examples | a list misses cases and keeps growing (Rabbit-hole 1) |
| Let a shared-worktree builder fix another's red file | report it and carry on (DEC-7) | two builders editing one file collide |
| Narrow T3 along with T1 and T2 | keep T3 (DEC-11) | it is the last local run of every test before CI |

## Error matrix

| # | Failure | Detected by | Response | Fallback |
|---|---|---|---|---|
| 1 | A result judged certain was wrong | full gates at Challenge, or CI | the fix pass; the lead attributes it by file | red CI: only that failure is fixed (step 4) |
| 2 | A shared-worktree failure has no clear owner | the full gates name the file | the lead maps the file to its task (`git log`) and briefs that fixer | a light chore, or one question to the developer |
| 3 | `AGENTS.md` names the full gates as the task gate | the card's gate line | the project's gate wins (DEC-3); shared worktree: its non-test part (DEC-7) | — |
| 4 | No selection, and no test file edited | the gate line names no tests | non-test checks only; tests at Challenge | the full gates |
| 5 | T1: the log is missing | the report lacks the path | the report goes back for the path | no log: the task gate re-runs |
| 6 | Fixers in one batch share a worktree | the fix-pass brief | each runs only its failing ids (DEC-9) | T3 |
| 7 | An own worktree has no selection data | `test-changed` reports no data | the project's fallback | the lead accepted this cost when it chose the own worktree |
| 8 | Builders work one after another in one worktree | the briefs are sequential | the normal task gate (D-5) | — |
| 9 | A gate started in the foreground times out | the tool's timeout result | restarted once in the background (DEC-10) | re-brief (T1) |

## Risks / Trade-offs

- **RISK-1** (likely, low impact): a test broken in a shared worktree is found only at Challenge.
  Mitigation: the riskiest or `D-n` task gets its own worktree (DEC-7, D-4), and the failing file
  names its task.
- **RISK-2** (possible, low impact): a result called certain was not. Accepted: the full gates and
  CI run every test before the merge.
- **RISK-3** (possible, medium impact): projects that relied on the full gates per task see fewer
  early failures. Mitigation: their `AGENTS.md` keeps them (DEC-3), and the CHANGELOG line says so.

## Open Questions

None. #390 item 7 goes to a follow-up issue (DEC-11).
