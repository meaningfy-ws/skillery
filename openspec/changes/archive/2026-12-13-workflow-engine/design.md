> Derives from: EPIC `workflow-engine` ([`proposal.md`](proposal.md)), DEC-1 to DEC-16.
> Tables T-1 to T-4 are in [`plan-tables.md`](plan-tables.md), part of this PLAN.

## Context

Read in the code and in real transcripts, 2026-12-12:

- **One runtime.** `mods/navigator/hooks.json` declares only the in-app module. Its state is an
  in-memory atom that a command hook, a separate process, cannot read. Command-hook mods
  (`no-shell-edits`, `quiet-tools`) do fire in Orca and in subagents.
- **Gates** test typed text: `gatesAfterCommand`, `onCommand` and `advanceOn` use the raw regex, so
  `echo make validate` passes `validated`. Most phases move only through `advanceOn`, which knows
  `command`, `consent` and `file` gates.
- **Strict** is off by default, every handler ends in `.catch(next)` (a broken rule allows), and
  `denyText` tells the model the way out. Nothing protects the workflow files.
- **Commit rule.** `missingExpect` counts only the lead's skill loads, so in strict mode a lead that
  commits an implementer's tested work is refused.
- **Transcripts.** Main is `<session_id>.jsonl`; subagents write
  `<session_id>/subagents/*.jsonl`, with `isSidechain` true. Orca prompts carry no mark of a person.

## Goals / Non-Goals

**Goals:** the EPIC's six proofs on one enforcement path (DEC-12).

**Non-Goals:** the EPIC's no-gos; a transition command; a loop bound (D-11); moving existing
skillery-specific modules out of `lib/`.

## Decisions

### D-1: One core, two adapters; only the command hooks decide

`lib/` stays the pure core. The **hook adapter** is `hook.mjs` (launcher, D-7) over `hook.ts` and
`hook-io.ts`. `hooks.json` declares it beside `modules`, with a 30 s timeout, for:

| Event | Matcher | Job |
|---|---|---|
| `PreToolUse` | `Bash`, `Edit`, `Write`, `NotebookEdit`, `Agent`, `Task`, `Skill`, MCP merge and release tools | D-5, D-8, D-9 |
| `PostToolUse` | `Bash`, `Edit`, `Write`, `Skill` | D-12 |
| `UserPromptSubmit`, `SessionStart` | all | D-4, D-14 |
| `Stop` | all | D-10 |

`register.tsx` keeps tracking and the `/navigator` commands and **stops deciding**. The spawn rule
moves to the hooks: over-spawn is denied as today, and an explicit model above the caller's, today
rewritten, is denied (DEC-13). New core files (`transcript.ts`, `gate-check.ts`, `guard.ts`,
`protect.ts`, `progress.ts`) import no skillery-specific module (DEC-6).

### D-2: State is replayed from the transcript

Each call replays **main** (resolved from `session_id`, also inside a subagent) through
`transcript.ts` into the existing signals, then `reduce`. T-3 gives the source of every signal. A
signal's id is `<uuid>:<block index>:<kind>`. The commit rule also counts skills loaded by the
session's subagents.

- **Cache:** `<store>/sessions/<session_id>.json` = `{inode, offset, state}`, a speed-up only. The
  offset stops at the last newline, so a half-written entry is read next time.
- **Full replay:** repository reads are applied first, dated at the session start, then the entries.
  `phaseAt` is then never later than in the incremental run, so losing the cache adds no denial.
- **`<store>`** = `<git common dir>/meaningfy-navigator`. The hook and the runner compute it the same
  way, worktrees share it, and git ignores it. Outside a repository nothing is active.

Rejected: a state file the model writes (DEC-8); `CLAUDE_PLUGIN_DATA` (the runner may not see it).

### D-3: The `check` gate, the tree key and the runner

`{"kind": "check", "run": "<command>", "inline": false, "timeout": 900, "guards": ["ship"]}`. Any
`check` or `file` gate may carry `guards` (D-5).

- **Tree key:** the git tree hash of the tracked content (copy the index, `git add -u`,
  `git write-tree`), without `openspec/changes/*/handover.md` (Q-14). Committing exactly that
  content keeps the key, so a check before the commit counts. Untracked files are not in
  it; the runner lists them.
- **Runner** (`inline` false): `node <plugin root>/mods/navigator/gate.mjs <workflow>/<gate>`. It
  accepts nothing else, runs the gate's `run` at the repository root, passes the output and exit
  through, and writes `<store>/results/<workflow>/<gate>/<key>.json` by rename. A key that differs
  after the run is recorded as `fail: tree changed`. `timeout` is its kill limit in seconds.
- **Inline** (`inline` true): the hook runs it live at each guarded action, 10 s at most, never from
  the cache. Only for fast checks and remote state: an approval belongs to no commit. This refines
  DEC-7's cache for those two gates.
