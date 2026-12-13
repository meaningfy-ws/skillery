# Engine comparison: workflow engines for agent sessions

Seed written 2026-12-11 from web pages. **Completed 2026-12-13 from code** (task 1.5). It feeds the
harden-or-replace decision (DEC-4, task 1.6).

**How it was read.** A research agent read shallow clones; nothing was executed. The lead re-checked
the commits and tags and the claims marked ✔. The rest is that agent's reading.

## Result

**No engine is a credible replacement for ours.** One would need all of: it runs in Claude Code, it
refuses by itself, it checks results and not the model's word, it takes our eleven workflows as data,
and it is maintained.

| Engine, commit read | Refuses in Claude Code | Checks results | Workflows as data | Verdict |
|---|---|---|---|---|
| **Exarchos** v2.15.0 `a3a7dc0` | No: hooks only observe, the MCP tools enforce ✔ | Mostly trusts fields the model sends; custom guards use an exit code | **Yes** | Closest in design, but the v3 line (v3.0.0, 2026-12-07) **dropped its state machine** ✔ |
| **Correctless** `74f9ef3` | **Yes**, mostly fails closed | Test exit codes | No: phases are fixed in the script ✔ | Best enforcement; cannot hold our workflows |
| **Contentful skill-kit** v1.10.21 `cb6fd7a` | No hooks, by design | Validates the shape of the model's answers | In TypeScript | A runner, not a guard; the agent carries the history and can forge it |
| **bergant-workflow** `42d2dc2` | Only at `Stop` | No: a state file the model writes | No | Allows when the state file is missing |
| **forge-editor** `1280a25` | Broken: seven scripts its hooks name are missing | No | No | Not usable |
| **inertia-forge** `f7df2ef` | Yes, but fails open | Partly | No | Its `Stop` guard ignores `stop_hook_active` |
| **pi-workflows** `99f9a6a` | No: for the pi host | No | Yes | Other host |

## Per engine

- **Exarchos** (`lvlup-sw/exarchos`, now `lvlup-sw/remit`; Apache-2.0). "The hook layer only observes.
  The MCP tools hold all enforcement" (`src/adapters/cli/hooks.ts:2-3`) ✔. Guards read fields the
  model writes (`guards.ts:512-525`, `751-755`); custom guards run a shell command and use its exit
  (`config/guards.ts:21-40`); a guard that throws refuses. It needs an MCP server and SQLite. The
  state machine (`src/workflow/state-machine.ts`, `hsm-definitions.ts`, `guards.ts`) is in v2.15.0
  and not in v3.0.4 (`5a73508`), which has `src/workflow/stages/` instead and refuses older state ✔. Taking it means maintaining a dropped line.
- **Correctless** (`joshft/correctless`, MIT, 6 releases). A `PreToolUse` gate with limits per phase
  and file class; the state file is protected. Phases are hard-coded (`workflow-gate.sh:282`) ✔. The
  model may call `override` (3 per workflow, 10 calls each) ✔. No `Stop` hook. It does not unwrap
  `env`, `git -C` or `bash -c`.
- **Contentful skill-kit** (`contentful/skill-kit`, MIT, 30 releases). No hooks (`SPEC.md:979`). The
  agent passes the history back, so it can be forged (`engine.ts:229-233`). `maxVisits` bounds loops.
- **bergant-workflow** (`UnBergant/bergant-workflow`, MIT, 17 releases; the seed said none). Its user
  gate is **not** user-only, as the seed had it: the model may invoke the skill that clears it
  (`SKILL.md:5`) ✔. It re-injects state at `SessionStart(compact)`.
- **pi-workflows** (`harms-haus/pi-workflows`). Whitelist or blacklist of tools per phase, confirmed
  in code (`hooks.ts:64-105`).

## "We lack" rows, checked against our code

| Row of the seed | Ours, from the code | Result |
|---|---|---|
| Strict by default | Loose unless a repository file or a command says strict | **Confirmed** → D-6 |
| Fail closed | The `tool.call` handler in `register.tsx` ends in `.catch(next)` | **Confirmed** → D-7 |
| Anti-bypass of state and workflow files | No path is protected | **Confirmed** → D-8 |
| Per-phase tool limits | A phase has no such field | **Confirmed** → D-9 |
| A guard at the end of a turn | `turn.complete` is handled but returns only text, so it cannot block | **Confirmed** → D-10 |
| Person-only gate clearing | Prompts are already filtered by origin, but `denyText` (`lib/strict.ts`) hands the model the commands | **Partly** → covered by D-4 and D-6, not a separate item |
| Bounded loops | No cap on a phase entered again | Confirmed, **declined** in D-11 |
| State outside the model | Already derived from events, files and git | **Dropped**: we have it |
| State again after a compaction | The reminder is composed with each prompt. `SessionStart` fires after a compaction (`evidence/spikes.md`) | **Dropped**: D-14 covers it |

**Five confirmed items, under the limit of six (DEC-10).** The reading found one mechanism that
neither ours nor the PLAN has: Exarchos keeps a subagent's writes inside its own worktree. It is not
taken here; subagent enforcement belongs to `agent-runtime` (DEC-11).

## What every engine shares

A hook engine is a guard rail, not a boundary. CI and review stay the boundary.
