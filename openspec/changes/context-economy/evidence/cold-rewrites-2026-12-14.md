# Cold cache re-writes and real-setup start-up, 2026-12-14

## Method

- `cold_rewrites.py` (beside this file) reads `~/.claude/projects/**/*.jsonl` for sessions since
  2026-12-10. Run: `python3 -I cold_rewrites.py 2026-12-10`.
- A cold re-write is a cache write of at least 20,000 tokens after a session's first call. Each is
  classified by what preceded it: an idle gap, a compaction, new content, a changed tool listing,
  a model switch, or none of these.
- Start-up check: `claude -p "Reply with the single word ok" --model haiku --output-format json`,
  run in this repository, `.usage` read with jq. Total = cache_creation + cache_read + input.

## Cold re-writes by cause (379 writes, 22.2M tokens; shares add to 100 %)

| Cause | n | Tokens | Share |
|---|---|---|---|
| main, gap of 1 h or more (listing re-sent) | 53 | 6.63M | 29.8 % |
| main, compaction | 117 | 6.37M | 28.7 % |
| main, gap of 1 h or more | 12 | 2.35M | 10.6 % |
| sub, new content, prefix kept | 62 | 1.85M | 8.3 % |
| main, new content, prefix kept | 68 | 1.78M | 8.0 % |
| sub, gap 5 to 60 min | 9 | 0.96M | 4.3 % |
| sub, new content, tool result over 40k chars | 29 | 0.91M | 4.1 % |
| main, new content, tool result over 40k chars | 9 | 0.33M | 1.5 % |
| sub, compaction | 9 | 0.33M | 1.5 % |
| sub, gap of 1 h or more | 4 | 0.27M | 1.2 % |
| main, tools or listing changed, no long gap | 2 | 0.17M | 0.8 % |
| main, model switch | 2 | 0.15M | 0.7 % |
| main, prefix lost, no marker | 1 | 0.07M | 0.3 % |
| sub, prefix lost, no marker | 2 | 0.04M | 0.2 % |

Reading: idle cache expiry (gaps) is about 47 %, compaction about 30 %, new content about 22 %,
unexplained about 0.5 %. Compaction is expensive because the whole context is re-written once
(one example re-wrote about 338k tokens).

## Start-up in this repository, real setup after the settings change (Sonnet, window 100000)

| Variant | First-call total |
|---|---|
| as is | 56,457 |
| connectors off (`ENABLE_CLAUDEAI_MCP_SERVERS=false`) | 50,078 (-6.4k, -11 %) |

The scratch-project experiment (`start-up-levers-2026-12-14.md`) went from 67,063 to 46,372 with
connectors, plugins and the instruction file all off.

## Not proven

- Whether the compact window of 100000 lowers the compaction share (30 %); needs a week of
  sessions after the change.
- `omitClaudeMd` on plugin agents (measured only on an inline subagent: about 11.3k fewer).
- A path-scoped rule's cost once a matching file is touched.
- One run per variant; the repository start-up is a single pair of runs.
- The 5-minute cache expiry cannot be shortened from the setup; only work habits (no long idle
  gaps in a long session, a fresh session at a task boundary) change its share.
