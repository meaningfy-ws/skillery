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