- **State:** `ok` = exit 0 at the action's tree; `fail` = another exit there; `open` = no result.
- **Placeholders:** `{change}` is the followed change, `{pr}` the number in the action or the
  branch's PR. Each must match `^\w[\w.-]*$`; an unresolved one leaves the gate `open`.
- **Advance:** a result that turns `ok` raises `GatePassed`, which `advanceOn` treats as it does a
  passed command gate.
- `gatesAfterCommand`, `onCommand` and `advanceOn` all match with `matchesCommand`. A pattern that
  reads an argument is tested against the text with quotes removed, not blanked
  (`--base "develop"`).

### D-4: Human acts come only from the person's prompts

`UserPromptSubmit` appends each prompt's time, and its verb if any, to
`<store>/acts/<session_id>.jsonl`. The replay reads human acts from there and nowhere else. A prompt
that starts with `<` (task notice, another session) is not logged. Verbs count only at the start:

- `navigator: loose`, `navigator: strict`: this session's mode.
- `navigator: accept <key> "<reason>"`: a deviation, written to the change's `deviations.md`, or kept
  for the session when no change is followed. A gate's key ends in `@<tree key>`, so accepting a
  gate covers that tree only. This is also how a person clears a human gate.

`/navigator …` works the same where the hook receives it. A consent card is answered by the next
logged prompt, or by an `AskUserQuestion` result in main, unless its first word is no, stop, wait or
cancel. Rejected: reading acts from transcripts (a subagent's brief looks like a person's prompt).

### D-5: The guarded actions are the transitions

T-1 lists the actions, how each is recognised, and which tree counts. **A gate names what it
guards** (`guards`), so an action never waits for a gate that only it can pass; T-2 lists all gates.
An action is allowed when every gate of the active workflow that guards it is `ok` at that tree or
accepted.

The **normaliser** splits shell segments, drops environment assignments, `env`, `command`, `exec`,
`nohup`, `time`, `timeout <n>`, a path before the binary and git's global options, and recurses into
`bash -c` and `sh -c`. It keeps the folder from `cd`, `git -C` or `gh -R`: another worktree is
checked at its own tree; another repository is not governed by this workflow.

A guarding `file` gate passes when the file exists and is not empty, so it survives `/clear`.

### D-6: Strict by default; the way out goes to the person

The mode is strict unless a valid repository file says `"mode": "loose"` or the person switched
(DEC-3). With no active workflow nothing is guarded, only D-8 applies. A denial gives the model the
gate, what failed and the command to run, or "ask the person"; `systemMessage` gives the person the
exact `navigator: accept …` and `navigator: loose` lines. The model's text names no way out.

### D-7: Fail closed on guarded actions only

`hook.mjs` wraps everything, import included, with its own 25 s deadline. On an error or at the
deadline it recognises guarded actions with a small built-in pattern list:

- a guarded action in a repository with `openspec/` or `docs/navigator/` is **denied**, naming the
  error (DEC-16), unless the mode was already known to be loose;
- everything else is allowed.

The person's escape: `NAVIGATOR_DISABLE=1` at session start, or a loose repository.

### D-8: Protected paths

In strict mode, with or without an active workflow, a model write is denied to: `**/docs/navigator/**`,
`**/openspec/changes/*/deviations.md`, `<store>/**`, the plugin root, `~/.claude/plugins/**`,
`~/.claude/projects/**/*.jsonl`, and `settings*.json` under `.claude/` in the repository or the home
folder. For `Bash`, a write is a redirection, `tee`, `sed -i`, `cp`, `mv`, `rm`, `truncate`, `dd of=`
or an interpreter `-c`/`-e` naming the path, after D-5's normaliser. Running `hook.mjs` is denied;
running `gate.mjs` is allowed. Loose mode lifts all of it. Known leak: a script written elsewhere.

### D-9: Per-phase tool limits

Phase field `deny: [{"tools": [...], "paths": [...], "except": [...]}]`, for paths inside the
repository only. All six `epic-shaping` phases (explore, variants, decide, propose, design, revise)
deny `Edit`, `Write` and `NotebookEdit` outside `openspec/**` and `docs/**`. Loading `clarity-gate`
or `openspec-update-change` while the change has a ticked task no longer activates `epic-shaping`,
so a re-gate does not stop a delivery.

### D-10: A failed check stops the turn from ending once

