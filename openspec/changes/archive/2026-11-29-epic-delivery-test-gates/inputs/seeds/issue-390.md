**Kind:** change to the development method (`epic-delivery` stage loop and check ledger, `test-strategy`, `guardrails`, `implementer` agent) · **Where:** Claude Code · **Catalogue version:** meaningfy-building 3.24.0, meaningfy-core 3.24.0

## The job, in one sentence

The lead and the builders run a test only when its result is genuinely uncertain, and rely on the full gates before the PR for everything else; non-test checks (lint, types, architecture, docs) stay cheap to re-run.

## Why

Test runs are the dominant cost of an agent-delivered epic on a shared machine. In rdf-persistence on 2026-11-28 (six worktrees, one machine-wide queue): task gates waited up to 25 minutes in the queue; many were killed at the 600 s Bash timeout and started again from zero; narrow checks over whole folders on one process took 546 to 601 s each; every worktree's seed held the queue for about 8 minutes (evidence: `openspec/changes/test-time-cuts/inputs/seed.md` in meaningfy-ws/rdf-persistence).

Much of that is runs whose result everyone already expects. The skills prescribe them anyway: a full-gates run per task by default, a re-run of the task gate on every T1 or T2 trigger, the full gates twice per stage plus CI, and `verification-before-completion` asking for fresh evidence that tempts a further run. The owner of rdf-persistence corrected this in session:

> "not sure it is wise to re-run the gate (unless it is something else than make test-xxx), you will run a gate closer to the end of the epic implementation. minimise running tests because they are costly, so run them only when you are not sure of the results, but often you know the results will likely run green so then skip the test ... unless you really need it"

and it became repository rule `docs/rules/P-0049` (with `P-0045`, gates run in the background, and `P-0046`, a narrow check is the edited test file). It overrides `epic-delivery`'s T1 and T2 there; skillery should carry it so it holds everywhere.

## The failure case

In the same session the lead, following `stage-loop.md` T1/T2, planned to re-run a builder's task gate (about 11,500 tests through the queue) because the builder had made a one-space formatting fix after starting its gate. The result was certain to be green; the full gates before the PR would catch anything. The owner stopped it.

## What to change (each: file, current text, proposed text)

1. **Narrow task gate by default** (largest saving). `epic-delivery/references/stage-loop.md` lines 36 to 37: "runs the project's task gate once … the full gates by default" → "The task gate is, by default, the tests the change selects (by recorded execution or by folder) plus the non-test checks; the full gates run only at Challenge." *Why:* one whole-suite run per task; with five tasks that is five full runs before the stage's own full gates. rdf-persistence already narrowed it locally (`make test-changed check-quality`).
2. **T1 and T2 without a test re-run.** `stage-loop.md` lines 45 to 50, ledger line 176, `epic-delivery/SKILL.md` line 142: "The lead re-runs the task gate" → T1: "return the report for the missing field or log path; re-run tests only if the log is missing or contradicts the diff in a way that changes the outcome; non-test checks may be re-run." T2: "run the tests of the shared file only, or leave it to the full gates." Add the principle: "a test run whose result is certain is not run."
3. **Verification uses the existing report.** Ledger line 183 ("Evidence before a claim (`verification-before-completion`)"): add "the evidence is the T3 or CI report on the head commit; no new run." `agents/implementer.md` lines 29 to 31 (names `verification-before-completion` for the builder): add "the task-gate report is the verification; no second run."
4. **Narrow check, defined.** Ledger line 175 and `stage-loop.md` line 35 ("the narrow checks its edit touches"): → "the edited test file and lint; never a lane or a folder." *Why:* "touches" is read as "the folder", which ran 546 to 601 s per check.
5. **Red runs per file, not per case.** `epic-delivery/assets/templates/builder-brief.md` line 5 (test-first): add "one red run per test file or parametrised table, not per case." *Why:* superpowers TDD asks for a red run per test; that multiplies small queued runs.
6. **Fixer runs only the failing ids.** `stage-loop.md` line 93, `builder-brief.md` line 19 (`max_red_runs`): keep the bound; add "only the failing test ids."
7. **After the fix pass.** `stage-loop.md` line 94, ledger line 178 ("then the full gates once (T3) and CI"): consider "the selected tests and the non-test checks locally; CI on the head commit is the full run", only where CI runs every lane. Risk medium; listed last for that reason.
8. **The general loop.** `test-strategy/SKILL.md` lines 141 and 143 ("restate them, then re-run the checks"; "run the check again"): → "re-run the checks whose result is now uncertain."
9. **Background gates.** `guardrails` (tools / session hygiene): "run a gate in the background and wait for its completion notice; never in the foreground with a timeout" (repository rule P-0045). *Why:* the 600 s Bash timeout kills a long gate and the whole run is repeated.

## Where the principle belongs

The principle ("run a check only when its result is uncertain; non-test checks may be re-run") in `test-strategy`, which owns which check answers which question; its application (triggers, ledger, who runs what) in `epic-delivery`. Once released, rdf-persistence retires P-0049 and its override of T1/T2.

## What exists today

`epic-delivery` already limits the lead to re-running a gate only on a trigger, and the fixer to `max_red_runs`; but each trigger re-runs tests unconditionally, and the default task gate is the full gates. Related open issues: #360, #365 (gate ladder per role), #366.

## Who is the second user?

Every project delivered with `epic-delivery`, and any project with more than one agent session per machine.

## Which hat (bundle)?

meaningfy-building (`epic-delivery`, `implementer`) and meaningfy-core (`test-strategy`, `guardrails`).

