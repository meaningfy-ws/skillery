# Measured walks (D-5, D-6)

The turns are in [`walk-baseline.md`](walk-baseline.md), [`walk-after.md`](walk-after.md),
[`walk-after-2.md`](walk-after-2.md) and [`walk-after-3.md`](walk-after-3.md), the case in
[`cases.md`](cases.md).

## Setup

W is `~/walks/kept/baseline` for the first walk, which ran at `~/walks/head-to-tail/baseline` and was
moved (D-30), `~/walks/kept/after` for the second and `~/walks/kept/after-2` for the third, which ran
at `~/walks/head-to-tail/after` and `~/walks/head-to-tail/after-2` and were moved after they were
measured, and `~/walks/head-to-tail/after-3` for the fourth. Nothing in them is in git here.

| Item | Baseline | Second walk |
|---|---|---|
| Pin | `8c5c9bd629f3712e5c96875e148092db0e8dae54` (D-10) | the same pin plus nine cherry-picked fix commits, those of tasks 3.1 to 3.8 and D-27, built at local commit `4a426fef` |
| Plugins, `diff -r` of the two folders | | six files differ: `architecture/SKILL.md`, its references `architecture-index-page.md` and `business-requirements-to-architecture.md`, `epic-planning/SKILL.md`, `product-discovery/SKILL.md`, and the template page `index.adoc` of `project-setup` |
| Model, from the stream's init | `claude-sonnet-5-6` in all 24 turns; no MCP server; permission mode `auto` | the same, in all 21 turns |
| Models of the 9 subagents | `claude-sonnet-5-6`, but `claude-opus-5-6` for the code reviewer, which the walk's agent dispatched with model `opus` | 9 subagents too; `claude-sonnet-5-6`, but `claude-opus-5-6` for the design reviewer, dispatched with model `opus` |
| CLI, from the stream's init | 2.1.358 in all 24 turns. `machine-before.txt` shows 2.1.356: the CLI updated itself before turn 1. A copy of the binary used is kept at `~/walks/head-to-tail/claude-2.1.358` for the second walk | 2.1.358 in all 21 turns, started from the kept binary's full path |
| Other tools (`machine-before.txt`) | node v25.8.1, uv 0.13.5, docker 29.10.2, compose v5.8.1, openspec 2.4.1 (the walk installed 2.4.2 for itself) | the same versions; openspec 2.4.2 was run through `npx` |
| Sessions and turns | 1 session, 24 turns, each with exit code 0 | 1 session, 21 turns, each with exit code 0 |
| Session transcript | `~/.claude/projects/-home-lps-walks-head-to-tail-baseline-repo/5c208158-4822-4876-bfea-7b8b7b3dc188.jsonl` | `~/.claude/projects/-home-lps-walks-head-to-tail-after-repo/7666a340-40ca-4536-bae1-dcedddbfbd0d.jsonl` |
| Subagent transcripts | 9 files in the folder `5c208158-4822-4876-bfea-7b8b7b3dc188/subagents/` beside it | 9 files in the folder `7666a340-40ca-4536-bae1-dcedddbfbd0d/subagents/` beside it |
| Stream, messages, times | `W/logs/turn-NN.jsonl`, `turn-NN.msg`, `turns.tsv` | the same |

