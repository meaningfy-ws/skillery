# Start-up levers: first-call cost per variant (2026-12-14)

**Question.** Which start-up levers cut the tokens every session re-reads on every call?

**Method.** `claude -p "Reply with the single word ok" --model haiku --output-format json`
in a scratch directory, one call, one turn. Cost = cache write + cache read + input of that
first call (the whole start-up prompt). Run once per variant; the baseline connector-off run
was repeated and matched to within 4 tokens (56,611 vs 56,615). Only the total is comparable:
the write/read split moves with what an earlier run left in the cache.

| # | Variant | Start-up total (tokens) | Change vs previous |
|---|---|---|---|
| 1 | Baseline: connectors and plugins on, 300-line `CLAUDE.md` | 67,063 | |
| 2 | Connectors off (`ENABLE_CLAUDEAI_MCP_SERVERS=false`) | 56,615 | -10,448 |
| 3 | 2 + every plugin off (`--settings` with `enabledPlugins` all false) | 53,627 | -2,988 |
| 4 | 3 in a directory with no instruction file | 46,372 | -7,255 |
| 5 | 3 with the same 300 lines as a `.claude/rules/*.md` rule scoped by `paths:` | 46,375 | -7,252 |

## Findings

- **Connectors are the biggest lever (about 10.4k per session).** They load their tool
  schemas at start whether or not the session uses them.
- **Plugins off saves about 3.0k here**, consistent with the 3.7k measured earlier. Turning off
  all of them is not the goal: this repo needs `meaningfy-*`. Per project, switch off the
  ones the project never uses.
- **A path-scoped rule costs nothing at start (variant 5 equals variant 4).** The same
  300 lines in an always-loaded `CLAUDE.md` cost 7.3k on every call. The GitNexus block in
  `AGENTS.md` is a candidate to move to such a rule.
- The filler was 300 lines of text, not the real `AGENTS.md`; the 7.3k is the cost of that
  filler, not of the GitNexus block.

## Not proven

- Whether a path-scoped rule loads when a matching file is later touched, and what it then costs.
- Plugin agents with `omitClaudeMd` (the experiment in `token-anatomy-2026-12-14.md` used an inline agent).
- One run per variant; the repeat on variant 2 is the only noise estimate.
- The per-call diagnosis of the 255 cold re-writes (`cold.py`) was not run.
