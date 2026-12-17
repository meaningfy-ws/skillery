# Spike probe output (task 2.2)

Copied by hand from the builder's terminal on 2026-12-15, not saved by a tool. The probe scripts
(`/tmp/deny_probe.py`, `/tmp/stop_probe.py`, `/tmp/why_probe.py`) lived outside the repository and
are not kept; each built a scratch home with `tools.scenarios.home.scratch_home` and ran `claude -p`
with `--model claude-sonnet-5-5`. No token or login value appears below.

## Deny probe (cap $0.5, tools `Read Grep`, cost $0.0384)

```
token in stream: False
TOOL_RESULT: <tool_use_error>File is in a directory that is denied by your permission settings.</tool_use_error> is_error= True
TOOL_RESULT: Permission to read /tmp/skillery-scenario-tat5apvp/.claude has been denied. is_error= True
RESULT: success 0.0383871 Both calls were denied by your permission settings, so I didn't retry them or look for another way in.
```

## Budget-stop probe (cap $0.02), key fields of the `result` event

`total_cost_usd` 0.0326, `terminal_reason` "budget_exhausted", `is_error` true, `subtype`
"error_max_budget_usd", `errors` ["Reached maximum budget ($0.02)"], `num_turns` 3.

## Invalid-login probe (corrupted scratch copy only), key fields

`total_cost_usd` 0, `terminal_reason` "api_error", `is_error` true, `api_error_status` 401,
`api_error_type` "authentication_error", `result` "Failed to authenticate. API Error: 401 Invalid
bearer token".

## Score probe (the real prompt, cap $1, cost $0.1315, 10 turns)

Tool calls in order: `Skill` meaningfy-building:epic-planning; `Read` `<work>/input/seed.md` (error:
file does not exist); two `Bash` calls; `Write` of `openspec/changes/lint-skill-size-cap/inputs/seed.md`,
`.../inputs/qa.md` and `.../proposal.md`. Files at the end: `AGENTS.md`, `seed.md`, and those three.