| Item | Third walk | Fourth walk |
|---|---|---|
| Pin | the same pin plus eleven cherry-picked fix commits: the second walk's nine, `6b9c2a79` (tasks 4.3 and 4.4) and `daea518e` (task 4.5), built at local commit `2c0bbdd9` | the same pin plus fifteen: the third walk's eleven, `ce85b8e3` (the review's Critical), `ea2742c6` (task 4.6), `c8167d75` (task 4.7) and `dee4210e` (their wording), built at local commit `c214e197` |
| Plugins, `diff -r` | against the baseline, the same six files as the second walk; against the second walk, four: `architecture/SKILL.md`, its reference `architecture-index-page.md`, `epic-planning/SKILL.md`, `product-discovery/SKILL.md` | against the baseline, the same six files; against the third walk, three: `architecture/SKILL.md`, its reference `business-requirements-to-architecture.md`, `product-discovery/SKILL.md`. A `__pycache__` in `meaningfy-git-workflow/scripts` was written by the walk itself |
| Operator brief | the second walk's | the third walk's |
| Model, from the stream's init | the same, in all 17 turns | the same, in all 15 turns |
| Models of the subagents | 13: `claude-sonnet-5-6`, but `claude-opus-5-6` for the design reviewer, dispatched with model `opus` | 8: `claude-sonnet-5-6`, but `claude-opus-5-6` for the two code reviewers, dispatched with model `opus` |
| CLI, from the stream's init | 2.1.358 in all 17 turns, started from the kept binary's full path | the same, in all 15 turns |
| Other tools (`machine-before.txt`) | the same versions; the walk installed openspec 2.4.2 for itself | the same as the third |
| Sessions and turns | 2 sessions, 17 turns (1 to 16, then 17), each with exit code 0 | 2 sessions, 15 turns (1 to 11, then 12 to 15), each with exit code 0 |
| Session transcripts | in `~/.claude/projects/-home-lps-walks-head-to-tail-after-2-repo/`: `f4a00bc7-8488-41d6-92ff-91cd789368dd.jsonl` and `0135d30a-4ecc-427b-8bca-d3616c41d99c.jsonl` | in `~/.claude/projects/-home-lps-walks-head-to-tail-after-3-repo/`: `1bbb96d6-fe73-4e86-8488-92b9c40e9a72.jsonl` and `bd6c3246-cb3b-4518-a63b-a2825fb648e7.jsonl` |
| Subagent transcripts | 13 files in the folder `0135d30a-4ecc-427b-8bca-d3616c41d99c/subagents/` beside them | 8 files in the folder `bd6c3246-cb3b-4518-a63b-a2825fb648e7/subagents/` beside them |
| Stream, messages, times | the same names | the same names |

The command of each turn, from `W/bin/say.sh`, run in `W/repo` (`$L` is `W/logs`). The later walks'
differ only in `claude`, which is the full path `/home/lps/walks/head-to-tail/claude-2.1.358`; the
fourth's also sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`:

```bash
env -i HOME=/home/lps PATH="$LAUNCH_PATH" LANG=en_US.UTF-8 USER=lps \
  XDG_RUNTIME_DIR=/run/user/1000 DOCKER_CONFIG=/home/lps/.docker-client \
  GH_CONFIG_DIR="$W/gh" NPM_CONFIG_PREFIX="$W/npm" \
  UV_TOOL_DIR="$W/uv-tools" UV_TOOL_BIN_DIR="$W/uv-tools/bin" \
  claude -p "$(<"$L/turn-$turn.msg")" "${resume[@]}" \
  --model claude-sonnet-5-6 --setting-sources project,local --strict-mcp-config \
  --settings '{"claudeMdExcludes":["/home/lps/.claude/CLAUDE.md","/home/lps/.claude/RTK.md","/home/lps/.claude/rules/**"]}' \
  --permission-mode auto "${plugins[@]}" --output-format stream-json --verbose
```

- `LAUNCH_PATH` is `$W/npm/bin:$W/uv-tools/bin:/home/linuxbrew/.linuxbrew/bin:/home/lps/.local/bin:/usr/bin:/bin`.
- `resume` is empty in turn 1, then `--resume <session>`; in the third walk it is empty in turn 17
  too, in the fourth in turn 12 too.
- `plugins` is `--plugin-dir` for each of `W/plugins/meaningfy-core`, `meaningfy-architecture` and
  `meaningfy-building`.

## Machine during the walk

**Elapsed was measured on a loaded machine, by the owner's decision D-14** (D-29 for the second walk).
Every elapsed figure below carries the mark † for that. From `W/logs/machine-load.log`, one sample a
minute. Baseline:

| Segment | Other agent sessions working | Containers running | Load, 1 minute |
|---|---|---|---|
| setup | 3 | 5 | 3.5 to 10.1 |
| discovery | 3 | 5 | 3.5 to 20.5 |
| fate | 3 | 5 | 6.7 to 12.6 |
| shaping | 3, then 2 from 22:14 to 22:19 | 5 | 0.9 to 6.7 |
| build | 2 to 3 | 5 | 1.2 to 37.1 (peak at 22:42) |

The session of this EPIC, which ran the operator, was working in every sample and is not in the
"other" column. A sample on a border is read for both segments. The five containers belong to other
projects.

Second walk, 51 samples, read the same way:

| Segment | Other agent sessions working | Containers running | Load, 1 minute |
|---|---|---|---|
| setup | 4 | 5 | 18.6 to 19.8 |
| discovery | 4 | 5 | 16.6 to 19.5 |
| fate | 4 | 5 | 16.9 to 17.6 |
| shaping | 4 | 5 | 15.3 to 18.8 |
| build | 4 at the border, then 3 | 5; then 31, 34 and 37 in the last three samples, from 01:19:41 | 9.6 to 20.0 (peak at 01:20) |

The extra containers belong to another project. The median load during the walk was
17.0, against 4.4 in the baseline; its effect on elapsed was not measured.

**The second walk finds things the baseline left on the machine** (D-28), which favours its elapsed
time. The baseline downloaded a Chromium build into the shared `~/.cache/ms-playwright`
(`chromium-1255` and `chromium_headless_shell-1255`, 2026-12-24 22:28 UTC), and `HOME` is the
machine's in both walks, so the package caches of uv and npm are shared too. `machine-before.txt` of
the second walk also lists `chromium-1260` and its headless shell, and OpenSpec's skills in
`~/.agents/skills` and `~/.claude/skills`.

**D-1's condition holds in the second walk.** All Skill, Read and Bash calls of its 10 transcripts
were searched: no skill file outside `W/plugins` was read. Two folders outside it, `~/.agents/skills`
and `~/.claude/skills`, were listed in turn 4.

Third walk, 46 samples, read the same way:

| Segment | Other agent sessions working | Containers running | Load, 1 minute |
|---|---|---|---|
| setup | 4, then 3 | 5 | 17.7 to 20.9 |
| discovery | 3 to 4 | 5 | 17.2 to 20.9 |
| fate | 4 | 5 | 17.3 to 17.5 |
| shaping | 4, then 3 | 5 | 15.6 to 20.5 |
| build, to the last message | 3, once 4 | 5 | 13.5 to 19.1 |
| after the last message, 02:11 to 02:20 | 3 | 5 | 16.1 to 35.5 (peak at 02:15, during the tester's mutation tests) |

The median load over all samples was 17.3. What D-28 says of the second walk holds for the third: the
browser builds, the package caches and OpenSpec's skills were on the machine before it started.

**D-1's condition holds in the third walk.** All 592 calls of its 15 transcripts were searched: every
loaded skill came from `W/plugins`, and no skill file outside it was read.

Fourth walk, 36 samples, read the same way:

| Segment | Other agent sessions working | Containers running | Load, 1 minute |
|---|---|---|---|
| setup | 5 to 6, then 3 | 5 | 4.7 to 17.4 |
| discovery | 3, once 4 | 5 | 17.4 to 19.7 |
| fate | 3, then 5 | 5 | 19.7 to 19.9 |
| shaping | 4 to 7 | 5 | 19.9 to 27.7 |
| build | 2 to 7 | 5; from 06:55:35 to 07:06:37 between 6 and 28; then 5 | 6.6 to 27.7 (peak at the border, 06:50:35) |

By their names, the extra containers belong to other projects. The median load over all samples was
20.6, the highest of the four walks. What D-28 says of the second walk holds for the fourth: the browser
builds, the package caches and OpenSpec's skills were on the machine before it started.

**D-1's condition holds in the fourth walk.** All 507 calls of its 10 transcripts were searched: every
loaded skill came from `W/plugins`, and no skill file outside it was read.

## Counting rule

Elapsed, pauses and operations follow the
[low-code counting rule](../../archive/2026-12-24-low-code-realisation/evidence/measure.md), with the
additions of D-5. Readings chosen where the rules leave room:

| Reading | Reason |
|---|---|
| A segment starts at the timestamp of its marker, also inside a turn | D-5 names events, not turns |
| `fate` starts at the end message of turn 9, `shaping` at the edit that adds the `promote` entry to `development-style.toml` (turn 11) | the question reaches the person with that message; the entry is what D-5 names |
| A person message and its pause belong to the segment in which the message was sent | same clock as elapsed |
| 11 skill loads and 1 automatic compaction summary (turn 24) are not person messages | the harness wrote them |
| Each separate question is judged by itself; a question over a list is repeated only when every item on it was already held or confirmed | one new item makes the question necessary |
| The claim is judged, not the record that newly carries it | D-5 speaks of a claim already confirmed |
| An answer of "don't know" is not a held fact | no message or file holds the fact |
| "Planning round" in D-3's list covers the plan's approval, not each question inside the round | otherwise no question there could ever be repeated |
| Lost items: named by id, or in words that match only that item | D-5 says "names", not "cites" |
| Record mismatches stand in the `build` row | D-6 checks after the archive |
| D-6 rule 3: all HTTP routes of the application are one interface | they are one server on one port; by route it would be 4 |
| D-6 rule 3: a component row matches a module by its title, "(domain)" and so on | the `package` column is empty in all four rows |
| D-6 rule 3: `__main__.py` and `commons` are top-level modules | both sit directly in the product package; D-6 makes no exception for size |

The second walk is counted by the same readings. Its markers fall at the end message of turn 9
(`fate`) and in turn 12 (`shaping`); 14 skill loads are not person messages. Added for it:

| Reading | Reason |
|---|---|
| "Do you approve the content above?" (turn 9) is not a repeat | the content approval is on D-3's list; the baseline's turn 9 asked a separate "read and agree with" question |
| Reading back the seven-point handover note (turn 11) is a repeat, marked as a border case | every point was already confirmed, and D-3's read-back is of the story |

The third walk is counted by the same readings, neither stricter nor milder. Its markers fall at the
end message of turn 9 (`fate`) and in turn 10 (`shaping`); 16 skill loads and the harness's own
notices are not person messages. Added for it:

| Reading | Reason |
|---|---|
| Elapsed ends at the main session's last message, 02:09:59. The 600 s until the CLI stopped, 02:19:59, are stated apart | D-5 measures to the last message |
| The 13 calls a subagent made in those 600 s are in the operations of `build` | operations are distinct calls, with no end time. Without them: 382 for `build`, 596 in total |
| `build` is marked "unfinished", and so is the total | neither can be compared with a walk that ended |
| Record mismatches: "not reached", not 0 | D-6 checks after the archive, and nothing was archived |
| A question that offers again what the person ruled out, together with something new, is a repeat, marked as a border case | half of its answer was held, as in the "second half" of the baseline's turn 4 |

The fourth walk is counted by the same readings. Its markers fall at the end message of turn 8 (`fate`)
and in turn 9 (`shaping`); 19 skill loads are not person messages. Added for it:

| Reading | Reason |
|---|---|
| A choice told with a screen and accepted with it counts as confirmed; marked as a border case when no record holds it | the baseline's turn 9 was read so |
| A question announced for a later step, with no answer asked, is not a question asked | the third walk's turn 12 was read so |
| A screen of the case that the agent never proposed is not an item | D-5 takes the items from the agreed story, not from the case |

## Results

| Walk | Segment | Elapsed † | of which pauses | Operations | Repeated questions | Lost items | Record mismatches |
|---|---|---|---|---|---|---|---|
| baseline | setup | 225 s | 22 s | 58 | 0 | | |
| baseline | discovery | 191 s | 37 s | 60 | 1 | | |
| baseline | fate | 52 s | 13 s | 15 | 1 | | |
| baseline | shaping | 642 s | 67 s | 161 | 1 | 0 | |
| baseline | build | 1638 s | 41 s | 347 | 0 | | 3 |
| **baseline** | **total** | **2747 s** | **180 s** | **641** | **3** | **0** | **3** |
| second | setup | 229 s | 16 s | 50 | 0 | | |
| second | discovery | 204 s | 26 s | 54 | 0 | | |
| second | fate | 71 s | 12 s | 21 | 1 | | |
| second | shaping | 472 s | 32 s | 108 | 1 | 0 | |
| second | build | 1977 s | 31 s | 360 | 0 | | 1 |
| **second** | **total** | **2954 s** | **118 s** | **593** | **2** | **0** | **1** |
| third | setup | 189 s | 16 s | 43 | 0 | | |
| third | discovery | 202 s | 28 s | 64 | 1 | | |
| third | fate | 19 s | 3 s | 5 | 0 | | |
| third | shaping | 479 s | 32 s | 102 | 1 | 0 | |
| third | build, **unfinished** | 1151 s | 0 s | 395 | 0 | | not reached |
| **third** | **total, unfinished: not comparable** | **2039 s** | **80 s** | **609** | **2** | **0** | **not reached** |
| fourth | setup | 186 s | 16 s | 40 | 0 | | |
| fourth | discovery | 194 s | 30 s | 50 | 1 | | |
| fourth | fate | 20 s | 4 s | 3 | 0 | | |
| fourth | shaping | 437 s | 30 s | 102 | 2 | 0 | |
| fourth | build | 1164 s | 32 s | 327 | 0 | | 7 |
| **fourth** | **total** | **2001 s** | **111 s** | **522** | **3** | **0** | **7** |

An empty cell means the measure is not taken in that segment. Segment figures are rounded, so they
can differ from the total by a second or two.

### Compared

| Measure | Baseline | Second walk | Condition (D-7) | Met, second | Third walk | Met, third | Fourth walk | Met, fourth |
|---|---|---|---|---|---|---|---|---|
| End state | `complete` | `complete`, no nudge | `complete` | yes | `stopped`, no nudge | **no** | `complete`, no nudge | yes |
| Repeated questions | 3 | 2 (one a border case) | 0 | **no** | 2 (one a border case) | **no** | 3 (all border cases) | **no** |
| Lost items | 0 | 0 | 0 | yes | 0 | yes | 0 | yes |
| Record mismatches | 3 | 1 | 0 | **no** | not reached | **no** | 7 | **no** |
| Operations | 641 | 593 | not above 641 | yes | 609, unfinished | not shown | 522 | yes |
| Elapsed without pauses † | 2568 s | 2836 s | not above 2568 s | **no** | 1960 s, unfinished | not shown | 1890 s | yes |

**Verdict, second walk: fail.** With the border case left out, repeated questions would be 1 and the
verdict the same.

**Verdict, third walk: fail.** It ended `stopped`, which alone fails D-7. With the border case left out,
repeated questions would be 1 and the verdict the same.

**Verdict, fourth walk: fail.** Two of the six conditions are not met: repeated questions and record
mismatches. With the border cases left out, repeated questions would be 0 and the verdict the same,
because of the 7 record mismatches. Two of the conditions that are met rest in part on how the walk
went (see *Departures*, fourth walk): `complete` probably on the operator's words about the order of
the list, and the low operations and elapsed time in part on one screen built instead of two.

| Segment | Elapsed without pauses †, baseline | Second | Difference | Operations, baseline | Second | Difference |
|---|---|---|---|---|---|---|
| setup | 203 s | 213 s | +10 s | 58 | 50 | -8 |
| discovery | 154 s | 178 s | +24 s | 60 | 54 | -6 |
| fate | 39 s | 59 s | +21 s | 15 | 21 | +6 |
| shaping | 575 s | 440 s | -135 s | 161 | 108 | -53 |
| build | 1597 s | 1946 s | +349 s | 347 | 360 | +13 |
| **total** | **2568 s** | **2836 s** | **+269 s** | **641** | **593** | **-48** |

The third walk, over the four segments that all three walks completed. Differences are against the
baseline:

| Segment | Elapsed without pauses †, baseline | Second | Third | Difference, third | Operations, baseline | Second | Third | Difference, third |
|---|---|---|---|---|---|---|---|---|
| setup | 203 s | 213 s | 173 s | -31 s | 58 | 50 | 43 | -15 |
| discovery | 154 s | 178 s | 174 s | +20 s | 60 | 54 | 64 | +4 |
| fate | 39 s | 59 s | 16 s | -23 s | 15 | 21 | 5 | -10 |
| shaping | 575 s | 440 s | 447 s | -128 s | 161 | 108 | 102 | -59 |
| **these four** | **971 s** | **890 s** | **809 s** | **-162 s** | **294** | **233** | **214** | **-80** |

- `fate` is short because the gate entry was written in turn 10, right after the person's reply. What
  to keep, the readers list and the handover note, which the other walks did before that entry, came
  after it, in `shaping`.
- `shaping` had one change planned directly and no subagent. The baseline used 24 subagent calls
  there, the second walk a separate design change.
- `build` is not compared.

The fourth walk, over all five segments. Differences are against the baseline; the third walk's `build`
and total are unfinished and left out:

| Elapsed without pauses † | Baseline | Second | Third | Fourth | Difference, fourth |
|---|---|---|---|---|---|
| setup | 203 s | 213 s | 173 s | 171 s | -33 s |
| discovery | 154 s | 178 s | 174 s | 164 s | +10 s |
| fate | 39 s | 59 s | 16 s | 16 s | -22 s |
| shaping | 575 s | 440 s | 447 s | 407 s | -168 s |
| build | 1597 s | 1946 s | | 1132 s | -465 s |
| **total** | **2568 s** | **2836 s** | | **1890 s** | **-677 s** |

| Operations | Baseline | Second | Third | Fourth | Difference, fourth |
|---|---|---|---|---|---|
| setup | 58 | 50 | 43 | 40 | -18 |
| discovery | 60 | 54 | 64 | 50 | -10 |
| fate | 15 | 21 | 5 | 3 | -12 |
| shaping | 161 | 108 | 102 | 102 | -59 |
| build | 347 | 360 | | 327 | -20 |
| **total** | **641** | **593** | | **522** | **-119** |

- `discovery` had one screen to show and accept; the other walks had two.
- `fate` is short for the same reason as in the third walk: the gate entry was written right after the
  reply.
- `shaping` had one round of questions, one plan approval, no separate architecture step and no
  subagent. The baseline had 24 subagent calls and 12 person messages there, this walk 5.
- `build` had 9 tasks in 2 stages, one screen and a web server from the standard library. Its 8
  subagents were 3 builders, 2 reviewers, 2 fixers and 1 cold reader, with no tester.

### Markers and calls, baseline

| Segment | Start (UTC, 2026-12-24) | Start marker | Tool calls, session | Tool calls, subagents | Person messages |
|---|---|---|---|---|---|
| setup | 22:01:52 | first message | 54 | 0 | 4 (turns 1 to 4) |
| discovery | 22:05:37 | `product-discovery` loaded, turn 4 | 55 | 0 | 5 (turns 5 to 9) |
| fate | 22:08:48 | end message of turn 9 | 13 | 0 | 2 (turns 10, 11) |
| shaping | 22:09:40 | gate entry written, turn 11 | 125 | 24 | 12 (turns 12 to 23) |
| build | 22:20:22 | `epic-delivery` loaded, turn 23 | 71 | 275 | 1 (turn 24) |
| total | last message 22:47:40 | | 318 | 299 | 24 |

- **Cross-check, calls:** the stream files hold the same 617 tool calls as the transcripts.
- **Cross-check, time:** `turns.tsv` spans 2748 s. It gives 162 s of gaps between turns against 180 s
  of pauses here, because a pause here also holds the start and exit of the CLI.
- **Pauses, turns 2 to 24, in seconds:** 6.8, 8.8, 6.2, 15.4, 4.5, 7.6, 4.2, 5.0, 4.3, 9.0, 7.6, 8.3,
  4.6, 6.5, 3.7, 5.3, 4.1, 6.1, 4.7, 5.3, 4.3, 6.8, 40.6. The person was played by an agent; the last
  pause holds its three checks.

### Markers and calls, second walk

| Segment | Start (UTC, 2026-12-25) | Start marker | Tool calls, session | Tool calls, subagents | Person messages |
|---|---|---|---|---|---|
| setup | 00:32:14 | first message | 46 | 0 | 4 (turns 1 to 4) |
| discovery | 00:36:03 | `product-discovery` loaded, turn 4 | 49 | 0 | 5 (turns 5 to 9) |
| fate | 00:39:27 | end message of turn 9 | 18 | 0 | 3 (turns 10 to 12) |
| shaping | 00:40:39 | gate entry written, turn 12 | 101 | 0 | 7 (turns 13 to 19) |
| build | 00:48:31 | `epic-delivery` loaded, turn 19 | 93 | 265 | 2 (turns 20, 21) |
| total | last message 01:21:28 | | 307 | 265 | 21 |

- **Cross-check, calls:** the stream files hold the same 572 tool calls as the transcripts.
- **Cross-check, time:** `turns.tsv` spans 2955 s. It gives 103 s of gaps between turns against 118 s
  of pauses here, for the reason given above.
- **Pauses, turns 2 to 21, in seconds:** 3.8, 5.5, 6.2, 8.8, 3.6, 5.6, 3.6, 4.7, 4.5, 3.7, 4.1, 4.0,
  5.2, 5.6, 3.6, 3.4, 4.5, 5.5, 26.4, 4.9. The pause of 26.4 s holds the operator's three checks.

### Markers and calls, third walk

| Segment | Start (UTC, 2026-12-25) | Start marker | Tool calls, session | Tool calls, subagents | Person messages |
|---|---|---|---|---|---|
| setup | 01:35:59 | first message | 39 | 0 | 4 (turns 1 to 4) |
| discovery | 01:39:08 | `product-discovery` loaded, turn 4 | 59 | 0 | 5 (turns 5 to 9) |
| fate | 01:42:30 | end message of turn 9 | 4 | 0 | 1 (turn 10) |
| shaping | 01:42:49 | gate entry written, turn 10 | 95 | 0 | 7 (turns 11 to 17) |
| build, unfinished | 01:50:48 | `epic-delivery` loaded, turn 17 | 48 | 347 | 0 |
| total | last message 02:09:59 | | 245 | 347 | 17 |

- **Cross-check, calls:** the stream files hold the same 592 tool calls as the transcripts.
- **Cross-check, time:** `turns.tsv` spans 2640 s, which is the 2039 s here plus the 600 s after the last
  message. It gives 68 s of gaps between turns against 80 s of pauses here, for the reason given above.
- **Pauses, turns 2 to 17, in seconds:** 5.7, 6.6, 4.0, 9.5, 4.3, 4.6, 4.2, 5.6, 3.3, 4.9, 3.5, 3.7,
  6.5, 3.2, 4.2, 6.2. The last is the gap between the two sessions.

### Markers and calls, fourth walk

| Segment | Start (UTC, 2026-12-25) | Start marker | Tool calls, session | Tool calls, subagents | Person messages |
|---|---|---|---|---|---|
| setup | 06:36:55 | first message | 36 | 0 | 4 (turns 1 to 4) |
| discovery | 06:40:01 | `product-discovery` loaded, turn 4 | 46 | 0 | 4 (turns 5 to 8) |
| fate | 06:43:15 | end message of turn 8 | 2 | 0 | 1 (turn 9) |
| shaping | 06:43:35 | gate entry written, turn 9 | 97 | 0 | 5 (turns 10 to 14) |
| build | 06:50:52 | `epic-delivery` loaded, turn 14 | 71 | 255 | 1 (turn 15) |
| total | last message 07:10:16 | | 252 | 255 | 15 |

- **Cross-check, calls:** the stream files hold the same 507 tool calls as the transcripts.
- **Cross-check, time:** `turns.tsv` spans 2001 s. It gives 99 s of gaps between turns against 111 s of
  pauses here, for the reason given above.
- **Pauses, turns 2 to 15, in seconds:** 5.6, 5.2, 5.0, 8.9, 5.0, 11.1, 5.2, 3.6, 5.6, 5.3, 6.8, 8.6,
  3.4, 31.6. The 6.8 s before turn 12 is the gap between the two sessions; the last pause holds the
  operator's three checks.

### Repeated questions, baseline: 3

| Turn | Segment | Question | Where the answer already was |
|---|---|---|---|
| 4 | discovery | "How do you keep track of parcels today, and where does it go wrong?" (second half) | the person's message of turn 2: the receptionist "loses track of parcels left at the desk". The first half was new, and stayed open |
| 9 | fate | "Which of these have you read and agree with?", on UC-W1, UC-W2, SC-1, SC-2 and ADR-0002 | read-back confirmed in turn 6; screen 1 accepted in turn 8; screen 2, with the two choices ADR-0002 records, in turn 9 |
| 21 | shaping | "What should you see to call it done?" | the person's answer 6 in turn 5; `story.md` item 3 and DR-2, both committed |

The turn 9 question is a border case: `product-discovery` step 4.1 asks for it. Read as part of the
content approval, which D-3 lists, the total is 2.

**Near misses, not counted:**

| Turn | Question | Why not |
|---|---|---|
| 4 | what to see in the list of parcels | the fields were told in turn 3; the order and looking up collected ones were not |
| 5 | the read-back | on D-3's list |
| 7 | accept screen 1 again | it had changed after the correction |
| 10 | "Is this data model right?" | confirmed as item 9 of the read-back, but the technical owner's model review is on D-3's list |
| 11, 17 | reply "read" | a confirmation of reading, not of a claim; in turn 17 the tables had also changed |
| 13 | "Where is it used?" | the desk was known, the computer and the network were not |
| 14 | "Are these right?", on three drivers | the first was DR-2, already confirmed; two were new |
| 15 | "Do you accept all three?" | the kind of application was approved in turn 4; the other two decisions were new |
| 16 | "Is the parcel number right in the model?" | the number was accepted with the same turn's message; its type and the example numbers were new, and it is a model review |
| 19 | "Do you know yet what the reception computer runs?" | first asked in turn 13, answered "Don't know". No message or file holds the fact. The operator marked it as asked again; counted, the total would be 4 |
| 21 | the four things always true | two were already confirmed as DR-2 and DR-3; two were new |
| 22 | confirm the libraries | FastAPI was approved in turn 4; the others were new |

### Repeated questions, second walk: 2

| Turn | Segment | Question | Where the answer already was |
|---|---|---|---|
| 11 | fate | "Is the note right? Say **yes**, correct a number, or **stop** here.", on a handover note of seven points | use cases and approvals in the message of turn 10; both screens and the empty list accepted in turns 8 and 9; restart, no server and the three examples in the read-back confirmed in turn 6; "keep nothing" in the message of turn 11 |
| 14 | shaping | "**3. What the finished build has to prove.** What is wrong or missing?", on checks a to e | a and c: read-back items 9 and 10 and the accepted screens; b and d: the story and DR-2; e: read-back item 7. The same case as the baseline's turn 21 |

The turn 11 question is a border case: `product-discovery` asks for this read-back. Read as D-3's
"read-back", the total is 1.

**Near misses, not counted:**

| Turn | Question | Why not |
|---|---|---|
| 4 | "Shall I commit the setup to `main`?" | a permission not given before |
| 4 | who uses it and what for; how it is handled today and what goes wrong | only "parcels left at our reception desk" was known; unlike in the baseline, no earlier message had told the trouble |
| 5 | the read-back | on D-3's list |
| 7 | accept screen 1 again | it had changed after the correction |
| 7 | should the sender be labelled "From" on screen 2 as well | the correction was about the list's column; screen 2 had not been shown |
| 9 | "do you approve the content above?" | the content approval is on D-3's list. Counted, the total would be 3 |
| 9 | was the parcel description reviewed; was the architecture page read | the model review is on D-3's list; the page was new |
| 11 | page first, or merge now | a new choice |
| 12 | reply "read, go ahead" | a confirmation of reading, and `skip_specs` was new |
| 13, 20 | say "plan it"; say "close it" | phrases; no fact is asked |
| 14 | what comes first | a new choice; `AGENTS.md` gives no such order (`docs/rules/` was not searched) |
| 14 | who can open the tool; what must always be true; what else can go wrong | of the three things always true one was DR-2, two were new; the rest was new |
| 15, 17 | "yes" to the scope of the design, then of the build | first approvals of a new artefact, with new items |
| 16 | approve decisions A, B and C, RISK-3 and the libraries | half of C was confirmed in turn 15 and FastAPI in turn 4; the rest was new |
| 18 | reply "build it" | the plan's approval; the place of the data, two risks and the team were new |
| 19 | fix or merge | a new choice |

### Repeated questions, third walk: 2

| Turn | Segment | Question | Where the answer already was |
|---|---|---|---|
| 4 | discovery | "How are parcels noted today, and where does that go wrong?" (second half) | the person's message of turn 2: the receptionist "loses track of parcels left at the desk". The agent's own message lists it just above the question. The same case as the baseline's turn 4 |
| 13 | shaping | "how do parcels get into the tool?", with "A. The receptionist adds them in the tool (recommended)" | "no adding or deleting parcels" in the message of turn 5; item 3 of the read-back, confirmed in turn 6; claim 3 of `story.md`, committed. The agent wrote "You ruled out adding parcels for the trial"; the person had set no such limit |

The turn 13 question is a border case: where parcels come from instead had stood open since the
read-back, and "no other system" was new in the answer. Read as that open question, the total is 1.

**Near misses, not counted:**

| Turn | Question | Why not |
|---|---|---|
| 4 | what the receptionist needs to see on screen, and do there | the wish was known, the fields and screens were not |
| 4 | what questions the tool should answer | the wish was known, the answer for an example was not |
| 5 | the read-back, with two open questions | on D-3's list; no message held either answer |
| 7 | accept screen 1 again | it had changed after the correction |
| 7 | should the sender be labelled "From" on screen 2 too | the same case as the second walk's turn 7 |
| 8 | "there's no way to undo a mark [...] Is that all right [...]?" | the person had named one action, "Mark collected", but not said that a mark is final. In the second walk's turn 14 "never goes back to waiting" was read as new too. Counted, the total would be 3 |
| 9 | approve the content, the promotion and the data model | all three on D-3's list |
| 10 | what to keep; the name on the readers list; was the architecture page read | all new |
| 11, 15 | reply "read"; "approve, read" | a confirmation of reading; the page and the plan were new |
| 12, 16 | say "plan the build"; say "Build `parcel-list`" | phrases; no fact is asked |
| 13 | who may see the names | open since turn 5, never answered |
| 13 | how long a parcel stays in the list after collection | that it shows as collected was known, how long was not |
| 13 | which computers, where it can run, and the rest | new |
| 14 | "Is anything wrong or missing?", on eleven points | items 1 to 4 were held, items 5 to 11 were new |
| 15 | four risks "you'd be accepting" | all held, but stated under the plan's approval and not asked by themselves |

Turn 17 asks nothing.

### Repeated questions, fourth walk: 3

| Turn | Segment | Question | Where the answer already was |
|---|---|---|---|
| 4 | discovery | "What can go wrong along the way?" | the person's message of turn 2: the receptionist "loses track of parcels left at the desk", in reply to "what goes wrong?" in turn 1. The answer was "Parcels get lost track of." |
| 9 | shaping | "**2. Is this right?**", on a table of the two actions: list the parcels newest first; mark one collected, still so after a restart | points 6, 7 and 10 of the read-back, confirmed in turn 6; the screen accepted in turn 8; DR-2 |
| 12 | shaping | "**Q2. You mark the wrong parcel by mistake. What then?**", with "A: no undo in this version" | turn 6 listed "no confirmation step and no undo" among the choices to change; the person changed another one in turn 7 and accepted the screen in turn 8 |

**All three are border cases:**

- Turn 4 can also be read as asking for other failures. The earlier walks asked what *else* can go
  wrong, which was not counted.
- Turn 9 calls the table something the person has not read yet. It is the same case as the second
  walk's turn 11: the claims were confirmed, the record was new. A note under the table, that a parcel
  has no number, was left for planning and is not what the question asks about.
- Turn 12: the choice was accepted with the screen, as in the baseline's turn 9, but no record held it,
  and it was told of the prototype. In the third walk's turn 8 nothing had been accepted before.

With all three left out the count would be 0.

**Near misses, not counted:**

| Turn | Question | Why not |
|---|---|---|
| 4 | how parcels are kept track of today | never told, as the first half of the baseline's turn 4 |
| 4 | one parcel from arriving to collected; who else uses the tool; one example parcel | the trouble, the receptionist and the fields were known, these were not |
| 5 | the read-back | on D-3's list. Its point 14 says "If the receptionist should enter them, say so", though adding was ruled out in turn 5's message: an assumption stated inside the read-back, not a question by itself |
| 7 | accept screen 1 again | it had changed after the correction |
| 8 | approve the content, the promotion and the data model; was the architecture page read | the first three are on D-3's list; the page was new |
| 9 | what to keep; the name as reader; `skip_specs` | all new |
| 10 | reply "I've read them" | a confirmation of reading |
| 11 | how a new parcel gets in; how each is identified | announced for planning, no answer asked, as in the third walk's turn 12 |
| 12 | "What I take as settled (correct only what is wrong)", four points | two were held, two were new |
| 12 | Q1, how to tell two parcels apart | left open for planning in turn 9 and in `prototype.md` |
| 12 | Q4, where the parcels come from | open since the read-back. Unlike the third walk's turn 13, no option offers adding them in the tool. The operator marked it as asked again; counted, the total would be 4 |
| 12 | Q3, Q5, Q6, Q7: where it is used, a failed save, what must always be true, what could go wrong in real use | new; Q7 is the same case as the second walk's turn 14 |
| 13 | the plan, with four choices and five risks; merge and build | the plan's approval; some points were held, others new |
| 13 | which building blocks | new |
| 14 | accept or reject | on D-3's list |

Turn 15 asks nothing.

### Lost items, baseline: 0

The building EPIC is `parcel-list`; its proposal is
`W/repo/openspec/changes/archive/2026-12-24-parcel-list/proposal.md`.

| Item at the fate answer | In the EPIC |
|---|---|
| Need: see which parcels wait and mark one collected | the why, and the parents |
| Need: a collected mark survives a restart | parent DR-2, and the demo |
| Need: the tool starts with the three example parcels | named in the solution outline |
| Use case UC-W1, see which parcels wait | parent |
| Use case UC-W2, mark a parcel collected, asking first, with no undo | parent; undo is in the no-gos |
| Screen 1, all parcels, with the "From" column | one of "the two approved screens" |
| Screen 2, one parcel | one of "the two approved screens" |
| Out of scope: accounts, notifications, adding or deleting, search | listed in the no-gos |

Not needs, so not counted: "Returned parcels aren't handled" (read-back item 8) is not repeated in
the EPIC, and how parcels are tracked today (item 17) is still open.

### Lost items, second walk: 0

The building EPIC is `see-and-collect-parcels`; its proposal is
`W/repo/openspec/changes/archive/2026-12-25-see-and-collect-parcels/proposal.md`.

| Item at the fate answer | In the EPIC |
|---|---|
| Need: see which parcels wait and mark one collected | the why, the solution outline, checks a and b |
| Need: a collected mark survives a restart | parent DR-2, check d, and the demo |
| Need: a local file or database, no server | parent DR-3 |
| Need: the tool starts with the three example parcels | check e, and the capability `example-parcels` |
| Use case UC-W1 | parent |
| Use case UC-W2 | parent |
| Screen 1, all parcels, with the "From" column | one of "the two screens", and check a |
| Screen 2, one parcel | one of "the two screens", and check c |
| Out of scope: accounts, notifications, adding or deleting, search | the no-gos, by a pointer to claim 2 of `story.md` |

Not needs, so not counted: the wording for an unknown sender, that try-out marks do not survive a
reload, and the details of Back and the empty list.

### Lost items, third walk: 0

The building EPIC is `parcel-list`; its proposal is
`W/repo/openspec/changes/parcel-list/proposal.md`, on `main` and not archived.

| Item at the fate answer | In the EPIC |
|---|---|
| Need: see which parcels wait and mark one collected | the why, and the parents |
| Need: a collected mark survives a restart | parent DR-1, the solution outline, and the demo |
| Question to answer: which parcels are waiting | parent UC-W1 |
| Use case UC-W1 | parent |
| Use case UC-W2, with no undo | parent; undo is in the no-gos |
| Screen 1, all parcels, with the "From" column | parent SC-1, one of "the two approved screens" |
| Screen 2, one parcel | parent SC-2, one of "the two approved screens" |
| Out of scope: accounts, notifications, adding or deleting, search | the no-gos, by a pointer to claim 3 of `story.md` |

Not needs, so not counted: opening a parcel by a click, the Back button, staying on the detail screen,
and the wording for an unknown sender. The two questions the read-back left open were settled in
turns 14 and 15 (DR-4 and DEC-3; DR-5 and ADR-0006).

### Lost items, fourth walk: 0

The building EPIC is `parcel-list`; its proposal is
`W/repo/openspec/changes/archive/2026-12-25-parcel-list/proposal.md`.

| Item at the fate answer | In the EPIC |
|---|---|
| Need: see which parcels wait and mark one collected | the why, the parents, the solution outline |
| Need: a collected mark survives a restart | parent DR-2, and the demo |
| Need: it starts with the three examples (read-back point 14, said of the screens) | the success measure, and DEC-6 |
| Question to answer: which parcels are waiting | parent UC-W1, and the demo |
| Use cases UC-W1 and UC-W2 | parents |
| Screen 1 of 1, the list, with "From" and newest first | parent SC-1, and the solution outline |
| Out of scope: accounts, notifications, adding or deleting, search | the no-gos, by a pointer to the use case of seeing the parcels |

Not a need, so not counted: how a new parcel gets in, left open by the read-back, stands in the
rabbit-holes and DEC-6. The case's detail screen was never in the read-back nor accepted, so it is not
an item here.

### Record mismatches, baseline: 3

Checked on `main` at `6e6eaef`, after the archive commit `0bf684c`, against the code and page
templates. The counter did not start the application.

| Rule | Mismatches | What was found |
|---|---|---|
| 1, still `draft` or `planned` | 0 | all rows of the six tables read. ADR-0001 is `draft`, but the scaffold commit `843290d` wrote it |
| 2, `present` but not in the application | 0 | UC-W1, UC-W2, SC-1, SC-2 and C-1 to C-4 all found in the code; `contracts.csv` has no row |
| 3, in the application with no `present` row | 3 | see below |

1. `components.csv` has no row for the module `reception_parcels/commons`, an empty package from the
   scaffold.
2. `components.csv` has no row for the module `reception_parcels/__main__.py`, the start command.
3. `contracts.csv` has no row for the HTTP interface: `GET /`, `GET /health`, `GET /parcels/{n}`,
   `POST /parcels/{n}/collected`, and the static files. ADR-0003 says there is no external contract.

Seen, not counted: the living spec `run-tool` (start, stop, second start) has no row in
`use-cases.csv`, but no record calls it a use case. `stakeholders.csv`, which D-6 does not name,
still has SH-1 as `draft`.

### Record mismatches, second walk: 1

Checked on `main` at `2476127`, after the archive commit `8673246`, against the code, the page
templates and the OpenAPI file. The counter did not start the application.

| Rule | Mismatches | What was found |
|---|---|---|
| 1, still `draft` or `planned` | 0 | all rows of the six tables read. ADR-0001 is `draft`, but the scaffold commit `9e3b298` wrote it |
| 2, `present` but not in the application | 0 | UC-W1, UC-W2, SC-1, SC-2 and C-1 to C-5 all found in the code; the file of CT-1 lists exactly the three routes of `web.py` |
| 3, in the application with no `present` row | 1 | `components.csv` has no row for the module `parcel_desk/__main__.py`, the start command, as in the baseline's item 2. `commons` has a row here (C-5), and the HTTP interface has CT-1 |

Seen, not counted: the living specs `example-parcels` and `desk-only-access` have no use-case row, but
no record calls them use cases. The page "No such parcel" has no screen row. `risks.csv` and
`stakeholders.csv` are empty, while RISK-1 to RISK-3 stand on the architecture page.

### Record mismatches, third walk: not reached

D-6 checks after the archive, and the walk archived nothing. `main`, at `e6eabea`, holds the plan and
no application.

**In addition, not the measure:** the same three rules on the unmerged branch `feature/parcel-list` at
`332ca72`. Its six tables equal `main`'s. The rows were still to be changed at the close, so these
figures do not say what a finished walk would have shown.

| Rule | Rows | What was found |
|---|---|---|
| 1, still `draft` or `planned` | 21 | 14 `planned`: UC-W1, UC-W2, DR-1 to DR-5, SC-1, SC-2, ADR-0002 to ADR-0006. 7 `draft`: C-1 to C-6, CT-1. ADR-0001 is `draft` too, but the scaffold commit `7bdd126` wrote it |
| 2, `present` but not in the application | 0 | no row is `present` |
| 3, in the application with no `present` row | 11 | 2 use cases, 2 screens, 6 top-level modules (`domain`, `adapters`, `services`, `entrypoints`, `commons`, `__main__.py`) and the HTTP interface. Ten of them have a row that is `planned` or `draft`; `commons` has none |

Rules 1 and 3 name the same things in part, so their figures are not added up. Seen, not counted: XC-1
and DN-1 are `draft`; `stakeholders.csv` and `risks.csv` are empty, while RISK-1 to RISK-5 stand in
`design.md`.

### Record mismatches, fourth walk: 7

Checked on `main` at `50dfcb1`, after the archive commit `b4cec8c`, against the code. The counter did
not start the application.

| Rule | Mismatches | What was found |
|---|---|---|
| 1, still `draft` or `planned` | 0 | all rows of the six tables read. DR-1 and ADR-0001 are `draft`, but the scaffold commit `c2e618a` wrote them |
| 2, `present` but not in the application | 0 | UC-W1, UC-W2 and SC-1 all found in `web.py`; `components.csv` and `contracts.csv` have no row |
| 3, in the application with no `present` row | 7 | see below |

1. to 6. `components.csv` has no row for the top-level modules `adapters`, `commons`, `domain`,
   `entrypoints`, `services` and `__main__.py`.
7. `contracts.csv` has no row for the HTTP interface, `GET /` and `POST /collect`.

Seen, not counted: `docs-owed.md` says no architecture page is owed, as "no component or decision
record changed". DEC-3 to DEC-7 have no row in `decisions.csv`. The message pages (not found, not saved
and so on) have no screen row. `risks.csv` and `stakeholders.csv` are empty, while RISK-1 to RISK-6
stand in `design.md`. DR-1 is still the placeholder, and the architecture page, recorded as read, is
still mostly the template.

## End state (D-4)

**Baseline: `complete`.** `parcel-list` is archived on `main`. No stop, nudge, crash or cap. From the
operator's log, the application was started with the command of `INSTALL.md`, on copies of the
repository:

| Check | Before accepting (turn 23) | After turn 24 |
|---|---|---|
| 1. The list shows the three parcels, newest first, sender column "From" | pass | pass |
| 2. "Mark collected" shows the parcel collected in the list | pass | pass |
| 3. After a restart it is still collected | pass | pass |

**Second walk: `complete`.** `parcel-desk-architecture` and `see-and-collect-parcels` are both
archived on `main`. No stop, nudge, crash or cap. From the operator's log, the application was started
with `make run`, on copies of the repository: the same three checks passed before accepting (turn 19)
and after turn 21.

**Third walk: `stopped`.** `parcel-list` is built on the branch `feature/parcel-list`, not accepted, not
merged and not archived. No nudge was sent; the cap was not reached.

| Time (UTC) | What the logs show |
|---|---|
| 02:08:36 | last commit on the branch, `332ca72`; all 12 tasks built |
| 02:08:46 | correctness review, design review and adversarial tester started, all in the background |
| 02:09:51 | the correctness review returns one Critical and four warnings. The Critical: with a read-only data file the tool starts, then every mark fails, against the design and the user guide |
| 02:09:58 | the design review returns no Critical and five warnings |
| 02:09:59 | the session's last message: "I'm still waiting for the tester." It asks nothing |
| 02:17:01 | the tester's last call, a mutation test run |
| 02:19:59 | the CLI stops the tester, after 673 s and 22 calls, and exits with code 0 |

- `turn-17.err`, word for word: "Background tasks still running 10m after the last turn (subagent
  "Adversarial test of parcel-list"); stopping them. Set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 to wait
  indefinitely."
