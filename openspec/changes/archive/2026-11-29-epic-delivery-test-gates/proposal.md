<!-- Parents: meaningfy-ws/skillery#390 and #393 (inputs/seeds/), sub-issues of #360; specs
     epic-delivery (Builders own their quality; Each check runs once, at its moment, with one owner)
     and test-strategy (One discipline, stated once). Q&A: inputs/qa.md. -->

# EPIC: Run a test only when its result is uncertain

**Golden-thread parents:** `epic-delivery` — *Builders own their quality*, *Each check runs once,
at its moment, with one owner*; `test-strategy` — *One discipline, stated once*; issues #390, #393.

## Appetite

**SMALL.** One capability, the checks of `epic-delivery`'s stage loop, changed in a few places with
the existing structure kept: the stage loop, the check ledger, the builder brief, the implementer
agent, one principle in `test-strategy` and one line in `guardrails`. One stage, one PR.

## Why

Test runs are the largest cost of an agent-delivered epic on a shared machine, and the skills
prescribe many runs whose result is already known. In rdf-persistence on 2026-11-28, task gates
waited up to 25 minutes in the machine-wide queue. One stage's four parallel builders, sharing one
worktree, each ran the whole fast lane (about 11,500 tests, 13.5 min) over the same combined code,
about 50 minutes of queue that told nobody anything new. The lead also planned a T1 re-run whose
result was certain to be green. The owner stopped both by hand, and rdf-persistence now carries
repository rules (P-0045, P-0046, P-0049) to override `epic-delivery`. Those belong here, so every
project gets them.

## Solution outline

1. **One principle, stated once** in `test-strategy`: a test run whose result is certain is not
   run; a non-test check (lint, types, architecture, docs) may be re-run, because it is cheap.
2. **The task gate is narrow by default.** It is the tests the change selects plus the non-test
   checks. Without a selection, it is the test files the task edited or added, plus the non-test
   checks. The full gates run at Challenge. A narrow check is the edited test file and lint, never
   a lane or a folder.
3. **Triggers stop re-running tests.** T1 returns the report for its missing field, and re-runs
   tests only when the log is missing or contradicts the diff in a way that changes the outcome.
   T2 runs only the tests the shared file selects. T3, the full gates after the fix pass, is unchanged.
4. **Builders that share a worktree run no test gate.** They run their narrow checks and the
   non-test checks. The lead's full gates at Challenge run the stage's tests once. A red check on
   a file outside a builder's scope is reported, not fixed, and does not block the report. A task
   whose early feedback matters gets its own worktree and a normal task gate.
5. **Verification reads the report that exists.** A builder's task-gate report is its
   verification, and the lead's evidence before a claim is the T3 or CI report on the head commit.
   Red runs are counted per test file or parametrised table; a fixer runs only the failing test ids.
6. **Gates run in the background** and are awaited by their completion notice. A queued gate's
   duration is unknown, so a foreground gate risks the tool's timeout and a rerun from zero.

Success: a replay of rdf-persistence's `test-time-cuts` stage through the new text gives one test
run of the fast lane for the stage, not four, and no T1 re-run of tests for a formatting-only fix.

## Key decisions

- **DEC-1**: The EPIC covers #390 (all items except 7) and #393. #366 (the seed at stage start and
  the builder guards) waits for #363, because projects get a `test-seed` target only from the
  template. Rejected: a conditional seed step written now.
- **DEC-2**: The principle (outline 1) is written in `test-strategy` by this EPIC; `epic-delivery`
  applies it and cites it. #365 later builds the gate ladder around it. Rejected: leaving it to
  #365, which would make this EPIC wait.
- **DEC-3**: The default task gate is the selected tests plus the non-test checks. Without a
  selection, it is the edited or added test files plus the non-test checks. A project's `AGENTS.md`
  may still name another task gate, and its gate wins. Rejected: the full gates as the default
  (one full run per task); stopping to ask when `AGENTS.md` names none.
