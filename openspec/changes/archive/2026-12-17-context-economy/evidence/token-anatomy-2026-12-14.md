# Evidence: where the tokens go (2026-12-10 to 2026-12-14)

Counts only. Source: the local Claude Code transcripts of every repository (144 main sessions, 327
subagent sessions, 15,462 API calls), read by [`token_anatomy.py`](token_anatomy.py) on
2026-12-14; one session's composition was cross-checked against `/context`. Feeds the seed of this
change.

## Caveats

- Shares are in input-token equivalents at the list multipliers: uncached input 1, cache write
  1.25 (5-minute TTL) or 2 (1-hour TTL), cache read 0.1. Models are not normalised (an Opus token
  costs more than a Sonnet one) and output tokens (12.5M) are left out, so these are shares of
  context cost, not of the bill.
- Calls are de-duplicated by message id (the transcript logs each streamed call twice).
- The fixed-prefix share assumes the start-up prefix stays in every later call (compaction keeps
  it); it is an estimate, not a measure.
- "Cold re-write" is any call after the first that writes at least 20k tokens to the cache; its
  cause (compaction, a tool list changing, a model switch, an expired cache) is not yet told apart.

## Where context cost goes

| Driver | Share |
|---|---|
| Conversation growth re-read on every call | about 43 % |
| Fixed start-up prefix re-read on every call | about 21 % |
| New context written to the 1-hour cache (main thread only) | about 26 % |
| First-call writes (start-ups) | about 4 % |
| Cold re-writes after the first call (348; 93 after a gap of 5 minutes or more) | about 8 % |

## Main thread and subagents

| | Sessions | Start-up context, median (p90) | Context per call, median | Share |
|---|---|---|---|---|
| Main | 144 | 51.2k (59.5k) | 76k | 77 % |
| Subagent | 327 | 20k (40k) | 51k | 23 % |

The start-up median held at 43k to 62k every day and in every repository. Opus main threads alone
are 75 % of context cost.

## What the start-up prefix holds (main session, median characters)

| Part | Characters | About tokens |
|---|---|---|
| Tool schemas (eager tools, including claude-artifacts) | 51k | 17k |
| Skill listing (119 skills, all plugins) | 37k | 12k |
| Instruction files (global CLAUDE.md, AGENTS.md, CLAUDE.md, MEMORY.md) | 23k | 8k |
| Agent listing (25 agents, all plugins) | 13k | 4k |
| System prompt | 9k | 3k |

Connectors that finish connecting after the first call add about 9.5k more (195 deferred tool
names and ten servers' instructions). Of 215k tokens of MCP tool schemas, only the names are in
context: deferral works.

A subagent gets no skill or agent listing but the full instruction files (24k characters, about
8k tokens, 40 % of its 20k start).

## Subagents by type

| Agent | Share | Runs | Start-up, mean |
|---|---|---|---|
| implementer | 13.2 % | 156 | 20k |
| general-purpose | 4.2 % | 47 | 39k |
| code-reviewer | 4.0 % | 85 | 20k |
| checker | 0.9 % | 26 | 15k |
| others | 0.4 % | 13 | |

## The long tail

| Session | Share | Calls | Context, median / max |
|---|---|---|---|
| mapping-workbench-v2, Opus | 16.5 % | 1,626 | 204k / 622k |
| odoo-custom-code, Opus | 4.9 % | 539 | 140k / 217k |
| rdf-persistence, Opus | 4.6 % | 704 | 144k / 262k |
| agent-skills, Opus | 4.3 % | 613 | 130k / 216k |

The eight largest sessions, all Opus main threads, are about 40 % of context cost. 51 main sessions
made three calls or fewer (mostly Haiku, scratchpad folders): each paid the full start-up for little
work.

## What the numbers point to

1. Session length and the context ceiling, in every repository, is the largest lever: the
   compaction budget of `lead-economy` did not reach the 622k session.
2. The start-up prefix is about a quarter of context cost; plugin and connector scoping per
   repository and lighter instruction files cut it in every session and every subagent.
3. The review restructure (`delivery-economy` stage 2) touches about 5 % (code-reviewer and
   checker); its DEC-19 record measures only that part.
4. The 255 cold re-writes without a gap need a per-call diagnosis before any rule is written.

## Experiment: `omitClaudeMd` on a subagent (2026-12-14)

Setup: a scratch project with a 300-line instruction file; `claude -p --model haiku` with two inline
agents, `withmd` and `nomd` (`omitClaudeMd: true`), each given one trivial prompt, run one after the
other. First-call usage from each subagent transcript:

| Agent | Uncached input | Cache write | Cache read |
|---|---|---|---|
| `withmd` | 2 | 47,367 | 0 |
| `nomd` | 2 | 21,659 | 14,377 |

`nomd` started with about 11.3k fewer tokens in total (36.0k against 47.4k). The cache-write gap
(25.7k) is larger because `nomd` also reused the system-prompt and tool prefix that `withmd` had
already cached; read the 11.3k total as the effect, not the 25.7k.

Not proven: this used inline agents; a plugin agent (for example `meaningfy-building:checker`) was
not tested. Not done: the start-up lever runs (plugins per project, connectors off, path-scoped
rule) and the per-call diagnosis of the cold re-writes.