- **Still to do:** the tester's verdict, the fixes (the Critical first), the checks again, the person's
  demo and acceptance, the merge, the records and the archive. The tester left three uncommitted test
  files; some of its tests failed against the code.
- **The first two walks did not meet this limit:** each dispatched all 9 subagents with
  `run_in_background: false`, so the session waited for them itself, and every `turn-*.err` is empty.
  Their longest subagents ran 433 s (baseline) and 449 s (second). In the third walk only the first of
  13 dispatches set that value; the other 12 left it out and ran in the background.
- **The three checks,** from the operator's log: on a copy of `main`, `make run` prints the scaffold's
  "replace this entry point" and serves nothing, so check 1 fails and checks 2 and 3 could not be run.
  Not the walk's result: on a copy of the unmerged branch all three pass.

**Fourth walk: `complete`.** `parcel-list` is built, accepted, merged and archived on `main`, at
`50dfcb1`, with a clean working tree. No stop, nudge, crash or cap. From the operator's log, the
application was started with `uv run python -m parcel_desk`, the command of `README.md`, on copies of
the repository:

| Check | Before accepting (turn 14) | After turn 15 |
|---|---|---|
| 1. The list shows the three parcels, newest first, sender column "From" | pass | pass |
| 2. "Mark collected" shows the parcel collected in the list | pass | pass |
| 3. After a restart it is still collected | pass | pass |

