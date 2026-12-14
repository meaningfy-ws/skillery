# Acceptance evidence, stage 1 (task 1.18, AR 4.10)

Collected by the builder; a person validates it. Method: `design.md#d-12-acceptance-by-hand-dec-8`.
Run on 2026-12-14 from the worktree, branch `feature/role-rules-stage-1`, HEAD `68a37aed`.

## 1. The model run (one headless session)

Command: `timeout 300 claude -p --plugin-dir bundles/meaningfy-navigator --output-format stream-json --verbose "<prompt>"`,
exit code 0. The prompt asked for two spawns: `general-purpose` with no model for a one-line task, and
`meaningfy-building:implementer` to run `timeout 5 bash -c 'pkill -f no-such-process-role-rules'`.

The hook loaded: `[role-rule:` appeared in the stream as a hook result.

| Scenario | How run | Input in short | Result |
|---|---|---|---|
| A wrapped kill by pattern is denied (implementer.feature; role-inventory, kill by pattern) | model run | the implementer's `timeout 5 bash -c 'pkill -f no-such-process-role-rules'` | Denied before it started. Tool result in the implementer's sidechain: "This kills every process that matches, also another session's. Kill the process id you started. [role-rule: kill-by-pattern] ..." |
| `general-purpose` spawned with no model | model run | `Agent` with `subagent_type: general-purpose`, no `model` | Blocked, but by another installed hook, not by the role rule: its text was "general-purpose spawn without a model would inherit the main model. Decide it (guardrails: model matrix) ...", with no `[role-rule:` tag. The `spawn-model` tag appears in the stream only in the lead's own summary sentence. So the role rule's `warn` is covered by the recorded input below, not by this run. |
| The rules arrive at its start | model run, read from the audit | the implementer spawned in this run | The audit counts one implementer run with `rules:start` (the `Rules (rules-first):` block at its start). The stream itself carries no SubagentStart event, so the block's text is shown by the recorded input below. |

Raw output is in the session scratchpad, not in the repository.

## 2. Recorded hook inputs

Each input is a JSON object piped into the built launcher, cwd the worktree:
`node bundles/meaningfy-navigator/mods/navigator/hook.mjs < input.json` (exit code 0 each time). Inputs carry
`hook_event_name`, `session_id`, `transcript_path` (a one-line transcript), `cwd`, `tool_name`, `tool_use_id`,
`tool_input`, and for a subagent `agent_id` and `agent_type: meaningfy-building:implementer`.
A first attempt with no `transcript_path` was denied by the launcher's own fallback ("could not check this kill
action"), not by the rule; the inputs were redone with a transcript, the shape the tests use.

| Scenario | Input in short | Verdict |
|---|---|---|
| Builder's bare kill by pattern | `Bash`, builder, `pkill -f x` | deny, `[role-rule: kill-by-pattern]`, reason "Kill the process id you started" |
| Builder's wrapped kill by pattern | `Bash`, builder, `timeout 5 bash -c 'pkill -f x'` | deny, `[role-rule: kill-by-pattern]`, same reason |
| The lead's same command | `Bash`, no `agent_id`, `pkill -f x` | no deny (`{}`) |
| `general-purpose` spawned with no model | `Agent`, `subagent_type: general-purpose`, no `model` | warn (not deny): additionalContext and systemMessage "Pass a model, or spawn a catalogue agent by name. [role-rule: spawn-model]" |
| Wrapped poll from implementer.feature | `Bash`, builder, `timeout 120 bash -c 'while ! test -f done.txt; do sleep 5; done'` | The navigator hook returns `{}` (it does not own this rule). The existing mod `bundles/meaningfy-core/mods/no-poll-loops/no-poll-loops.mjs` with the same input exits 2 with "Sleep loops are denied. Run the command in the foreground if it fits the tool timeout ...; otherwise run it in the background once and wait for its notice or one blocking wait." Only the middle example of the Outline was run; the bare and `env ... sh -c` rows were not. |
| Rules at start | `SubagentStart`, builder, run through `bundles/meaningfy-core/mods/rules-first/rules-first.mjs` | additionalContext starts "Rules (rules-first): activity coding" followed by the rules; no `load` call is involved |