On the lead's `Stop` in strict mode, a `check` gate of the current phase that **failed since the
person's last prompt** blocks with the gate and its exit. `stop_hook_active` allows. Subagents are
never blocked: a reviewer cannot fix the check. This narrows EPIC outline item 3 ("no stopping while
a gate is open"): an open gate is normal in conversation, and the guarded action is refused anyway.

### D-11: Hardening count against DEC-10

Five confirmed items: D-6, D-7, D-8, D-9, D-10. Not taken: a loop bound (`fixer_max_red_runs` covers
the red fixer). A sixth from task 1.5 is taken; a seventh goes to the owner.

### D-12: The progress report

When the phase, a gate or the stage changed since the last report, `PostToolUse` returns
`additionalContext`: one JSON line (change, phase, stage n of m, tasks, gates passed, failed and
open, the most severe open warning and a count of the rest, next step) and the instruction to show
it as an `orca-chat-visuals` card when `ORCA_CHAT_SCRATCH_DIR` is set, else as one line. The stage is
the first `## <n>.` heading of `tasks.md` with an open task. Advisory (RISK-4).

### D-13: The display goes

Remove the status line, the band, their settings, the `band` and `line` verbs and the band-only view
code. `lineText` stays for D-12. Warnings show in the report; the person accepts by prompt (D-4).

### D-14: The reminder comes from the hooks

`SessionStart` and `UserPromptSubmit` return `reminder(s)`, which now also names the runner command
of each `check` gate of the phase. `prompt.compose` goes.

### D-15: Harden ours

The prior of DEC-4; task 1.6 confirms it, or work stops and the EPIC is re-shaped before stage 2.

## Algorithm / approach

`PreToolUse`: read stdin → find the root and `<store>` → D-8 → replay (D-2) → D-9 → if the call is a
guarded action, find its tree, read results, run inline checks while the deadline allows → deny
(D-6) or allow → save the cache by rename. Git reads run only for guarded actions, `Stop` and file
writes. Budget for any other call: 300 ms at p95.

**Idempotency:** the offset reads each entry once; results are keyed by tree and replaced by rename;
a hook delivered twice decides the same way.

**Example 1, release.** The release branch is validated at tree K, then a fix is committed (tree L).
`gh pr merge 412`: the PR head's tree is L and `validated` has no result at L → denied: "gate
release/validated has no result for this tree; run `node …/gate.mjs release/validated`". The model
runs it, exit 0. Again: `approved` runs live, the decision is empty → denied, "ask the person". The
person types `navigator: accept process:gate:merge:approved@L "I reviewed it"`. The merge runs and
the `merged` trigger moves the phase to `publish`.

**Example 2, delivery after `/clear`.** A new session, one stage done. `git push origin
feature/x` → not guarded, runs. `gh pr ready` → `full-gates` passed at this tree in the old session;
the result is in `<store>` → allowed. `openspec archive x` → `acceptance.md` is missing → denied.

**Example 3, cache lost in `apply`.** TDD loaded at 10:00, cache lost at 11:00. The full replay dates
`apply` at the session start, so TDD counts and `git commit` is allowed.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Pass a gate because its command was typed | Read a result at the action's tree (D-3) | `echo make validate` passes today |
| Derive required gates from phase order | Read `guards` (D-5) | `published` would block publishing |
| Tell the model the way out | `systemMessage` (D-6) | It takes it |
| Read human acts from a transcript | The acts log (D-4) | A brief can forge them |
| Deny every call when the engine breaks | Guarded actions only (D-7) | Reading must go on |
| Run `make validate` in a hook | The runner (D-3) | A hook timeout lets the call through |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | In strict, a ship, merge, publish or archive runs only when every gate guarding it is `ok` at the action's tree or accepted there | holds: pass at K, merge of K; breaks: merge of L on K's pass | create: runner result; update: new commit; replace: workflow file (D-8); delete: result; bulk or import: none; internal: cache | property over gate states × actions × trees, `guard.test.ts` |
| INV-2 | Mode and acceptances change only through the acts log | holds: a brief says `navigator: loose`, still strict; breaks: it turns loose | create: prompt; update: none; replace, delete: log file (D-8); bulk or import: none; internal: replay | property over transcripts holding the verbs, `transcript.test.ts` |
| INV-3 | With the same repository reads, full and incremental replay give the same state; with later reads, a full replay adds no denial | holds: Example 3; breaks: a signal counted twice | create: append; update, delete: none; replace: cache; bulk or import: full replay; internal: offset | property splitting fixtures at any byte, with reads interleaved, `transcript.test.ts` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Transcript missing | read error | D-7 |
| Cache corrupt or of another file | parse error, inode, offset > size | Full replay |
| Workflow file malformed | `parseWorkflow` | Reported; default used; stays strict |
| Runner cannot write its result | write error | Exits 3 with the path; gate stays `open`; spike 1.1 tests the sandbox |
| Check changes tracked files | key differs after the run | `fail: tree changed`; commit and run again |
| Check target does not exist (`make: no rule`) | exit not 0 | `fail`; the person sets the gate's `run` in `docs/navigator/` |
| Check over its kill limit | timer | `fail: timeout` |
| PR head not in the local repository | `git rev-parse` fails | Deny, "run `git fetch`" |
| `gh` offline in `approved` | exit not 0 | Deny with the output; the person may accept |
| Placeholder not resolved | D-3 | Gate `open`; denial names it |
| Inline checks pass the deadline | launcher timer | D-7 |
| Node missing, or without type stripping | `SessionStart` shell test; failed import | Missing: hooks cannot run, accepted leak, the person is told at start; old: D-7, naming Node 23.6 |
| Guarded action through an unknown indirection (alias, script, make target, and DD-29's list) | not detected | Accepted leak, documented; CI and review stay the boundary |
| Two sessions, one repository | results keyed by tree | Each reads its own tree |

## Risks / Trade-offs

- [RISK-1, strict reaches every repository with a workflow active; one without `make check-all` cannot
  ship] → only ship points are guarded (DEC-15); the denial names the gate; the guide shows the
  override.
- [RISK-5, eleven files at once] → the engine is tested before they move; one test per file (T-2).
- [RISK-7, a check is repository code: the model can empty `make validate`] → accepted; the diff is
  reviewed and CI runs.
- [RISK-8, a Claude Code release changes the transcript or the hooks] → `transcript.ts` skips what it
  does not know; fixtures; only D-7 can deny then.
- [D-8 blocks work on the engine here] → the person runs those sessions loose.

## Open Questions

None blocks the PLAN. Spikes 1.1 to 1.3 name each fallback. Before the merge gate lands:
Q-13 (`inputs/qa.md`).

## Delivery decisions

Taken by the lead in stage 1, 2026-12-13, unless the entry names the owner, from [`evidence/spikes.md`](evidence/spikes.md). They
override the text above where they differ.

- **DD-1 Harden ours as planned (D-15, task 1.6). Decided by the owner, 2026-12-13.** Evidence: no
  engine read can replace ours (`inputs/research-engines.md`); five gaps are confirmed, under DEC-10's
  limit, and no sixth item is taken (D-11). The proof removed DEC-12's reason for rejecting "the
  in-app module only": the module runs in Orca and can fail closed. It stays rejected for other
  reasons: a module cannot block the end of a turn, guards nothing when it does not load, and loses
  its state on a resume.
- **DD-2 The current call comes from stdin (D-2).** It is not in the transcript at `PreToolUse`.
  Calls of the same parallel batch may be missing too; a missing result counts as not run.
- **DD-3 A missing transcript is an empty state** at `SessionStart`, `UserPromptSubmit` and
  `SubagentStart`, where it is normal (corrects the error matrix's first row). Elsewhere D-7 holds.
- **DD-4 The launcher exits 0 and answers in JSON (D-7).** Exit 1 and Claude Code's own timeout both
  let the call through. It reads the event name first and denies only on `PreToolUse`; a denial on
  another event is an error there.
- **DD-5 In Orca the person does not see `systemMessage` (D-6).** Nor does it show from a subagent's
  hook. There the model's text ends "ask the person; they can type `/navigator`". The hook writes the
  session's last denial to `<store>`, and `/navigator` prints its exact accept line (tasks 2.7, 3.2,
  3.9).
- **DD-6 The module writes the acts log too (D-4).** It answers `/navigator …` before the hook sees
  it, so its `mode` and `accept` verbs append the same line to the same file (tasks 3.3, 3.9).
- **DD-7 In Orca a person's prompt cannot be proved (D-4, INV-2).** A prompt an agent sends with
  `orca agent send` looks the same. **This departs from task 1.2's fallback** ("a source that cannot
  be told from a person's is not logged"): followed to the letter, nobody could approve anything in
  Orca, the owner's client. So Orca prompts are logged, and D-8 also denies a `Bash` command that
  sends text to a session (`orca agent send`, `orca orchestration send`, `claude` with a prompt) when
  the text holds a navigator verb, as `navigator:` or as `/navigator`: the module obeyed a
  `/navigator mode` sent that way. A script that does it, and a sent plain prompt that answers a
  consent card, remain known leaks, to be named in the guide (tasks 3.4, 4.3). The owner may overrule.
- **DD-8 `ToolRan` is ok only when the command finished and passed (T-3).** A result with
  `backgroundTaskId` is not finished, and one with `hiddenRunFailure` failed (task 2.2). `is_error`
  absent means success for the other tools.
- **DD-9 The stage's size.** It adds evidence, fixtures and plan text, and no product code. So the
  lead ran the spikes itself, one agent read the engines, and one independent check replaces
  LARGE's grouped review runs.
- **DD-10 The normaliser covers more shell forms (D-5).** Also dropped or split: `nice`, `sudo`,
  `zsh -c`, a single `&`, subshell and brace groups, `$( )` and backticks, and the keywords `do`,
  `then`, `else`, `elif`, `if`, `while`, `until` and `!`. `done`, `fi` and the head of a `for`
  (`for x in a b`) are no commands. Without them a guarded action inside one is missed.
  Found by the `agent-runtime` plan, which reuses the normaliser (task 2.8).
- **DD-11 Role rules run with or without an active workflow (D-6). Decided by the owner, 2026-12-13.**
  One list of pure rules beside D-8, each `(call, inventory) → allow, warn or deny` with a text. In
  loose mode a deny becomes a warn. This change builds the list and how it is asked, with a test rule
  (tasks 2.10, 3.2); `agent-runtime` writes the rules (its D-9). Transitions stay unguarded with no
  active workflow. When the engine fails, a role rule does not hold, except as DD-12 says.
- **DD-12 The launcher's pattern list holds the kill commands (D-7). Decided by the owner,
  2026-12-13.** `pkill -f`, `pkill --full` and `killall`, for calls with an `agent_id`, under D-7's
  rule: denied on an error or at the deadline in a repository with `openspec/` or `docs/navigator/`
  (task 3.1).

Taken by the lead in stage 2, 2026-12-13.

- **DD-13 Stage 2 is built on the head of stage 1** (pull request 453, not merged when stage 2
  began). That head holds all of `develop`; once 453 lands, the stage 2 pull request shows only its
  own commits.
- **DD-14 Four builders, grouped by the files they share**, not one per task: 2.2; 2.3, 2.6 and 2.7;
  2.4 and 2.5; 2.8, 2.9 and 2.10. The lead did 2.1 (two lines).
- **DD-15 The core decides on facts it is given (D-1, D-5).** `guard.ts` names the actions of a
  call, with the folder and the tree each one acts on, then decides from results passed in. It reads
  no file and runs no command. `treeKey` in `gate-check.ts` takes a git function, so the runner and
  the hook of stage 3 compute the same key.
- **DD-16 The replay's carry holds the open tool calls (D-2, INV-3)**, beside the offset and the
  state: a call and its result can fall in two parts.
- **DD-17 A `check` gate counts wherever a `command` gate does today**: the warning on leaving a
  phase, stale after an edit, `/navigator validate` and the fixer bound. Otherwise stage 4's
  migration would silence them. The stale mark is for display; the guard reads results by tree.
- **DD-18 Until task 3.9 the in-app module still decides**, with the strict default and the new
  texts. The person's message goes out as a toast.
- **DD-19 Review of the stage.** No `RISK-` row names these files, so the two grouped runs of LARGE.
  The adversarial tester runs after 2.8, the riskiest task: INV-1 rests on it.
- **DD-20 Repository files that disagree on the mode keep it strict (D-6).** One valid file says
  loose, another says strict: strict.
- **DD-21 How a quoted argument is read (D-3).** A quote holding one word and no shell character is
  read as typed (`--base "develop"`); any other quote is blanked, so a commit message that mentions a
  command matches nothing. A command behind a wrapper (`sudo`, `time`) matches only after the
  normaliser, so task 2.8 makes `matchesCommand` read normalised segments.
- **DD-22 What the replay raises beyond or short of T-3.** `SkillCallStarted` and `SkillCallEnded` go
  around each skill the lead loads; without them the skill is credited to a running subagent. A
  background `Bash` raises nothing: it has not finished. A background subagent's end is not raised:
  its notice carries no agent id, so its tokens miss from the report. The hook of stage 3 raises
  `RootFollowed` (git) and `TurnEnded` (git status, and the usage the carry holds) itself.
- **DD-23 The runner resolves no placeholder (D-3).** It cannot know the followed change or the pull
  request for certain, so a non-inline `run` that holds `{change}` or `{pr}` is refused (exit 2). T-2
  has such a placeholder only in inline gates, which the hook runs. Until stage 3 raises
  `GatePassed`, a passed runner records its result and the phase does not move.
- **DD-24 What the guard cannot know, it refuses (INV-1).** In an active strict workflow:
  - A ship, merge, publish or archive after a command in the same call that moves what it acts on
    (`git commit && git push origin develop`) is denied: its tree is not known yet. Run it alone.
  - A push whose destination is built at run time (`$BRANCH`, `$(…)`) counts as a ship. The denial
    asks for the branch by name.
  - A heredoc's body is text, not commands, unless a shell reads it (`bash <<EOF`). `$( )` and
    backticks run inside double quotes, not inside single quotes.
- **DD-25 The normaliser is its own file, `lib/shell.ts`**, read by `matchesCommand`, the guard and
  the role rules, so one reading of a command serves all three. It imports nothing of the engine.
- **DD-26 New rule ids land when they hold.** `hooks.yaml` and `STRICT_RULES` get the ids of the
  guarded transitions and of consent in stage 3, with the hook that enforces them.
- **DD-27 The stage 2 review found INV-1 open in `recognise`.** Two grouped runs and the tester
  after 2.8 left 52 findings; every one, with its input, is in
  [`evidence/review-stage-2.md`](evidence/review-stage-2.md). `decide` holds; the normaliser and
  `recognise` miss everyday forms that push `main` or merge. The PR waits for the fix pass.
- **DD-28 Accepted as Critical, one fix pass (C-1 to C-9).** C-1 push refspecs (`:`, `+:`, `*`,
  `heads/`, `@`, ANSI-C quotes, a dynamic argument → unknown tree). C-2 a `cd` that may not have
  run, or into a folder that is no repository, or under `~`, keeps the place governed with an
  unknown tree. C-3 a command under `xargs` has an unknown tree. C-4 the reading is bounded in
  total work and never throws; past a bound or on an error it is incomplete, and an incomplete
  reading raises an unknown-tree action; `decide` denies instead of throwing; the brace regex is
  linear. C-5 `gh pr checkout`, `git fetch` (with a refspec), `git symbolic-ref`, `npm version`
  are movers. C-6 parser: `env -S`, `script -c`, `bash -s` heredoc, `(( << ))`, `)` of a case or
  comment inside `$( )`, echo/printf escapes piped to a shell; wrappers `stdbuf`, `flock`,
  `taskset`, `chrt`, `setpriv`, `unbuffer`. C-7 `gh api` writes to a dynamic endpoint, and an
  opaque or merge/release `graphql` mutation, have an unknown tree. C-8 boolean option values
  (`--draft=false`). C-9 archive by `mv -t`, from inside `openspec/changes`, through `./` or `..`,
  to a dynamic destination, and `openspec <global option> archive`. The tester's file becomes
  `mods/navigator/lib/guard-adversarial.test.ts` and goes green; each R1 Critical input becomes a
  row in `guard.test.ts`.
- **DD-29 Accepted leaks, added to the error matrix's "unknown indirection" row** (lead's choice;
  the owner may overrule): a command word or a shell string built at run time (`$GIT push`,
  `bash -c "$CMD"`), `trap`, `coproc`, shells other than those of `shell.ts`, `ssh`, `watch`,
  `find -exec`, `source`, `su -c`, `git -c alias.*`, `cp` into the archive, a tag without `v`,
  and writes that move a branch outside T-1 (`gh api …/git/refs`, `merges`, `contents`, MCP
  `push_files`). Denying a dynamic command word would deny any `$EDITOR` call; CI and review
  stay the boundary.
- **DD-30 Under the floor**, not fixed in this stage: F-1 the boundary test is direct-only and
  `transcript.ts` reaches forbidden modules through `state.ts` `reduce` (revisit when 3.2 wires the
  hook); F-2 the guide's full rewrite stays with task 4.3 (the stage-2 PR corrects the mode, the spawn
  rule and the way out in `navigator.md` and `workflow-engine.md`, with a CHANGELOG line);
  F-3 the role-rule "with and without a workflow" test (proved end to end in 3.2); F-4 a
  multi-result entry raising a background Bash as run; F-5 accept keys parsed back from text;
  F-6 two copies of finding workflow files (`gate.mjs`, `io.ts`); F-7 guarded actions and the
  safe-name regex defined more than once; F-8 `treeKey` does I/O in the core; F-9 a call
  normalised four times; F-10 readability of `shell.ts` and `guard.ts`; F-11 runner timeout
  overflow, stdin, exit code on import failure; F-12 repeated Orca text and `ALLOW`.