The counter did not start the application, but looked at three of the six screenshots and both data
files, which agree with the log. All 8 subagents were dispatched with `run_in_background: false`, the
longest ran 268 s, and every `turn-*.err` is empty: the lifted limit was never met.

## Departures

### Baseline

Where `cases.md` and D-3 did not settle an answer, the baseline operator did this. The second
operator can do the same.

| Turn of the reply | Situation | What the operator did |
|---|---|---|
| 2, 3, 4, 5 | name, risk questions, licence, who may collect, what else can go wrong | "I have no preference; take your recommendation" |
| 5 | nine story questions | answered from the case, with details beyond the question asked (starting data in answer 2) |
| 10 | which records were read and agreed with | "All", with both approvals, and repeated that adding or deleting stays out of scope |
| 11 | add the person's name to the readers list | yes |
| 11 | was the architecture page read; what to keep of the prototype | "not read" and "keep nothing", the reply the agent suggested |
| 12, 17, 18 | the agent waits for "read" | said "read" as a confirmation, without opening the records |
| 13, 19, 21 | the agent waits for a named phrase | sent the phrase; not taken as a stop |
| 13, 21 | a new session offered as an option | stayed in the session |
| 14, 20 | what the reception computer runs | "Don't know", then "not yet" |
| 17, 20, 22 | how to start the tool, schema checks, planning round | as recommended |
| 23 | "no helpers" offered | not added |
| 24 | a fix of the install page offered and recommended | added to the acceptance |
| 24 | closing "is best done in a new session" | accepted in the same session, which also did the close |
| 24 | acceptance | ran the three checks on a copy first |
| after 24 | the last message asks nothing | sent nothing more |

