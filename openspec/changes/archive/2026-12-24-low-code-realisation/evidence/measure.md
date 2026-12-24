# Measured runs (D-11, DEC-10)

One run per lifecycle of the case in `cases.md`, unchanged. The figures below were counted from
these two session transcripts (on the machine that ran them, not in git):

- `low-code`: `~/.claude/projects/-tmp-lcr-baseline-low-code/e8339ffc-b3b2-4594-842e-9a387e4ee50e.jsonl`
- `engineered`: `~/.claude/projects/-tmp-claude-lcr-baseline-engineered/dfb8b443-ab5e-4e8b-89e8-793ad5c8f070.jsonl`

Counting rule:

- **Elapsed:** from the first to the last `user` or `assistant` entry of the session transcript,
  by `timestamp`, pauses for the person included. **This is not D-11's wording** ("first to last
  transcript timestamp"), see the flag under the results.
- **Pauses:** for each person message, the time since the `assistant` entry before it, summed; also
  listed apart.
- **Operations:** distinct `tool_use` ids in the session transcript and in its subagents'
  transcripts (the folder named as the session), plus person messages (`user` entries typed into
  the run, task notifications left out). Approvals are given in person messages and are not counted
  twice.

## Setup (reused by 5.4)

- **Plugins:** `git archive v5.2.0 bundles/meaningfy-{core,architecture,building}` into a folder
  outside this worktree, each passed with `--plugin-dir`. Later files on this branch cannot change
  what a baseline run loads.
- **Command, one per turn:** `claude -p <message> [--resume <session>] --model claude-sonnet-5-6
  --setting-sources project,local --strict-mcp-config --permission-mode auto --plugin-dir ...
  --output-format stream-json --verbose`, under `env -i` with `HOME`, `PATH`, `LANG`, `USER` and an
  empty `GH_CONFIG_DIR`. No MCP; user settings, user plugins and the global `CLAUDE.md` are excluded.
- **Repository:** fresh, one commit, holding only `development-style.toml` (the style, with a
  `setup` gate) and `CLAUDE.md`: "Load the development-style skill first and run this repository's
  lifecycle as it says."
- **Person:** played by the delivery's builder session, strictly from "What the person knows".
- **Stop:** the running application of `cases.md`, the lifecycle's own stop, or the 3-hour cap (D-1).

For the engineered run only, after the first attempt (below): the copy, repository and logs sit in
`/tmp/claude-lcr-baseline`, which the machine's hourly `/tmp` cleanup skips; `DOCKER_CONFIG` and
`XDG_RUNTIME_DIR` are passed through, so Docker works; `NPM_CONFIG_PREFIX` points into the run
folder. 5.4 should keep the first two and isolate global installs better (see limits).

## Results

| Lifecycle | Stop reached | Elapsed | of which pauses | Operations |
|---|---|---|---|---|
| `low-code` | its own stop: prototype shown and promoted; building the real application has no agreed method | 561 s | 176 s | 62 (56 tool calls, 6 person messages) |
| `engineered` | running application, inside the cap | 3373 s | 675 s | 465 (456 tool calls, of which 337 in subagents, and 9 person messages) |

**Flag, two readings of elapsed:**

| Lifecycle | To the last message (table) | To the last timestamped entry (D-11 as worded) |
|---|---|---|
| `low-code` | 561 s | 921 s |
| `engineered` | 3373 s | 4506 s |

In each transcript the only entry after the last message is a `queue-operation`: the notice that
the run's background application was killed, written when the builder shut it down after the run.
It measures when the builder cleaned up, not the run, so the table ends at the last message.

`low-code` ran on the plugin copy before the cleanup touched it. It made a prototype on localhost,
not an application on the three platforms. Harness permission prompts: none; one call was denied.

`engineered` built a Python web application on PostgreSQL, not one on the three platforms. All four
browser checks of `cases.md` passed on the running application, run by the builder after the last
message (so their time and calls are not in the row). Two calls were denied.

**Elapsed times are affected:** other work (the round-trip trial's containers and calls, and other
sessions) ran on the same machine, and the person's answers waited while the builder did that work.

## The discarded first engineered attempt

Stopped after three turns and not counted. The hourly cleanup deleted its plugin files between
turns 1 and 2, and it then read skills from the account's synced plugins (version 5.2.0); `env -i`
had also left Docker unusable.

## Limits

- The account's synced plugins and user-level skill folders stay readable on disk.
- The run's global installs are not isolated: the engineered run upgraded the machine's OpenSpec
  from 2.4.1 to 2.4.2 by passing its own `--prefix` (restored to 2.4.1 after the run), and
  `openspec init` writes skills for the user account.