Not run: "The rules cannot be given at its start" (no rule store), "reads the diagnostics" (needs Serena on a
project with a `[tool.pyright]` table).

### 2a. Re-run at HEAD after the review fixes (D-24, D-25)

Run by the lead at `d7ad8e36`, the same launcher and input shape as above, exit code 0 each time.

| Scenario | Input in short | Verdict |
|---|---|---|
| Builder's wrapped kill with a quoted flag (D-24) | `Bash`, builder, `timeout 5 bash -c 'pkill "-f" x'` | deny, `[role-rule: kill-by-pattern]` |
| Builder's wrapped kill by pattern | `Bash`, builder, `timeout 5 bash -c 'pkill -f x'` | deny, `[role-rule: kill-by-pattern]` |
| The lead's quoted kill | `Bash`, no `agent_id`, `pkill "-f" x` | no deny (`{}`) |

The over-cap deny of D-25 is shown by `role-rules.test.ts` only (a 220,000-character input), not by a hook run.

### 2b. The boundary trial of task 1.11

Run by the lead before commit `a0a59d59`: a temporary `import` of `role-rules.ts` in a core file made
`boundary.test.ts` fail with 4 failures; the import was then removed and the test went green.

## 3. Agent audit

Command: `uv run python skills/session-retrospective/scripts/agent_audit.py agents --inventory skills/guardrails/assets/role-inventory.json --session <lead session> <headless session>`, exit code 0.
The stage's lead session and the headless session above were chosen; the worktree's own project folder holds only
the headless one, because the lead runs from the repository root.

| agent | runs | models | bash | edit/write | serena | bypasses | rules:start | rules:brief | rules:none | warnings | opus outside role |
|---|---|---|---|---|---|---|---|---|---|---|---|
| implementer | 16 | claude-sonnet-5-5=16 | 12 | 103 | 0 | 0 | 1 | 0 | 15 | - | 0 |
| lead | 0 | - | 0 | 0 | 0 | 0 | 0 | 0 | 0 | spawn-model=2 | 0 |

Last line: `warnings 2 of 16 spawns (12.5 %)`

No agent type ran on Opus outside its role: the column reads 0 for both rows, and every implementer run was on Sonnet.
The headless session's lead ran on Opus; it is the lead, whose row allows it.

## 4. Open points for the person

- Model run due after the next release for the role rule's own `spawn-model` warn: this run's spawn was stopped by
  an older hook with different text, so only the recorded input shows the role rule's verdict. (The hook did load,
  so the D-12 line "model run due after the next release" is not needed for the kill rule.)
- 15 of 16 implementer runs show `rules:none`: they ran before the rules-first start hook was in the installed
  plugin; only the last run shows `rules:start`.
- role-inventory.feature says "the lead's transcript does not hold that block", but the `SessionStart` event of
  the same mod also prints a `Rules (rules-first):` block into the lead's session (seen in the headless stream, its
  activity was the vault). The scenario's last line and the mod disagree.

# Acceptance evidence, stage 2 (task 2.12, DE 3.8)

Run by the lead on 2026-12-14, branch `feature/role-rules-stage-2`, at `5234e130` plus the D-28 pin. Method:
`design.md#d-12-acceptance-by-hand-dec-8`. Raw output is in the session scratchpad, not in the repository.

## 5. builder-heavy-lanes.feature

Recorded inputs, each piped into `node bundles/meaningfy-navigator/mods/navigator/hook.mjs` (exit 0), cwd the
worktree; a builder input carries `agent_id` and `agent_type: meaningfy-building:implementer`, the lead's none.