- **DEC-4**: A narrow check is the edited test file and lint, never a lane or a folder (#390 item 4).
- **DEC-5**: T1 returns the report for the missing field or log path. Tests are re-run only when
  the log is missing or contradicts the diff in a way that changes the outcome; non-test checks may
  be re-run. Rejected: today's unconditional re-run of the task gate.
- **DEC-6**: T2 runs the tests the shared file selects, narrow and unqueued, not the task gate.
  Rejected: running nothing until the full gates.
- **DEC-7**: Builders that share a worktree run their narrow checks and the non-test checks, and
  no test gate. A red check outside a builder's scope is reported, not fixed, and does not block.
  The riskiest task named in Prepare, or a task the lead records as needing early feedback (a
  `D-n`), gets its own worktree and a normal task gate. The brief states which case applies.
  Rejected: accepting the risk with no rule; capping builders per worktree.
- **DEC-8**: Verification reads the existing report: for the builder its task-gate report, and for
  the lead the T3 or CI report on the head commit, with no new run (#390 item 3).
- **DEC-9**: Red runs are counted per test file or parametrised table, not per case; a fixer runs
  only the failing test ids, within `max_red_runs` (#390 items 5 and 6).
- **DEC-10**: A gate always runs in the background and is awaited by its completion notice, never
  in the foreground under a timeout. `guardrails` *Waiting* says it, and its subagent-dispatch text
  points to DEC-7 (#390 item 9, #393 item 5).
- **DEC-11**: T3 (the local full gates after the fix pass) stays. #390 item 7, letting CI replace
  it, becomes a follow-up issue.
- **DEC-12**: The EPIC proves itself in four ways:
  - a Gherkin scenario for the shared worktree;
  - a Gherkin scenario for a T1 or T2 with no re-run of the task gate;
  - a paper replay of the `test-time-cuts` stage, recorded in `evidence/replay.md`;
  - `make validate` green.

## Rabbit-holes

- Defining "certain" with a checklist of cases. The principle and the T1, T2 and T3 rules are the
  definition; examples illustrate them, and no list of cases is added.
- Rewriting the parallel-builders and worktree model. Only the test gate inside a shared worktree
  changes.
- Touching how a project's selection works (testmon, folder rules). That belongs to #363 and the
  project.

## No-gos

- No seed step and no builder guards for heavy lanes (#366, waiting for #363).
- No hook (#367), no template change (#363), no gate ladder beyond the one principle (#365).
- No change to T3, CI or the full gates' content (DEC-11).
- No change to how many tests are written (#389).
- No edit in rdf-persistence. Retiring its P-0045, P-0046 and P-0049 is that repository's own change
  after this release.

---

## What Changes

- `test-strategy/SKILL.md`: the principle (DEC-2), and the two re-run rows of *Before you hand over*
  ("re-run the checks whose result is now uncertain").
- `epic-delivery/references/stage-loop.md`: step 2's narrow check, task gate, shared-worktree rule,
  parallel-builders trade-off and T1/T2; step 4's fixer; the ledger rows *Narrow checks*, *Task
  gate* and *Evidence before a claim*.
- `epic-delivery/SKILL.md`: the T1 row of *Before you hand over*.
- `epic-delivery/references/team-and-briefs.md`, *Parallel builders*: the out-of-scope red check
  rule (DEC-7).
- `epic-delivery/assets/templates/builder-brief.md`: the worktree line names shared or own, the
  gate line follows DEC-3, red runs per file (DEC-9), and the fixer runs only the failing ids.
- `agents/implementer.md`: the task-gate report is the verification (DEC-8).
- `guardrails/SKILL.md`: *Waiting* for gates (DEC-10), and a pointer in subagent dispatch.
- `tests/features/epic-delivery.feature`, `tests/features/agents/implementer.feature`: the
  scenarios of DEC-12, and the T2 row of the trigger outline.
- CHANGELOG line; a follow-up issue for #390 item 7.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `epic-delivery`: the builder's checks, the triggers and the shared worktree.
- `test-strategy`: a check runs only when its result is uncertain.

## Delivered (2026-11-29)

One stage, PR #396, merged. The solution outline items 1–6 were delivered as shaped. Evidence:
- the gates: `make validate` green before and after the fix pass;
- the replay (`evidence/replay.md`): 1 test run in place of 5–6;
- the clarity gate: 9.2/10.

Differences from the shape:
- The lead edited inline and briefed no builder (D-7).
- The review's six findings, none Critical, were all fixed at the developer's choice (D-8). The fixes:
  - `test-strategy` inventory CHK-20 updated;
  - "shared" means concurrent;
  - the run-once rule lives on the card only;
  - four more scenarios.
- Not delivered, as decided: #390 item 7 (#395, DEC-11) and #366 (it waits for #363).

## Impact

Skills `epic-delivery` and `implementer` (meaningfy-building); `test-strategy` and `guardrails`
(meaningfy-core). No description changes, so no trigger probes. Behaviour change for every project
delivered with `epic-delivery`: fewer test runs per stage, and a project whose `AGENTS.md` names the
full gates as its task gate keeps them (DEC-3).
