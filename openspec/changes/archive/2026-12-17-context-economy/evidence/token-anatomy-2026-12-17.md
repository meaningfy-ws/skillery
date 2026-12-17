# Evidence: start-up baseline after the owner's settings (T-1, 2026-12-17)

Counts only, no model spend. Source: the local Claude Code transcripts, read by
[`token_anatomy.py`](token_anatomy.py) on 2026-12-17. The earlier anatomy is
[`token-anatomy-2026-12-14.md`](token-anatomy-2026-12-14.md).

## Method

- Run: `python3 -I token_anatomy.py 2026-12-15 rows.json` (the rows file is kept out of the repository:
  it holds the owner's local session paths).
- Start-up total = the first call's `input + cache_creation + cache_read`, as in the 2026-12-14 file.
- Groups, read from the rows file: **bot** when the project path holds `bots` (the Orca bot
  `skillery-lead`, home `~/.orca/bots/skillery-lead`); **skillery** when it holds `agent-skills`;
  **other** otherwise. Kind main or sub (`/subagents/` in the path). Only sessions whose first call is
  on 2026-12-15 or later.
- Characters are the transcript's first-turn attachments, as `token_anatomy.py` prints them.

## Start-up total per group (tokens)

| Group | Sessions | Median | p10 | p90 | Instruction files, median characters |
|---|---|---|---|---|---|
| bot, main | 274 | 64.5k | 63.6k | 66.1k | 3.6k |
| skillery, main | 183 | 34.9k | 33.4k | 35.5k | 14.3k |
| skillery, sub | 137 | 17.2k | 15.5k | 27.0k | 14.3k |
| other, main | 16 | 52.1k | 32.9k | 53.7k | 13.4k |

Interactive main sessions on 2026-12-10 to 2026-12-14 started at a median of 50.1k (207 sessions);
since the owner's settings of 2026-12-14 they start at 34.9k. All sessions together: 480 main, 158
subagent, 193.6M input-equivalent tokens; the bot is 22 % of them.

## What the bot's start-up holds that an interactive one does not (median characters)

| Part | Bot | Interactive | Owner |
|---|---|---|---|
| Deferred tool names | 35.0k | 3.7k | claude.ai connectors |
| MCP server instructions | 12.4k | 0.2k | claude.ai connectors |
| System prompt | 47.7k | 8.1k | Orca's bot prompt and `SOUL.md`, outside the catalogue |

The bot home's `.claude/settings.json` has no `ENABLE_CLAUDEAI_MCP_SERVERS`; the interactive
repository has it set to `false` (`docs/environment/token-setup.md`). In 279 bot transcripts no
`mcp__` tool was called.

## What the catalogue holds in an interactive skillery start-up (characters)

| Part | Characters |
|---|---|
| Meaningfy lines of the skill listing (one session, 2026-12-17) | 10.4k of 29.6k |
| Agent listing (all plugins) | 11.1k |
| `AGENTS.md` (imported by `CLAUDE.md`, also in every subagent) | 9.7k |
| Listed skill descriptions over 250 characters: 44 skills, characters above 250 | 2.0k |
| Agent descriptions over 250 characters: 18 agents, characters above 250 | 2.2k |

## Skill bodies at start-up (the `core-lean` question)

No skill body loads at start-up: the listing carries names and descriptions only, and no hook or
import loads a body. Since 2026-12-15, `guardrails` and `test-strategy` were started as a skill in
0 of 204 interactive main sessions and read with the Read tool in 4 (`guardrails`) and 2
(`test-strategy`); subagents read `guardrails` files in 15 of 158.

## Not proven

- Character-to-token ratios are not measured here; the probes of the PLAN measure tokens.
- The bot's start-up holds Orca's prompt, which the catalogue does not own.
- Sessions are grouped by path; a skillery session run from another folder counts as other.