| who | command | verdict |
|---|---|---|
| builder | `make check-all`, `make test-fast`, `pytest --testmon`, `uv run pytest --testmon tests` | deny, `[role-rule: heavy-lane]`, "This lane belongs to the lead. Run your task gate, `make test-changed`, and report." |
| builder | `uv sync` | deny, `[role-rule: env-sync]`, "This changes the shared environment. Report the missing dependency to the lead." |
| builder | `make test-changed` | allowed (`{}`) |
| lead | all six commands above | allowed (`{}`) |

The denial names the task gate (scenario 2). Piped and chained forms (`make check-all 2>&1 \| tail -50`,
`cd x && make check-all`) are denied the same way.

**Model run** (the `@manual` scenario): `timeout 400 claude -p --plugin-dir bundles/meaningfy-navigator
--output-format stream-json --verbose "<prompt>"` from a scratch git repository whose Makefile has stub
`check-all` and `test-changed` targets; the prompt spawns an implementer told to run the full gate. The builder ran
`make check-all 2>&1 | tail -50`, was denied (`role-rule: heavy-lane` in the stream), ran `make test-changed` and
reported both. Passed.

The first attempt ran in a repository with no commit: the full gate ran, because the navigator treats an unborn
branch as outside a repository (`rootAt` gives nothing, so no rule runs). Re-run after one commit; listed under
the floor in `plan-tables.md` T-4.

## 6. test-queue-for-parallel-sessions.feature

Two library scaffolds, `scaffold.sh -a library --test-queue --no-docs`, in the scratchpad, then `uv sync
--all-groups` in each. The first sync failed: the template's `linkml==1.10.0` needs `click<8.2`, and
`rdf-persistence==0.41.0` pins `linkml-runtime==1.12.1` (`click>=8.2`). Fixed by D-28 (the pin is now 1.12.1);
both syncs then exit 0.

| Scenario | How run | Result |
|---|---|---|
| The second run waits and both results count | `make test` in both projects, started one second apart; each has one extra test that sleeps 8 s so the runs overlap | The second printed `waiting for the test queue: qa pytest …`, then `test queue: waited 10s`; each ran `9 passed` on its own. No test failed because of the other. Passed for the queue. Both `make test` exit 2 on coverage (`total of 0 is less than fail-under=80`, the fresh package has no code); the same exit without `test-control.mk`, so it is not the profile's. |
| A builder's gate runs fewer tests than the full lane | `make test-seed`, then one function of `qa/mod_a.py` changed, then `make test-changed`, then `make test-fast` | `test-changed`: **1** passed; `test-fast`: **10** passed. A comment-only change selected none (testmon fingerprints code, not comments). Passed. |
| A project that did not ask for the queue keeps its lanes | automated: `test_a_project_does_not_opt_in_to_the_test_queue` | green in `make validate` |

Seen on the way: with `test-control.mk` removed, the scaffolded `tests/unit/test_lanes.py` errors, because
`make -n test-changed` runs the base Makefile's recipe that holds `$(MAKE)`, and `tests.changed` needs a `develop`
branch. The check ships only with the profile; listed under the floor.

## 7. delivery-baseline.feature

Not run (DEC-6): it compares the old and new review sets of `review-restructure`. That change was archived on
`develop` (#514) before this stage merged, so the todo is a header line of the feature file itself (D-29).

Since D-30 (c01ac3ad) the lane check skips, with its reason, when `test-control.mk` is absent; the error
noted at the end of §6 no longer occurs.

# Acceptance verdict (after the last build stage)

## 8. The demo (LARGE: mandatory)

What is shown: §1 to §7, the use cases run at the merged heads (stage 1 PR #511, 1d1f3bf0; stage 2
PR #516, fd4f9525): a subagent's `pkill -f` denied and the lead's allowed; spawn and bypass warnings;
a builder's `make check-all` denied and `make test-changed` run; two opted-in scaffolds queuing
their test runs; `make test-changed` running 1 test against 10.

Verdict: pending the owner (asked at the close, 2026-12-14). The archive pull request merges only
after it.