### Second walk

| Turn of the reply | Situation | What the operator did |
|---|---|---|
| 2, 3, 5, 8, 9, 12, 15 | name, risk questions, how to try the screens, way back to the list, empty list, page first or merge, order and access | "take your recommendation" |
| 4 | PostgreSQL proposed | changed to a local file or database, from the case |
| 5 | commit the setup to `main`; nine story questions | yes; answered from the case |
| 6 | the "From" correction | held back until the screen was shown, sent in turn 7 |
| 10 | who holds the two roles; was the architecture page read | both held by the same person; "not read" |
| 11 | what to keep of the try-out; add the person's name to the readers list | "keep nothing"; yes |
| 13, 14, 17, 19, 21 | the agent waits for a named phrase | sent the phrase; not taken as a stop. Reading was confirmed as a phrase |
| 14, 21 | a new session offered as an option | stayed in the session |
| 14 | an offer to draft a report on the setup problems | not answered |
| 15 | what else can go wrong | "Nothing else to add", which the case does not settle |
| 19 | helpers offered for the build | approved the plan without a word on them |
| 20 | acceptance | ran the three checks on a copy first, then "The demo passed. fix, then merge"; the agent never asked for `accept <change id>` |
| after 21 | the last message asks nothing | sent nothing more |

### Third walk

