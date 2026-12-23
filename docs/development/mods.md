# Mods — the developer guide

A **mod** is the fifth artifact type (see [`governance.md`](governance.md)): a Claude Code hooks
module that watches session events, runs commands a person could type, or denies a command. It carries no method. Every rule, threshold and
phase list it uses is a data file in the skill that owns it, read at run time.

A mod is a hooks module in one of two forms. An **engine `modules` mod** has a `hooks.json` that
names `modules`, plus `config.json`, `types.d.ts` and `register.tsx`; it may carry command hooks as
well. A **plain command-hooks mod** has only a `hooks.json` with command hooks, and whatever scripts
it runs.

skillery has six mods. `navigator` is the modules mod, and it also carries command hooks; people
install it through the `meaningfy-navigator` bundle, and the user guide is
[`docs/bundles/meaningfy-navigator/navigator.md`](../bundles/meaningfy-navigator/navigator.md). The other five are plain:
[`no-poll-loops`](#no-poll-loops), [`no-shell-edits`](#no-shell-edits) and
[`quiet-tools`](#quiet-tools) and `rules-first` (all in `meaningfy-core`; [`hooks.md`](hooks.md)
describes `rules-first`), and [`lawyer-refusals`](#lawyer-refusals) (`meaningfy-legal`). This page is for whoever changes
them; the sections up to *Events and signals* describe navigator. The design it follows is the PLAN
of the `workflow-engine` change (`openspec/changes/archive/2026-12-13-workflow-engine/design.md`), which builds on the
`navigator` change (`openspec/changes/navigator/design.md`); this page points to them and does not
restate them.

## Two runtimes

Navigator runs in two places at once, from one `hooks.json`:

| Runtime | Declared by | Does |
|---|---|---|
| **Command hooks** | the `hooks` entries of `hooks.json`: `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `UserPromptSubmit`, `SessionStart`, `Stop`, each running `node hook.mjs` (30 s) | decide: allow, warn or deny a call, remind the model, hold a turn, write the progress report |
| **The in-app module** | `"modules": ["./register.tsx"]` | track the session (events become signals) and answer the `/navigator` commands; it decides nothing |

The command hooks work in the terminal and in the desktop app alike. Only they refuse. The in-app
module needs the engine's `claude-code` declaration to type-check (see *Checks*). Both read the same
`lib/`, so a rule has one home. The command hooks do not keep the state in memory: each call replays
the session's transcript into the same signals (design D-2), and a cache in the repository's git
folder only saves time.

Node 23.6 or later runs `hook.mjs` and `hook.ts`, because they are TypeScript that Node runs
without a flag. The launcher is plain JavaScript so that a failed load can still deny a guarded
action (design D-7).

## Structure

```
mods/navigator/
  hooks.json      command hooks (hook.mjs, which decides) beside "modules": ["./register.tsx"]
  hook.mjs        the launcher: plain JavaScript, one deadline, a built-in fallback when the rest fails to load
  hook.ts         the hook adapter: `main(input)` turns one hook event into the JSON to print; asks lib/, decides nothing itself
  hook-io.ts      the adapter's I/O: files, git, gh, processes; lib/ never imports it
  tree-key.ts     `treeKey`, the one gate function that touches the file system; kept out of lib/ so the in-app module stays free of `node:` imports
  gate.mjs        the gate runner, `node gate.mjs <workflow>/<gate>` (design D-3)
  config.json     the settings, rendered into the bundle's plugin.json as userConfig ({} for none)
  types.d.ts      the $.state contract (interface PluginState); self-contained, no imports
  register.tsx    tracking: events → signals → reduce → state; the /navigator commands; decides nothing
  io.ts           register.tsx's I/O half (files, git, the engine); imports only `claude-code` and relative files, never hook-io.ts (the engine refuses `node:` imports)
  tsconfig.json   strict type check of lib/ and the files above
  tsconfig.no-engine.json  the same without register.tsx and io.ts, for a machine with no engine declaration
  lib/*.ts        the pure core: no I/O, tested by the *.test.ts beside them
```

The split is the whole testing strategy. **`lib/` is the pure core**: plain TypeScript that runs
under Node, so `make mods` tests it without Claude Code. The two adapters sit on it and share it.
`hook.mjs` loads `hook.ts`, which reads through `hook-io.ts` and asks `lib/` for every decision
(`guard.ts`, `strict.ts`, `protect.ts`, `gate-check.ts`, `progress.ts`, `transcript.ts`). A file in
`lib/` imports no I/O module and no skillery-specific path (design D-1); `hook.ts` and `register.tsx`
both import from it. `register.tsx` and `io.ts` pass `$` only to functions declared at the top of a
file (an engine rule). It reads files, runs git and hooks events; it turns what it sees into
*signals* and hands them to `reduce` in `lib/state.ts`, the only writer of the state.

### Working on the engine

- A rule or a decision goes into `lib/` as a pure function with its test beside it; the adapters
  only gather the facts it asks for and print what it returns. If a change makes `hook.ts` decide,
  move the decision to `lib/`.
- `hook.mjs` must stay loadable when `hook.ts` is not: it imports nothing from `lib/`, and its list
  of guarded actions is a deliberately coarse copy (design D-7). Change the list and the real
  recogniser together.
- Run `make mods` after any change here. It runs the `lib/` and top-level `*.test.ts` files under
  Node (`--experimental-strip-types`), the `*.test.mjs` files, and the type check (see *Checks*).
  `hook-spawns.test.ts`, `hook-stop.test.ts`, `hook-reminder.test.ts`, `hook-adapter.test.ts` and
  `hook-perf.test.ts` run the adapter end to end; `gate.test.ts` runs the runner.
- A workflow file's gates have a test per default file (`lib/*-workflow.test.ts`) that pins what is
  refused and what is allowed.
- Edit `mods/`, never the copy under `bundles/`; run `make bundles` after.

## State contract

`lib/state.ts` holds `NavState`, the `Signal` union and `reduce(state, signal)`. Each signal has an
id (`tool_use_id`, `agentId`, a turn id); a signal whose id was already seen leaves the state
unchanged, so an event delivered twice is harmless. The whole state is one session atom keyed by
the plugin's name (`meaningfy-navigator.state`). Its types live in `types.d.ts`, which the engine
requires to be self-contained; `lib/state.ts` imports them from there.

What the atom holds beyond the change, the phase and the warnings (the decisions are D-1 to D-4 of
`openspec/changes/navigator-follows-the-work/design.md`, amended by its delivery log):

| Field | Holds |
|---|---|
| `root` | the lead's working tree: `path` (its toplevel), `common` (`git rev-parse --git-common-dir`, absolute) and `branch`; `null` outside a repository. Every repository read uses it, never `$.session.repo()` |
| `lastChangeId` | the change last followed; an archived change is matched only when its id equals it, and a new id is a hand-off |
| `mergedBranches` | branches `gh pr view` answered `MERGED` for, this session |
| `skillCalls` | `Skill` tool calls in flight, with their `agentId` (`null` for the lead) |
| `pendingSpawns` | `agent.spawn` calls not yet resolved: an array, one entry per call, matched by its `toolUseId` |
| `subagents[]` | one entry per subagent; `rootPath` is its own working tree (from `$.session.cwd()` in its first tool call), `skills` the skills loaded in it |
| `turnEvents[]` | skill, tool and spawn events, each with its `agent` (`main` or the id), for the unused check |

`revive` keeps an older atom readable: it checks each field's shape and backfills the new ones.
`/clear`, `/resume` and `/branch` carry `root` into the new session's atom; nothing else is
carried. `root` changes only through `RootFollowed` (a lead edit in another worktree of the same
`common`, the branch re-read at a main turn's end, or the fall-back when the tree is gone); with
`root: null` an edit never adopts a repository.

## Bundling

A mod is declared in exactly one bundle of [`bundles.yaml`](../../bundles.yaml) under `mods:`,
several plain (hooks-only) mods and at most one modules mod per bundle. `make bundles` then
renders, for that bundle:

- `mods/<name>` — a copy of the mod's folder (the engine refuses a hooks module or a types file
  behind a symlink), compared byte for byte by the gate, so edit `mods/`, never the copy;
- `data/` — symlinks to the skill assets the mod reads (workflow files, session thresholds);
- `.claude-plugin/plugin.json` — with one `hooks` entry per mod, in `bundles.yaml` order, and
  `types` and `userConfig` when the bundle's modules mod has a `types.d.ts` and a `config.json`.

The generator requires `hooks.json` of every mod, and `config.json`, `types.d.ts` and
`register.tsx` only when `hooks.json` names `modules`. A mod may carry both command hooks and
`modules` (navigator does). `config.json` may be `{}`, and then the plugin declares no `userConfig`.
Only a modules mod gets `data/`. A mod's `*.test.mjs` and `*.test.ts`, and any `fixtures` folder,
do not ship, and the byte comparison skips them.

The mod reads its data only under `${plugin root}/data/`, which is the same path in development and
after install. That is the modules mod's seam. A plain mod has a second one: it may read
`${plugin root}/skills/<owner>/` when the owner skill is in the same bundle (`rules-first` reads
`skills/rulebook/assets/` and `scripts/`, and `meaningfy-core` carries `rulebook`). It reads no skill of
another bundle, which may not be installed. Nothing checks this yet; a reviewer does.

## Workflow files

A workflow file is JSON: the phases of one activity, the skill that owns each phase, the skills
expected to run (`by: "commit"` or `by: "exit"`), the gates, and, for epic-delivery, the review set
per appetite. The schema is the `Workflow` type in
[`mods/navigator/types.d.ts`](../../mods/navigator/types.d.ts); its one validator is
[`lib/workflow.ts`](../../mods/navigator/lib/workflow.ts) (`parseWorkflow`,
`resolveWorkflows`), which the TC-16 test runs on every
`skills/*/assets/workflows/*.workflow.json`, so a misspelt skill name fails `make validate`. A name
may be a `skills/` folder, an `agents/` file, or an external skill listed in the `skills: [a, b]`
list of its entry in [`dependencies.yaml`](../../dependencies.yaml).

The schema is defined once, in core: [`workflow.schema.yaml`](../../skills/guardrails/assets/schemas/workflow.schema.yaml).
`validate_workflow` and the navigator validator are pinned to it by tests, so a key added to one
must be added to the other. The keys beyond the phase list:

- Per phase: `loads` (skills the phase loads), `proponent` and `opponent` (roles of
  `role-inventory.json`, or `{none_yet: <change or epic id>}`), `model` and `next` (one trigger of
  `continue`, `developer`, `merge`, `ci`, `schedule`, `webhook`, `none`, and the phase it leads to).
- Per file: `decisions.escalate`, the list of what waits for the owner.
- In `reviews`: `{"same_as": "<appetite>"}` repeats a full entry; the navigator expands it after any
  `extends` merge.

The default files must carry the phase keys and `decisions` (five blocking `workflow_*` checks of
`make lint`); a repository's own file may leave them out, and the navigator checks only their shape.
The rules and their scenarios are the spec `workflow-definitions` (and, for installing, 
`catalogue-governance`) under `openspec/`.

A phase may carry a `criteria` key: `{"succeeds": "...", "fails": "..."}`, two non-empty strings that
name the evidence of success and of failure. The validator accepts it, checks its shape when it is
present and never requires it, so a repository's own file need not have it. The default files all have it
([`workflows.md`](workflows.md#workflow-files) names the lint that holds that). For example, the
`decide` phase of epic shaping:

```json
"criteria": {
  "succeeds": "every open question has the developer's answer in inputs/qa.md",
  "fails": "a DEC- or a no-go rests on an assumption nobody answered"
}
```

Repository overrides live in `<repo>/docs/navigator/*.workflow.json` and are resolved over the
defaults at session start (see [`workflows.md`](workflows.md#workflow-files)). A malformed one is
shown as a warning naming the file, and the default stays in force. Only a repository file may say
`"mode"` or `"extends"`.

`lib/phase.ts` places the active workflow, variant and phase; `lib/process-drift.ts` raises the
process-drift warnings PD-1 to PD-5 and keeps the gate states; each check module mints the keys of
its own prefix (`process:`, `plan:`, `hygiene:`), and `process-drift.ts` says which are open; design
decisions DD-36 and DD-38 record how they read the file.

### Adding a check

1. Name the rule in the skill that owns it; the mod only applies it.
2. If it needs data, add a field to the workflow schema in `lib/workflow.ts` (and design §4.1) and
   fill it in the owning skill's file.
3. Write the check as a pure function in `lib/` with its test, give its warning a key
   `<prefix>:<what>:...` in its module's prefix, a `remedy` (the command that puts it right, or
   `null`) and the owning skill.
4. Call it from `reduce` in `lib/state.ts` for the signal that triggers it (or from `lib/lean.ts`
   for a subagent or hygiene check), or from `navigate` in
   `lib/phase.ts` when it runs at a phase boundary (leaving or entering).

### Adding a guarded action

There are no buttons: `register.tsx` only tracks the session and answers `/navigator`, and the
command hooks decide in `hook.ts` over the pure `lib/`. A guarded action is a command or tool call
the engine recognises and may refuse (DEC-6). To guard a new one:

1. Teach `recognise` in `lib/guard.ts` to return an `Action` for it, of an existing `GuardKind`
   (`ship`, `merge`, `publish`, `archive`) or one of the rules' kinds (`commit`, `spawn`, `consent`); add its test in `lib/guard.test.ts`.
2. If it needs a fact the hook must read (a tree, a pull request, a file), name it in the action's
   `TreeSpec` or `Facts`; `hook.ts` gathers the facts (`gatherFacts`, `treeOf`) and `decide` stays pure.
3. A workflow file guards it with `guards` on a `check` or `file` gate; `gatesGuarding` finds them.

### Adding a strict rule

1. Add the intent to [`hooks.yaml`](../../hooks.yaml) with a `mod` binding (`phase-gate` or
   `quality`) and the owning skill as provenance.
2. Add an entry with the same `id` to `STRICT_RULES` in `lib/strict.ts` and a pure decision
   function beside it that returns `allow`, `deny` (through `denyText`, which names every way out)
   or a rewrite; test it. The lint check `mod_bindings_match` fails until both sides agree.
3. Reach it from `decide` in `lib/guard.ts`, which `hook.ts` calls for a `PreToolUse` event; the
   hook answers the person and the model from the `Decision`. A rule that cannot load or throws
   does not allow: in a spine repository `hook.mjs` denies a guarded action and names the error
   (D-7); only an unguarded action runs. `register.tsx` asks no rule.

### Adding a role rule

The role rules (user view: [`navigator.md`](../bundles/meaningfy-navigator/navigator.md#the-role-rules)) live in
`lib/role-rules.ts`: pure functions over a call and the two inventory files, exported as
`ROLE_RULES` in the order of design D-5. Only `hook.ts` imports the file, and `boundary.test.ts`
fails if an engine core file (`guard.ts` among them) does. The inventory is the owning skill's (`guardrails`); the rules apply it.

1. Name the rule's intent in [`hooks.yaml`](../../hooks.yaml) and add its id to `STRICT_RULES` in
   `lib/strict.ts`, as for a strict rule above.
2. Write a pure function `(call, input) => RoleVerdict` in `lib/role-rules.ts`, ending its text in
   `[role-rule: <id>]`, and add it to `ROLE_RULES`; test it in `lib/role-rules.test.ts`. It never
   throws and does no I/O: the hook reads the files.
3. A denial that data can express (a command and its message) is an entry of `deny_commands` in the
   inventory, not a new rule.

## Events and signals

`register.tsx` turns engine events into signals (design §5); `reduce` in `lib/state.ts` applies
them, then `lib/lean.ts` feeds the subagent and hygiene checks.

| Event | Signal(s) |
|---|---|
| `session.start`, a `clear`/`resume`/`branch` to a new session | `Started`, `RootFollowed` (the start root, or the one carried), `ThresholdsRead`, `WorkflowsRead`, `ChangeRead`, `AcceptedRead`, `PrMerged` (when `gh pr view` says so) |
| `skill.prompt` | `SkillLoaded`, credited to an in-flight `Skill` call, a just-started subagent, a pending spawn, else the lead (`lib/attribution.ts`) |
| `tool.call` Skill | `SkillCallStarted` before it runs, `SkillCallEnded` after (in a `finally`) |
| `tool.call` Bash (after it ran; the hook decides) | `ToolUsed`, `ToolRan`; after an ok `gh pr merge`, `PrMerged` when `gh pr view` says so |
| `tool.call` any other tool but Skill | `ToolUsed` |
| `tool.call` by a subagent, any tool | `AgentCalled`; `AgentRooted` on its first call |
| `tool.call` Edit, Write, NotebookEdit | `RootFollowed` first when the lead's file is in another worktree of the repository, then `FileTouched` |
| `prompt.submit` (typed or Remote Control) | `UserPrompted` |
| `agent.spawn` (not a resume) | `SpawnAsked` before it runs (tracking only; the hook decides), `SpawnStarted` before, `SubagentSpawned` and `SpawnResolved` after |
| `turn.complete` of a subagent | `SubagentFinished` |
| `turn.complete` of the main loop | `RootFollowed` (branch re-read, or the fall-back), `AnswerShown`, `ChangeRead`, `AcceptedRead`, `PlanRead`, `PrMerged` (when it can matter), `TurnEnded` |
| `session.compact` | `Compacted` |
| `/navigator …` | `SetMode`, `Accepted`, `ToolRan` (Validate); `mode` and `accept` also append the acts-log line the hook appends |

## no-poll-loops

The plain mod. `mods/no-poll-loops/hooks.json` holds one `PreToolUse` command hook, matcher `Bash`,
that runs `no-poll-loops.mjs` (Node, no dependencies). `check(command)` drops quoted text, heredoc
bodies and comments, splits the command at shell separators, and denies three things: a `sleep`
command word inside a `while`, `until` or `for` loop body; `watch` whose own options set an
interval (`-n`, `--interval`); and a wait built from `tail` (`tail --pid`, a following `tail`
piped to a `grep` that stops at a match, a following `tail` behind `timeout`). The intent is in
`hooks.yaml`. A single `sleep N`, `gh pr checks --watch`, `grep watch -n` and
`wait` run. The hook exits 2 with the message on stderr (the text is in the lean-delivery D-5);
any error, a malformed input and a missing `node` let the command run. Input over 64 KB is not
checked. Its id in `hooks.yaml` is the folder name, and
`mod_bindings_match` requires the pair both ways.

## no-shell-edits

A plain mod built the same way: `mods/no-shell-edits/hooks.json` runs `no-shell-edits.mjs` before
every `Bash` call, and `meaningfy-core` carries it. `check(command)` denies a file written or
reverted through the shell: `sed -i`/`--in-place`, `perl -i`, an inline `python`/`node` script
(`-c`, `-e` or a heredoc) that opens a file for writing, a `cat >`/`tee` heredoc whose target is
not under `/tmp`, `/dev` or `$TMPDIR`, and `git checkout`/`git restore` of a path (`--` or a name
with a file extension; `git restore --staged` and branch checkouts run). Quoted text and heredoc
bodies fed to other commands (a commit message, a PR body) are not read. It exits 2 with the
message; errors fail open. The failure case is a builder that edited a worktree with
`python3 - <<E … open(p,'w')` under the sandbox bypass; the commands are in its test.

## lawyer-refusals

A plain mod that denies, for one agent. `mods/lawyer-refusals/hooks.json` runs
`lawyer-refusals.mjs` before every `Bash` call and every `mcp__odoo__*` call, and `meaningfy-legal`
carries it. A plugin agent cannot carry its own `hooks:` (the `hooks` row of the
frontmatter table in [`agent-template.md`](agent-template.md)), so the mod scopes itself: `check(input)` takes the whole
hook input and acts only when `agent_type` is `lawyer` or `<plugin>:lawyer`; any other agent, and a
session with no agent type, passes. For the lawyer it denies a `make` target or a script named
`send`, `sign` or `register` (`make send-contract`, `./scripts/sign.sh`, `python register.py`), an
Odoo CLI or client (`odoo`, `odoo-bin`, `odoo_*.py`, `python -m odoo`) and any `mcp__odoo__*` tool.
Quoted text, a `bash -c` body excepted, is not read, so a commit message that says "sign" runs.
The exit is 2 with a message that tells him to ask the owner to confirm that one action, or to ask
the owner for the Odoo values; errors fail open. The contract workflow names no command, so the
match is by name, not by the repository's own file: a command named otherwise is not caught (the
`Refuses` prose still holds). His `Agent` tool is scoped to `Explore`, `verifier` and the adversarial reader, so no subagent
reaches what the hook denies.

## quiet-tools

A plain mod that warns and never denies. `mods/quiet-tools/hooks.json` runs `quiet-tools.mjs`
before every `Bash` call, and `meaningfy-core` carries it. `check(command)` returns one warning
(the first noisy form found) or `null`: `sed -n` with a file, `cat`, `head` or `tail` with a file
operand, `grep`/`rg`/`ugrep` with a path operand, `pytest -v`/`--verbose`, and `-vv`. A command that
reads a pipe or a heredoc (`make test | tail -n 20`, `git log | grep fix`, `cat <<EOF`) runs
unwarned. The warning names the quiet form: the Read tool with a range, the Grep tool, or
`-q -rfE`. The hook prints `{"hookSpecificOutput": {"hookEventName": "PreToolUse",
"additionalContext": "<text>"}}` on stdout and exits 0, because stderr at exit 0 does not reach the
model; with no warning, a malformed input or an error it prints nothing and exits 0. The forms
come from skillery-performance-improvement D-10.
## Checks

- `make mods` (part of `make validate`) runs the `lib/` unit tests and each mod's `*.test.mjs` with
  Node's test runner and type-checks the mods that have a `tsconfig.json` with `tsc` (through `tools/mod_types.sh`).
  `register.tsx` and `io.ts` need the engine's `claude-code` declaration, which Claude Code writes on
  the machine and which is git-ignored (`mods/navigator/.claude-plugin/`). The script copies the
  newest local copy there and checks both files; where none is found (CI) it prints one line, skips
  the two files (`tsconfig.no-engine.json`) and checks the rest. Run Claude Code once, or load the
  mod, to get the declaration locally.
- By hand, after a change to `register.tsx`: `claude plugin validate bundles/meaningfy-navigator`,
  then `claude --plugin-dir bundles/meaningfy-navigator` in this repo, and check `/navigator` and a
  denial on the terminal. On the desktop app, install the bundle from the working-copy
  marketplace and check the same. The checks and their results are recorded under the change's
  `evidence/` folder.
