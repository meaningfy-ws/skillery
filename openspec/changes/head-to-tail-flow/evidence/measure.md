# Measured walks (D-5, D-6)

The walk's turns are in [`walk-baseline.md`](walk-baseline.md), the case in [`cases.md`](cases.md).

## Setup

W is `~/walks/head-to-tail/baseline`; nothing in it is in git here.

| Item | Baseline |
|---|---|
| Pin | `8c5c9bd629f3712e5c96875e148092db0e8dae54` (D-10) |
| Model, from the stream's init | `claude-sonnet-5-6` in all 24 turns; no MCP server; permission mode `auto` |
| Models of the 9 subagents | `claude-sonnet-5-6`, but `claude-opus-5-6` for the code reviewer, which the walk's agent dispatched with model `opus` |
| CLI, from the stream's init | 2.1.358 in all 24 turns. `machine-before.txt` shows 2.1.356: the CLI updated itself before turn 1. A copy of the binary used is kept at `~/walks/head-to-tail/claude-2.1.358` for the second walk |
| Other tools (`machine-before.txt`) | node v25.8.1, uv 0.13.5, docker 29.10.2, compose v5.8.1, openspec 2.4.1 (the walk installed 2.4.2 for itself) |
| Sessions and turns | 1 session, 24 turns, each with exit code 0 |
| Session transcript | `~/.claude/projects/-home-lps-walks-head-to-tail-baseline-repo/5c208158-4822-4876-bfea-7b8b7b3dc188.jsonl` |
| Subagent transcripts | 9 files in the folder `5c208158-4822-4876-bfea-7b8b7b3dc188/subagents/` beside it |
| Stream, messages, times | `W/logs/turn-NN.jsonl`, `turn-NN.msg`, `turns.tsv` |

The command of each turn, from `W/bin/say.sh`, run in `W/repo` (`$L` is `W/logs`):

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
- `resume` is empty in turn 1, then `--resume <session>`.
- `plugins` is `--plugin-dir` for each of `W/plugins/meaningfy-core`, `meaningfy-architecture` and
  `meaningfy-building`.

## Machine during the walk

**Elapsed was measured on a loaded machine, by the owner's decision D-14.** Every elapsed figure
below carries the mark † for that. From `W/logs/machine-load.log`, one sample a minute:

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

**The second walk finds things the baseline left on the machine** (D-28), which favours its elapsed
time. The baseline downloaded a Chromium build into the shared `~/.cache/ms-playwright`
(`chromium-1255` and `chromium_headless_shell-1255`, 2026-12-24 22:28 UTC), and `HOME` is the
machine's in both walks, so the package caches of uv and npm are shared too.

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

## Results

| Walk | Segment | Elapsed † | of which pauses | Operations | Repeated questions | Lost items | Record mismatches |
|---|---|---|---|---|---|---|---|
| baseline | setup | 225 s | 22 s | 58 | 0 | | |
| baseline | discovery | 191 s | 37 s | 60 | 1 | | |
| baseline | fate | 52 s | 13 s | 15 | 1 | | |
| baseline | shaping | 642 s | 67 s | 161 | 1 | 0 | |
| baseline | build | 1638 s | 41 s | 347 | 0 | | 3 |
| **baseline** | **total** | **2747 s** | **180 s** | **641** | **3** | **0** | **3** |

An empty cell means the measure is not taken in that segment. Segment figures are rounded, so they
can differ from the total by a second.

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

## End state (D-4)

**Baseline: `complete`.** `parcel-list` is archived on `main`. No stop, nudge, crash or cap. From the
operator's log, the application was started with the command of `INSTALL.md`, on copies of the
repository:

| Check | Before accepting (turn 23) | After turn 24 |
|---|---|---|
| 1. The list shows the three parcels, newest first, sender column "From" | pass | pass |
| 2. "Mark collected" shows the parcel collected in the list | pass | pass |
| 3. After a restart it is still collected | pass | pass |

## Departures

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
