# Engine check, stage 1 start (task 1.1)

Read on `develop` at `146fcf09` (the PLAN's merge), 2026-12-14, against the needs of
`agent-runtime` D-9. Every need holds.

| Need | Holds | Where |
|---|---|---|
| E-1 one `PreToolUse` hook that sees `Agent`/`Task` and `Bash` of the lead and of subagents, with `agent_id`, `agent_type`, `tool_input`, whose denial holds | yes | `mods/navigator/hooks.json` line 5 (matcher `Bash\|…\|Agent\|Task\|…`); `lib/adapter.ts` lines 42 to 43 read `agent_id` and `agent_type`; `hook.ts` line 195 `denyOutput` is a `permissionDecision: deny` |
| E-2 a list of pure rules `(call, inventory) → allow, warn, deny`, asked with or without a workflow | yes | `lib/guard.ts` line 520 `RoleRule<I>`, line 524 `ROLE_RULES` (empty), line 534 `askRoleRules`; `hook.ts` line 136 asks them after D-8 and D-9 and before any workflow decision |
| E-3 a normaliser for the forms of T-1 | yes | `lib/shell.ts` line 553 `readCommand` (with `complete`), line 564 `normalise`, line 28 `MAX_DEPTH = 8` |
| E-4 warn and a deny's reason reach the model; kill patterns in the built-in list on a throw or the deadline | yes, with the gap D-1 names | `hook.ts` line 195 (deny reason), line 209 (warn as `additionalContext`); `hook.mjs` line 38 `KILL`, line 50 (subagents only), line 83 (a spine repository, not loose), line 23 (deadline 25 s). Gap: `answer()` (lines 185 to 210) drops role warnings and notes on a deny and outputs notes nowhere; task 1.10 |
| E-5 loose turns a deny into a warn; the switch-off stops the rules | yes | `lib/guard.ts` line 542 (`deny && strict`); `hook.mjs` line 98 `NAVIGATOR_DISABLE=1` |

Sibling check (D-13): `git log origin/develop --since=2026-12-14` on the stage's files shows only
commits that landed before the PLAN's base `a938371f` (`review-restructure` stage 1: `86ac5b09`,
`d374adc8`; `lead-economy`: `baf91fd5`). No open sibling branch changes `mods/`, `epic-delivery`,
`guardrails` or `session-retrospective`. None to rebase onto.