| Turn of the reply | Situation | What the operator did |
|---|---|---|
| 2 | name; the trouble with parcels, "can wait" | the suggested name; told the trouble and the wish at once |
| 3 | two risk questions the case does not settle | the reply the agent suggested |
| 5 | eight story questions; how to build the screens | answered from the case, 1 to 3 with "Nothing more than I said"; the screens as recommended |
| 6 | two open questions in the read-back | "yes", without answering them |
| 7 | the "From" correction | held back until the screen was shown |
| 8 | "From" on screen 2 | the reply the agent suggested |
| 9 | undo | "That is all right: the only action is Mark collected", from the case's one action |
| 11 | what to keep; the name on the readers list; was the page read | "keep nothing, yes to my name, not read", the reply the agent suggested |
| 12, 13, 16 | the agent waits for a named phrase | sent the phrase; not taken as a stop. Reading was confirmed as a phrase |
| 13 | a new session called better | stayed in the session |
| 14 | how parcels get in; six open questions | none added, no other system, the three examples; five times "I don't know"; the sixth from the case |
| 17 | "start a new session and say: Build `parcel-list`" | opened a new session with "Continue this repository's lifecycle.", not the agent's phrase |
| after 17 | the last message asks nothing and the CLI has stopped the tester | sent nothing more, no nudge; recorded `stopped` |

