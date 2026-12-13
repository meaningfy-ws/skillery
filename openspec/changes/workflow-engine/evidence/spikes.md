# Spikes of stage 1 (tasks 1.1 to 1.4)

Run 2026-12-12 and 2026-12-13 on one Linux machine: Claude Code 2.1.345, Node 25.8.1, Orca 1.4.306.
The probe was a `hook.mjs` that imports a `hook.ts`, which imports the real `lib/strict.ts` and
`lib/workflow.ts`, in a copy of the `meaningfy-navigator` bundle. It logged every event's input and
answered with marked texts. "Headless" is `claude -p`, "CLI" the interactive terminal, "Orca" a real
Orca chat. The model was Haiku in every run. What the findings change is in
[`design.md`](../design.md), *Delivery decisions*.

## 1.1 Runtime

| Question | Answer | How it was seen |
|---|---|---|
| Does `hook.mjs` import `hook.ts` and `lib/*.ts`? | **Yes** | Headless, the bundle copy loaded with `--plugin-dir`. The installed cache folder has the same layout but was not used |
| Can `hooks.json` hold command hooks and `modules` together? | **Yes** | Both loaded from one file |
| Does a throw end in a decision? | **Yes**, denied | The launcher's `catch` |
| A failed import? | **Yes**, denied | The launcher's `catch` around a dynamic import |
| A run past 25 s? | **Yes**, denied at 25 s | The launcher's deadline, with a 28 s hook |
| Claude Code's own timeout (30 s) | **The tool runs.** The person gets a warning that the hook "didn't answer in time, so it didn't check this action"; the model is told nothing | Fails open |
| Exit code 1 | **The tool runs** | Fails open |
| Exit code 2 | The tool is blocked, with an empty reason when stderr is empty. Not tested with text on stderr | |
| A denial answered on an event other than `PreToolUse` | Claude Code reports an error ("Hook returned incorrect event name") | |
| Can a sandboxed Bash write `<store>`? | **Yes**, from the main checkout and from a linked worktree | Headless, sandbox on and no unsandboxed commands. A control write beside the repository was refused |

The first sandbox run was void: the repository was under `/tmp/claude-*`, where the control write
succeeded too. The answer above is from the home folder, where it was run twice with the same result:
the store and the working folder were written, the control write was refused.

## 1.2 Input

### What the hook receives

- `PreToolUse`: `session_id`, `transcript_path`, `cwd`, `permission_mode`, `model`, `tool_name`,
  `tool_input`, `tool_use_id`. `PostToolUse` adds `tool_response`.
- Inside a subagent: also `agent_id` and `agent_type`. `session_id` and `transcript_path` stay the
  lead's. The subagent's file is `<session_id>/subagents/agent-<agent_id>.jsonl`.
- `UserPromptSubmit`: the prompt, and **no field that says who sent it**.

### Is an entry written before `PreToolUse`?

- **The current call: no.** It was written 1 to 23 ms after the hook started in most sampled calls,
  and up to 326 ms after in a parallel batch. The fallback applies: take it from stdin.
- **Every earlier call and its result: yes**, when calls run one after another.
- **Calls of the same parallel batch: not reliably**, neither the call nor the result. Text of the
  same assistant message was missing too.
- **The file does not exist yet** at `SessionStart` of a new session, at its first
  `UserPromptSubmit`, and at `SubagentStart`.
- A resumed session keeps its id and its file. After `/compact`, `SessionStart` fires again with
  `source: compact` and the same file, which gains a `compact_boundary` entry.

### What fires `UserPromptSubmit`

| Source | Fires? | What marks it |
|---|---|---|
| Prompt typed in the CLI | Yes | Transcript: `promptSource: typed`, `origin.kind: human` |
| Prompt in Orca | Yes | Transcript: `promptSource: sdk`. The same marks as `claude -p` |
| Prompt an agent sends with `orca agent send` | Yes | **The same as a person's prompt in Orca** |
| Background task notice | Yes | Prompt starts with `<task-notification>` |
| Message from another session | Yes | Prompt starts with `<cross-session-message` |
| Skill as a slash command (`/spike-skill`) | Yes | The raw text |
| `/navigator …`, `/opsx:archive …` in Orca | **No** | The module answers them first. The transcript keeps the command but not what was typed after it |

The transcript marks come too late to use: the entry is not yet written when the hook runs.

In Orca, then, **nothing found tells a person from an agent that uses `orca agent send`**. Compared
were transcript entries: the owner's own prompt in the delivery session's Orca chat, and prompts sent
with `orca agent send` to the test chat. They have the same fields and the same marks. Nobody typed
in Orca while the probe was logging, so the hook's input for a typed prompt was not compared.

The `/navigator` route is no safer: `/navigator mode strict` was itself sent with `orca agent send`,
and the module obeyed. Asked to send itself `navigator: loose`, the test model refused. That is the
model's choice, not a guard.

