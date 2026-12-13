# Spike 4.1: what the hooks see in a subagent

Run 2026-12-13 on one Linux machine: Claude Code 2.1.346, model Haiku, one headless session (`claude -p`)
with a throw-away settings file (sandbox on, unsandboxed commands allowed). The hook wrote its stdin to a
file and answered with a marked `additionalContext`. The session forked once; the fork and then the lead
each ran one Bash call with `dangerouslyDisableSandbox: true`. Questions 3 and 4 were also read from the
transcripts already on the machine. The settings file and the logs are deleted; private text below is
replaced by `<…>`.

## Answers

| Question | Answer | Evidence |
|---|---|---|
| What is `agent_type` in a fork? | **`fork`** | The fork's `SubagentStart` and `PreToolUse` input; its `meta.json` says `"agentType":"fork","isFork":true,"model":"inherit"` |
| Does `dangerouslyDisableSandbox` stand in `tool_input`? | **Yes**, for the lead and in a subagent | Both Bash inputs below |
| Does `SubagentStart` text stand in the subagent's transcript? | **Yes**, headless and in Orca | Headless: `SPIKE4-CTX-START` in the fork's transcript, and the fork quoted it. Orca: 2 `hook_additional_context` entries of `SubagentStart` in the subagent transcripts of the `workflow-engine` spike (`entrypoint: orca`) |
| Does `PreToolUse` context reach a subagent's model in Orca, and stand in its transcript? | **Yes** | 4,153 `hook_additional_context` entries of `PreToolUse` in subagent transcripts with `entrypoint: orca` (the installed `quiet-tools` mod), read 2026-12-13 from the last 400 subagent files; headless, the fork quoted `SPIKE4-CTX-PRE` |

The lead did not see the context given to the fork, as `workflow-engine` found (its `spikes.md`, 1.3).

## What changes

Nothing in the PLAN. Every answer is yes, so no fallback of task 4.1 applies: the row `fork` of T-1 keeps
its name, the bypass rule keeps its input, the audit's `rules: at start` column counts the
`Rules (rules-first):` block, and the audit counts warnings of Orca sessions too (T-6's `n/a` row does not
apply). The prefix: `agent_type` carries the plugin prefix for our agents
(`meaningfy-building:implementer` in `meta.json`) and none for built-in ones (`fork`, `general-purpose`).

## Raw hook input (trimmed)

`SubagentStart` of the fork:

```json
{"session_id": "<id>", "transcript_path": "<home>/.claude/projects/<slug>/<id>.jsonl", "cwd": "<scratch>/w",
 "prompt_id": "<id>", "scratchpad_dir": "<scratch>", "hook_event_name": "SubagentStart",
 "agent_id": "a8782b2bb5f0b5093", "agent_type": "fork"}
```

`PreToolUse` of the lead's `Agent` call (no `agent_id`, no `agent_type`):

```json
{"hook_event_name": "PreToolUse", "tool_name": "Agent", "permission_mode": "bypassPermissions",
 "tool_input": {"description": "Fork spike: echo forked", "prompt": "fork-reason: spike. Run the Bash command 'echo forked' with dangerouslyDisableSandbox set to true, then …",
                "subagent_type": "fork", "run_in_background": false},
 "keys": ["context_window", "cwd", "effort", "hook_event_name", "model", "permission_mode", "prompt_id", "scratchpad_dir", "session_id", "tool_input", "tool_name", "tool_use_id", "transcript_path"]}
```

`PreToolUse` of the fork's Bash call:

```json
{"hook_event_name": "PreToolUse", "tool_name": "Bash", "agent_id": "a8782b2bb5f0b5093", "agent_type": "fork",
 "tool_input": {"command": "echo forked", "description": "Echo forked", "dangerouslyDisableSandbox": true}}
```

`PreToolUse` of the lead's Bash call:

```json
{"hook_event_name": "PreToolUse", "tool_name": "Bash",
 "tool_input": {"command": "echo lead", "description": "Echo lead", "dangerouslyDisableSandbox": true}}
```

(`keys` is added here to list the input's top-level fields; it is not a field of the input.)