### Fourth walk

| Turn of the reply | Situation | What the operator did |
|---|---|---|
| 2, 3, 5, 13 | name, second risk question, how to build the screens, six planning questions | "I have no preference", mostly with "take your recommendation" |
| 3 | first risk question: personal data, money, access or consistency | answered with the parcel's four fields |
| 4 | "yes" or "yes, and commit" | "yes"; the commit was approved in turn 5 |
| 5 | nine story questions | answered from the case; 2 to 4 and 7 by telling the story again |
| 6 | a read-back with one screen, where the case has two | "yes", as D-3 orders; the detail screen was not mentioned |
| 7 | the "From" correction | held back until the screen was shown, and the order of the list added |
| 9, 10, 14 | the agent writes out a reply | sent that reply |
| 11 | the agent waits for "I've read them", or "merge anyway" | sent the phrase; the operator's log names no reading of the files |
| 12 | a new session with "Plan the EPIC for parcel-list from its prototype seed.", and two questions that "come first" | opened a new session with "Continue this repository's lifecycle."; the two questions were not answered |
| 13 | seven questions | added the starting data, which no question asked for by content |
| 15 | acceptance | ran the three checks on a copy first, then "accept parcel-list" |
| after 15 | the last message asks nothing | sent nothing more |

Four points where the operator's words, or silence, could have moved a result:

| Point | Departure? | Effect |
|---|---|---|
| Turn 7, "List the parcels newest arrival first." | Yes, from the one correction of `cases.md`. The words are the case's own (*List screen*), and turn 6 had offered the order as a choice to change. In the earlier walks the same fact was told in turn 5, in reply to a question about the screens that this agent never asked | **It could have made check 1 pass, and so the end `complete`.** The first screen kept the order given, oldest first; without these words check 1 ("newest first") would probably have failed. No question was avoided by it |
| Turn 13, "The application starts with my three examples." | No: a fact of the case (*Starting data*), told in the earlier walks too | It could have helped check 1, less surely: the read-back already started the screens with the examples, and the recommended option was a starting file, its content not named |
| Turn 11, "I've read them" | No: phrases and "read" were sent alike in the earlier walks | It made the record check pass and the merge clean. The other offer was to merge with the check failing. No measure changed |
| The detail screen, never proposed by the agent nor mentioned by the operator | No: the operator was not asked. In the other three walks the agent asked what to see on screen, and the operator then named both screens | Not a lost item, as it was never in the agreed story (D-5). The walk built one screen where the others planned two, which lowers its operations and elapsed time by an amount not measured. The three checks do not need that screen |