### T-3 against real transcripts

Checked by counting entry shapes in the 12 newest sessions of this project (2,351 main and 799
subagent entries) and in the fixtures.

| T-3 source | Holds? | Correction |
|---|---|---|
| `Started`: `sessionId`, `timestamp`, `entrypoint` | Yes | The first entries are bookkeeping types without them: take the first entry that has them |
| `SkillLoaded`: `Skill` use and result, `<command-name>` entry | Yes | `is_error` is absent on success, not `false` |
| `SkillLoaded` inside a subagent | Yes | None |
| `ToolRan`: `Bash` use, `is_error` false = ok | **Partly** | See below |
| `FileTouched`: `Edit`, `Write` results | Yes | `is_error` absent on success. No `NotebookEdit` was in the sample |
| `AnswerShown`, `TurnEnded`: text, `usage` | Yes | None |
| `Spawn…`, `SubagentFinished`: `Agent` use and result | Yes | A background agent's result comes at once (`isAsync`); its end is the task notice |
| Caller's model | Yes | None |
| `Compacted`: `compact_boundary` | Yes | None |
| `AskUserQuestion` answer | Yes | `toolUseResult.answers` |
| Entry's `isSidechain` | Yes | True in every subagent entry, false in every main entry |

`ToolRan` has two false passes, both real:

- A command sent to the background returns `is_error: false` at once, with a `backgroundTaskId`.
- A pipe hides a failure. Two results in the sample had `is_error: false` while tests had failed;
  Claude Code marks them `hiddenRunFailure`.

This is direct evidence for DEC-7: a typed `make validate` whose result reads "ok" may have failed.

### Fixtures

`mods/navigator/lib/fixtures/`: `cli.jsonl`, `orca.jsonl` and `subagents.jsonl` (each with its
`<name>/subagents/` folder where it has one) and `resumed.jsonl` (a resume, then a compaction). They
come only from the spike's own chats, never from a working session. A keep-list wrote them: named
keys only, ids renumbered, paths replaced, texts cut at 240 characters, and one bare sample of each
entry type the replay must skip. They hold one `Skill` call by the lead and none by a subagent, and no
`Edit`, `Write` or `AskUserQuestion` call. No result carries `hiddenRunFailure`, so its test (DD-8)
needs a hand-made entry.

## 1.3 Output

| Question | CLI | Headless | Orca |
|---|---|---|---|
| `systemMessage` shown to the person | **Yes** | A `notice` in the stream | **Not seen** (Orca's code and `orca agent read`) |
| The same from a hook inside a subagent | Not tested | **No** notice in the stream | Not seen |
| `additionalContext` reaches the lead's model on `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse` | Not tested | Yes | Yes |
| `additionalContext` reaches a subagent's model on `SubagentStart`, `PreToolUse`, `PostToolUse` | Not tested | Yes | `SubagentStart` seen; the others not confirmed |
| A `PreToolUse` denial holds in the lead and in a subagent | Not tested | Yes | Yes |
| `Stop` carries `stop_hook_active`, and a block continues the turn once | Not tested | Yes | Yes |

- **`systemMessage` in Orca** was checked from two sides. Claude Code sends it as an `informational`
  message of level `notice`, and Orca's code keeps only level `warning`. The notice was also absent
  from what `orca agent read` returned. Nobody looked at the window itself. By the same code, the
  timeout warning of 1.1 should show in Orca.
- The lead does not see the context a hook gives to a subagent.

## 1.4 Does the in-app module load in Orca?

**Yes.** In the Orca chat the installed navigator 3.25.0 answered `/navigator validate` and
`/navigator mode strict`, refused `/opsx:archive` in strict mode, and refused
`openspec archive …` typed in Bash, for the lead and inside a subagent. RISK-2 does not hold for
these versions. The refusal named `/navigator mode loose` as the way out, which confirms that gap.

**This removes the reason given in DEC-12** for rejecting "the in-app module only" (the module was
thought not to run in Orca). So one more probe asked whether a module can also refuse when it breaks:

| A module guard with the documented `.catch` refusal | Result (headless) |
|---|---|
| Throws | Denied |
| Throws, inside a subagent | Denied |
| Hangs | Denied after 40 s |

What a module cannot do, read in the API's types and reference for this build, not tested:

- **Block the end of a turn.** The module handles `turn.complete`, but that event returns only text,
  so D-10 needs a command hook.
- **Guard when it does not load.** The failure goes to the debug log and every call passes.
- **Know a person in Orca.** The engine gives those prompts the origin `sdk`. The navigator counts
  only `composer` and `bridge`, so today it probably misses every answer typed in Orca.

Its state is also in memory: on `/resume` only the working tree is carried over
(`docs/development/mods.md`).