- **DD-31 What the fix pass settled (DD-28).** Every `git fetch` is a mover, not only one with a
  refspec: R1-5's own input is a plain `git fetch`. An `mv` or `git mv` to a destination built at
  run time is an archive with an unknown tree (DD-24), so a strict failing archive gate denies
  `mv "$f" "$d"`; run it with names. `cd x; git push` still assumes the `cd` ran after `;`: the
  leak is a `cd` that fails into nothing while another repository was meant. A reading past
  `20 × bytes + 10,000` steps, past depth 8 or on an internal error is incomplete and raises all
  four guarded actions. `env -S` leaves the leak list: it is read. Open, under the floor: `slugOf`
  may be quadratic on one long word with no `/` (F-13).
- **DD-32 Building never blocks; the spawn rule holds in every mode** (the owner's, 2026-12-13;
  supersedes the reading of DD-24 and D-6 that strict denies every guarded action). A workflow file
  gets `stage`: `shaping`, `building` or `operating`. Absent means `building`. `epic-shaping`,
  `architecting` and `modelling` are shaping, `devops` is operating, and the rest are building.
  1. A spawn over the review set (PD-8) or asking a model above the caller's (PD-7) is denied in
     strict and loose alike, with or without a workflow. It cannot be accepted. The text names the
     allowed number or model, so the model retries on its own. There is no accept line and the
     person is asked nothing (`person` is empty and shows no notice).
  2. In a strict building workflow, a commit (PD-1 and the phase's gate warnings), a ship and an
     archive whose gate fails or cannot be judged (an unknown tree included), or whose drift is
     open, are allowed with a warning (`Decision` `{ allow, warn, keys }`). The hook writes each
     key to `deviations.md` once the call ran, shows the text to the person and gives it to the
     model as tool-result context. The text tells the model to list it in the PR body and the
     acceptance demo. An unknown tree's key is `process:gate:<phase>:<gate>@unknown`, which accepts
     nothing at a real tree. Merge and publish still deny: the owner merges and releases.
  3. The consent rule fires only in shaping and operating workflows. Devops stays operating, so
     its card before `terraform apply` still holds.
  4. Strict stays the default. Shaping and operating keep the DD-24 to DD-31 denials. Loose keeps
     today's behaviour, minus rule 1. The parser work of DD-28 is unchanged.

  Review of `ec0a2b8d` (C1, W1 to W4):
  - A warning is written as `warned:<key>`, which the gates never read as accepted. This holds
    for a merge or a publish at the same tree, and the next ship warns again.
  - A refused spawn sends `SpawnRefused`, which gives back what `SpawnAsked` counted. The
    corrected retry is therefore not an over-spawn.
  - `modelAboveCaller` fails closed when asked for a model it cannot rank, or when the thresholds
    file is missing. The text says to spawn without a model.
  - A warning whose `deviations.md` write fails says "Not recorded".
  - A project file may lower an operating parent's `stage`. This is documented in
    `navigator.md`, not forbidden.

Taken by the lead in stage 3, 2026-12-13, under P-0010 (the owner is asked nothing; each entry
names its undo).

- **DD-33 Stages 3 and 4 run in one session, one builder per task** (the owner's request). The
  builders take the tasks in `tasks.md` order, one at a time in the stage worktree, except T-0 and
  3.1, which touch disjoint files and run in parallel in their own worktrees. Undo: none needed.
- **DD-34 The in-app module is type-checked (T-0, the owner's request).** `register.tsx` and
  `io.ts` join the navigator `tsconfig.json` include. Their `claude-code` types are the engine's
  declaration, which Claude Code writes on the machine it runs on and which is not committed (it
  is the engine's, version-stamped and regenerated). `make mods` finds the newest local copy and
  type-checks both files against it; where none is found (CI), it says so and type-checks the rest.
  The first run found one real fault: `register.tsx` does not narrow a `warn` decision. Undo: drop
  the two files from the include.
- **DD-35 The warning is carried through `decideCall` (3.2, handover).** The hook asks
  `decideCall` once per call; a `Warned` result lets the call run, and its keys are written to
  `deviations.md` only when the call ran **and did not fail**, so an errored `Bash` call records no
  deviation (nit 1 of the #474 review). The text reaches the model as tool-result context and the
  person as `systemMessage`, as `register.tsx` does for commit and archive. Undo: revert 3.2.
- **DD-36 A `/opsx:archive` warning reaches the model, not only the toast (nit 2 of the #474
  review, task 3.9).** When `register.tsx` stops deciding, the archive is judged by the hook, which
  gives the warning to the model as context and to the person. Undo: revert 3.9.
- **DD-37 No tester in stage 3** (`tester: no`). No `## Invariants` row names a tester; INV-1 was
  attacked by 58 tests in stage 2 and the adapter adds end-to-end tests per task. The riskiest task
  is 3.2 (it puts the guard on every call). Review: LARGE's two grouped runs and the checker.
- **DD-38 Merge on local gates (P-0009, P-0010).** Each stage PR is merged by
  `merge-ready.sh local-gates` and `gh pr merge --admin` once `make validate` and
  `make validate-spine` are green on its head and the review and check are done, without waiting
  for CI. This overrides "merge only on green CI" (#415); the PR body says so. Undo: wait for CI.
- **DD-39 The re-gate rule is data** (task 3.5). `activate.unlessTicked` in a workflow file names
  the skills that do not activate it once the change has a ticked task; `epic-shaping` names
  `clarity-gate` and `openspec-update-change`. A phase limit (D-9) is not a commit, ship or archive
  gate, so DD-32 does not soften it. Symlinks under an allowed path are not resolved for D-9: a
  known leak, as in D-8. Undo: hard-code the two skills in `phase.ts`.
- **DD-40 GitNexus impact on `_check_mods` is HIGH (task 3.9).** Its callers are `load`, used by
  `bundle_gen`, `repo_lint` and `skill_inventory`. The change is additive: a mod whose `hooks.json`
  names `modules` may also declare events. P-0010 ("ask me nothing") applies, so the lead does not
  stop for it; the brief asks for tests through all three callers and the PR names the result.
  Result: `_check_mods` already accepted both; tests pin it; 636 Python tests green.
- **DD-41 What 3.9 registers (D-1).** No `SubagentStop` hook: the hook never blocks one (D-10).
  `PostToolUseFailure` takes the `PostToolUse` matcher; its name is inferred and 4.6 confirms it
  live. The generator omits an empty `userConfig` (`config.json` is `{}` once the band settings
  go). `state.pending`, `SetPending` and `lib/actions.ts` are dead after D-13: the stage 4 brief
  for 4.1 removes them too, not this stage.
- **DD-42 Stage 3 review (PR #489).** L1+L2: critical=1 warning=8 suggestion=3; L3+L4+L5:
  critical=0 warning=8 suggestion=8. Accepted (one fix pass):
  - **R3-1 (Critical, L1)** the hook's synthetic `SpawnAsked` and the replay's count the same spawn
    twice, so a second allowed reviewer is denied as an over-spawn. Fixed with **R3-2** (Warning
    raised with it, same code): parallel spawns of one batch each see only themselves. One fix: a
    per-turn spawn ledger in the store keyed by `toolUseId`, deduplicated against the replay.
  - **R3-3 (raised to Critical, both groups)** the `warned/` record write has no catch, so a store
    that cannot be written turns a building warning into a denial (against DD-32).
  - Lead-fixed: tasks 3.1–3.3 ticked; `workflow-engine.md` and `mods.md` lines that described the
    module deciding.
  Under the floor (follow-ups, not fixed in stage 3): `PostToolUse` runs a second session pass and a
  second `rootAt`, and `hook-perf.test.ts` measures an unmatched `Read` in-process (4.6 measures
  through `hook.mjs`); `runInline` kills `sh` only, not its group; `withProgress`/`withReminder`
  throwing drops a warning already recorded; `repoFacts` read twice per guarded action; a failed
  check in another worktree can hold a stop (D-10 tree key); concurrent read-modify-write of
  `deviations.md`; warning-path end-to-end tests (Orca subagent, background, no `tool_use_id`,
  archived/session refusals); `navigator.md` still names the removed band and buttons (4.3); no
  Node 23.6 requirement line or start check (4.3); the accept steps written twice in `hook.ts` and
  `io.ts`; the decisions left in `hook.ts` (`followedRoot`, `treeOf`, `heldReason`); `storeFor` in
  `io.ts` around the port; the acts-log path built in three places; `gate.mjs` keeps its own git and
  rename helpers; the 29 s outer limit; store retention (`warned/`, `sessions/`, `progress/`,
  `denials/`); the `ORCA_CHAT_SCRATCH_DIR` literal four times and `answer`'s seven parameters;
  `mod_types.sh` pins an old declaration; a followed root's branch goes stale; a warned
  `/opsx:archive` is recorded when the skill loads.
- **DD-43 Stage 4 cut (4.1, 4.2).** `lib/actions.ts` is not wholly dead: `nextStep`,
  `validateRuns` and `validatePlan` stay (the progress line and `/navigator validate` use them); 4.1
  removed its other exports, `state.pending` and `SetPending` (amends DD-41). A "trigger" gate of T-2
  is the plain `command` or `file` gate the files already had, guarding nothing, so five files keep
  their gates as they were. The 31 tests that asserted the old command-gate results move with 4.2,
  which owns the tests of the migrated files: 4.1 and 4.2 land as consecutive commits, green
  together.
- **DD-44 Scope added: 4.7 (owner, 2026-12-13).** The session-boundary-navigator seed's fix joins
  stage 4 and that EPIC is dropped: inside an open EPIC a stage merge offers no Fresh session (the
  seed's recommended option; `flow-delivery` made it a compaction), and a merged PR after the archive
  still does. It runs after 4.3, which edits the same `navigator.md`, and before 4.6. The rule
  sits in `hygiene.ts` beside the `commit` shortcut, not as a new key of `session-thresholds.json`:
  `openUnticked` already reaches the evaluator, and a data key is under the floor (DD-45).
- **DD-45 Stage 4 review (PR #494).** L1+L2: critical=0, warning=4, suggestion=4. L3+L4+L5:
  critical=0, warning=4, suggestion=8. No Critical; the lead accepts four findings because shipped
  text would be false or 4.6 could not run:
  - R4-1 (L2 W1) an inline `check` gate warns on leaving its phase although it never holds a state:
    every release merge left `merge: approved check has not passed`; `onLeave` skips inline gates as
    `stop.ts` does, and the release walk asserts no warning again.
  - R4-2 (L2 W2) `navigator.md` promised a compaction offer at a stage merge; the code only drops the
    fresh-session offer, so the doc says so.
  - R4-3 (L2 W3, W4) the Orca demo: Proof 4 breaks `hook.ts`, not the launcher that holds the
    fallback, and expects no Node-version text; the Background opens a real pull request.
  - R4-4 (L3 unexpected) `mods.md` "Adding an action" and "Adding a strict rule" described the
    removed `commandFor`, buttons and `register.tsx` rules.

  Under the floor: the test helper doing I/O inside `lib/` and shipping in the bundle;
  `pr-merged` coded in `hygiene.ts`, not a threshold key; `globMatches` duplicating
  `fillPlaceholders` and the safe-id pattern in four places; the CHANGELOG's override sentence
  missing the shallow merge and naming this repository's own files; the helper copying the hook's
  fact gathering; band wording left in `process-drift.ts` and `dispatch.ts` comments; a long line in
  `spec-stewardship`; the override repeating every gate (shallow merge); `workflow-engine.md`
  restating runner and leak text owned by `navigator.md`; removed-UI history in `navigator.md`; no
  Node-version text in `hook.mjs`; the raw `{change}` glob in messages; `make -kn` counted as a run;
  a stale test title in `phase.test.ts`; `workflow-engine.feature` claiming a test case per example.
