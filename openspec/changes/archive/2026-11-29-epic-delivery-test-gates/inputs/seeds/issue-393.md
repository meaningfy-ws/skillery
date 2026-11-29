**Kind:** change to the development method (`epic-delivery` parallel builders and the task gate, `guardrails` subagent dispatch) · **Where:** Claude Code · **Catalogue version:** meaningfy-building 3.24.0, meaningfy-core 3.24.0

## The job, in one sentence

When parallel builders share one worktree, the stage's tests run once, by the lead, instead of once per builder over the same combined code.

## What happens today

`epic-delivery` lets the lead run parallel builders "only on disjoint files", in one worktree or in separate ones (`references/stage-loop.md`, step 2: "Parallel builders only on disjoint files; otherwise one after another, or in separate worktrees"; `references/team-and-briefs.md`, *Parallel builders*). Each builder then runs the project's task gate once before it reports (`stage-loop.md` lines 36 to 37, ledger "Task gate | Once per task").

A change-based task gate (testmon, or any "tests the changed files reach" selection, such as rdf-persistence's `make test-changed`) compares the **working tree** with the base branch. In a shared worktree the working tree holds **every** builder's uncommitted edits, so:

1. Each builder's gate selects the union of all builders' changes, not its own. N builders run N near-identical selections over the same code.
2. If any one builder touches shared test infrastructure (a root `conftest.py`, `pytest.ini`, a fixture folder), the selection cannot map it and falls back to the whole fast lane, **for every builder**. N builders then run the full lane N times.
3. The N runs queue one after another on a shared machine (one machine-wide lock), so the stage waits N times the lane's duration.
4. Each builder's result also depends on the others' in-progress code: a red gate may be another builder's half-written file, which the builder cannot fix and must report as "fails only on another builder's files". That adds noise and a lead decision per report.

None of these runs adds information: the lead's full gates before the PR run every test over the finished combined code anyway.

## Why it matters (the failure case)

meaningfy-ws/rdf-persistence, change `test-time-cuts`, 2026-11-28. One stage, four parallel builders on disjoint files in one worktree, task gate `make test-changed check-quality`. Task 1.3 registered a pytest plugin in `tests/conftest.py` and an ini option in `pytest.ini`, both shared test infrastructure. From then on all four builders' gates fell back to the full fast lane: about 11,500 tests, about 13.5 minutes each on that machine (the seed of the same tests took 13 min 27 s), queued one behind another. That is about 50 minutes of queue for four runs over the same code. The lead noticed only when the developer asked "is there any opportunity to reduce the test executions without loss of quality or adding risks?". It then told the builders to stop their test gates and run only the non-test checks, leaving one `make check-all` for the stage (recorded as delivery decision D-4 in that change's `design.md`).

Two earlier symptoms in the same stage pointed at it: the lead's seed, running over the builders' half-written code, failed on two other builders' files, and one builder reported that `make lint` failed "on other builders' files, not mine".

## What to change (each: file, proposed text, why)

1. **`epic-delivery/references/stage-loop.md`, step 2 (Build), the task-gate bullet.** Add: "Builders that share a worktree run their narrow checks and the project's non-test checks only (lint, types, architecture, docs); the lead runs the stage's tests once, in the full gates at Challenge. A builder in its own worktree runs the task gate as usual." *Why:* in a shared tree the per-builder test gate measures the combined code, not the task, so it costs N runs and proves nothing the full gates do not.
2. **Same file, step 2, the parallel-builders bullet.** Add the trade-off so the lead chooses knowingly: "One shared worktree: no per-task test gate, one test run per stage, but a failure is found later and attributed by the lead. Separate worktrees: each builder's gate measures its own task, but each worktree needs its environment and, for a change-based gate, its own selection data (a seed)." *Why:* today the skill presents the two as equivalent; their test cost is not.
3. **`epic-delivery/references/team-and-briefs.md`, *Parallel builders*.** Add to the brief: "In a shared worktree a red check on a file outside your scope is reported, not fixed, and does not block your report." *Why:* removes the per-report lead decision of point 4 above.
4. **Ledger row "Task gate".** Change "Once per task, before the report" to "Once per task, before the report; builders sharing a worktree run its non-test part only (step 2)."
5. **`guardrails`, subagent dispatch, where parallel builders are described.** One line pointing to the rule above, so a lead dispatching outside `epic-delivery` meets it too.

## Risk

Low. Every test still runs once before the PR, over the final combined code, which is the only state that ships. What changes: a test failure caused by one task is found at the lead's full gates instead of in the builder's report, so the lead attributes it (by file) and the one fix pass handles it. For a stage where early feedback matters (a risky task), the lead gives that builder its own worktree.

## What exists today

Related, not covering it: #390 (run a test only when its result is uncertain: narrow task gate, no T1/T2 test re-runs), #360 and #365 (machine-wide queue, gate ladder per role), #366 (seed at stage start, builder guards). None of them addresses the shared-worktree union. T2 in `stage-loop.md` ("parallel builders touched a shared file. The lead re-runs the task gate") adds a further run in exactly this situation; #390 proposes dropping that.

## Who is the second user?

Every project delivered with `epic-delivery` whose lead runs parallel builders in one worktree with a change-based task gate; in Meaningfy that is every project set up with `project-setup`'s testmon `test-changed` template (#363).

## Which hat (bundle)?

meaningfy-building (`epic-delivery`), with one pointer in meaningfy-core (`guardrails`).

