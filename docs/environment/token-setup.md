# Token setup: keep sessions small

Measured on 10–14 Dec 2026; the evidence is in
[`openspec/changes/archive/2026-12-17-context-economy/evidence/`](../../openspec/changes/archive/2026-12-17-context-economy/evidence/).
This page says what to set and why; it carries no skill rule.

## Where the tokens go

Every call re-sends the whole context. A cache read costs ×0.1, a 5-minute write ×1.25, a 1-hour
write ×2. In five days: about 301M input-equivalent tokens, 77 % in main threads, 75 % on Opus.
Re-reading the growing context cost about 43 %; re-reading the fixed start-up prefix about 21 %.
The median session starts at about 51k tokens before the first prompt.

Cold re-writes (cache expired, 379 events, 22.2M tokens): idle gaps about 47 %, compaction about
30 %, new content about 22 %.

## What to set

| Lever | Setting | Measured effect |
|---|---|---|
| Model | `"model": "sonnet"` in `~/.claude/settings.json` | Opus main threads were 75 % of use; effect on real sessions not yet re-measured |
| Compact window | `CLAUDE_CODE_AUTO_COMPACT_WINDOW=100000` (env) | Caps context growth; effect to re-measure |
| Global instructions | Keep `~/.claude/CLAUDE.md` near 350 words; move situational rules to `~/.claude/rules/*.md` with `paths:` | First call 56,291 → 53,062 tokens (−3,229, −5.7 %) |
| Connectors | `ENABLE_CLAUDEAI_MCP_SERVERS=false` in `.claude/settings.local.json` under `env` (project-local, git-ignored) | First call 53,062 → 47,017 tokens (−6,045, −11.4 %) in this repo; removes Gmail, Slack, Drive and the like from the session |
| Plugins | Enable only the bundles the work needs | About −3.0k in the scratch experiment |
| Subagent instructions | `omitClaudeMd` on agents that need no project instructions | Subagent first call 9,506 → 3,651 tokens (−5,855, −62 %) on a scratch plugin agent; about −11.3k on an inline subagent. Recorded, not adopted: the schema allows it on `delegated` agents only, and no skillery agent sets it, because the measurement on `plan-attacker` is blocked by the spend freeze (OQ-6 of `agent-contract`); adopting it is an agent change |

The Orca bot `skillery-lead` carries the connectors key in its own `~/.orca/bots/skillery-lead/.claude/settings.json`
(since 2026-12-17). Probe of 2026-12-17 (Haiku, `-p`, `--setting-sources user`): before 36,206 tokens, with
the key 36,206 (no difference); the bot's real median is not yet known (no bot session after 2026-12-17,
n = 0, recorded in `evidence/start-up-probe-2026-12-17.md`). Medians of the first call of 2026-12-15 on:
bot main sessions 64.5k, skillery main 34.9k, skillery subagents 17.2k.

After the cuts of `AGENTS.md` (9.7k to 5.0k characters) and of 44 skill and 18 agent descriptions, the
same probe measured a skillery start-up of 30,335 → 28,552 tokens (−1,783; the target was −2,000).

A path-scoped rule costs nothing at start and loads when a matching file is touched (checked: reading
a file under `openspec/` injected `git-and-spine.md`).

## How to measure

Run once per variant, in the repo, headless:

```bash
claude -p "Reply with the single word ok" --model haiku --output-format json
```

First-call total = `cache_creation + cache_read + input` tokens from the `usage` block. `--bare`
returns 0 and is unusable. One run per variant is enough for lever-sized differences (thousands of
tokens); it is not enough for differences under a few hundred.

## Habits that matter more than settings

- Start a fresh session at a task boundary; compact at a phase boundary, never mid-step
  (`guardrails`, *Session hygiene*).
- Idle gaps over 5 minutes expire the cache: the next call re-writes the whole context.
- Do not poll; run one background command and wait for its notice.

## Roll back

Keep a copy of `~/.claude/CLAUDE.md` and `settings.json` before changing them. To undo the
instruction split, restore the copy and delete `~/.claude/rules/git-and-spine.md`.

## Not proven yet

Which skillery agents can drop the project instructions without losing behaviour (the measurement
used a scratch agent, not a shipped one); the cost of a scoped rule once loaded; whether the 100k
window and Sonnet lower real-session consumption. Re-measure in a week with `evidence/token_anatomy.py`.
