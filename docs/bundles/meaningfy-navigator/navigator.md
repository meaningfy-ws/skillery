# Navigator — see where the work stands

Navigator is a small add-on for Claude Code. It shows, while you work, which change you are on,
how far its tasks have got, which step of the Meaningfy workflow you are in, and which skills and
subagents are running. When a step of the workflow is skipped, it says so, and in strict mode (a
repository opts in to it) it refuses the actions that need a passed check. It works through command hooks, and it
works in the terminal (CLI) and in the desktop app. Why it exists, and how it compares with LangGraph and other tools, is in
[`workflow-engine.md`](../../development/workflow-engine.md).

## Install

In Claude Code, CLI or desktop:

```
/plugin marketplace add meaningfy-ws/skillery#releases
/plugin install meaningfy-core@meaningfy-skillery
/plugin install meaningfy-navigator@meaningfy-skillery
```

Tested with Claude Code 2.1.319. Restart the session. Navigator needs `meaningfy-core` and no other bundle, and it says more in a repository
that has an `openspec/changes/` folder.

**Node 23.6 or later is required** to run the hook; check with `node --version`. Navigator does not
check the version and does not warn at session start. On an older Node, loading `hook.ts` fails, and
the launcher then denies a guarded action (a ship, merge, publish or archive) in a repository with
`openspec/` or `docs/navigator/`, naming the raw error, which does not mention Node 23.6. Everything
else goes through. With no Node at all the hooks cannot run and guard nothing.

## What you see

Navigator draws nothing of its own. The status line, the band and its buttons (Validate, Compact now,
Fresh session and the rest) are gone, and so are their settings. What it knows reaches you in three
ways: the progress report below, a refusal or warning when a hook acts, and the `/navigator`
command (see *Commands*), which prints the session's last denial with its accept line.

It tracks the open change (the one your branch names, see *Which change it follows*), the
workflow and its phase, the gates' states, the running subagents and the warnings.

### The progress report

When the phase, a gate's outcome or the stage changes, the next tool call brings the model one line
of JSON and asks it to show you the line as a card (in Orca, with `orca-chat-visuals`) or as one
line of text. It is advisory: it never blocks a call.

```
{"change":"workflow-engine","phase":"apply","stage":"3 of 4","tasks":"31/40","gates":{"passed":1,"failed":0,"open":2},"warning":null,"more":0,"next":"review"}
```

The stage is the first `## <n>.` group of `tasks.md` with an open task, out of the numbered groups.
The warning is the most severe open one (not an accepted one, not an unused-skill note) and `more`
counts the rest. A repeated call reports nothing; a lost session cache reports once more. No active
workflow, no report; a subagent's calls report nothing.

## Which change it follows

Navigator follows the change your branch names: a change folder `openspec/changes/<id>/` whose id
appears in the branch name as a whole part, between `/` or `-` and the ends. `feature/tenant-dump-restore`
follows `tenant-dump-restore`, `feature/atomic-commit-stage-1` follows `atomic-commit`, and when
two ids fit, the longer one wins (`docs/shape-navigator-follows-the-work` follows
`navigator-follows-the-work`, not `navigator`). A branch that names no open change follows none; it
never guesses the most recently edited one. An archived change is followed only if this session was
already following it and the branch still names it, so it stays on a change you just archived.

When the change followed switches (a new branch, another worktree), the gates and the warnings of
the old change are dropped and the new change is placed in its phase from its files, without
warnings for phases it did not pass in this session.

### Worktrees

Navigator reads the working tree you are working in, not the one the session started in. When
Claude edits a file in another worktree of the same repository, inside the checkout
(`.claude/worktrees/…`) or beside it (`../repo-topic`), navigator moves there before it counts the
edit, and follows that worktree's branch, change and `docs/navigator/` workflow files. An edit
outside any repository, or in another repository, moves nothing. A subagent's edits count against
its own working tree and never move yours. `/clear`, `/resume` and `/branch` keep the worktree
followed. If the worktree is removed, navigator goes back to the one the session started in.
A session started outside a git repository
has no repository and stays so.

Moving with a shell `cd`, or only reading files in another worktree, is not seen: navigator moves
on an edit.

### A worked example

A session starts in `~/r` on branch `docs/shape-backlog`; two changes are open,
`aggregate-events` and `tenant-dump-restore`.

1. No change matches the branch `docs/shape-backlog`, so navigator follows none.
2. Claude edits `~/r/.claude/worktrees/tdr/mod/x.py`, a worktree on
   `feature/tenant-dump-restore`. Navigator moves there and follows `tenant-dump-restore` in
   stage 3. A worktree beside the checkout (`~/r-tdr`) gives the same result.
3. You `/clear`. Navigator stays on `tenant-dump-restore`.
4. The stage's pull request merges with tasks still open: the phase stays `apply`. Later, with
   every task ticked, the last merge moves it to `archive`; once the folder is archived it
   still follows it.
5. `git switch -c release/0.2.0`: navigator is in the release workflow, phase `bump`, with a warning
   that `meaningfy-release` has not been loaded.

## Workflows and phases

Navigator follows nine workflows, each kept as a file in the skill that owns it: EPIC shaping
(`epic-planning`), EPIC delivery (`epic-delivery`), architecting (`architecture`), conceptual modelling
(`conceptual-modelling`), release (`meaningfy-release`), DevOps (`infrastructure-operations`),
sales (`sales-operations`, provisional), documentation (`technical-writing`: inventory, write,
verify, cold-read, publish) and contract (`contract-practice`, provisional, with no gates until the
contract repository adds its own). Loading `technical-writing` in the middle of a build shows
*documentation*; loading `epic-delivery` or `openspec-apply-change` shows the build again. EPIC
shaping has the phases explore, variants, decide, propose, design and revise; EPIC delivery has
ready, apply, accept and archive; its variant `brownfield` (tasks and no design) has apply, accept and
archive. Each file lists its own phases, and each workflow has one lead agent
([`workflows.md`](../../development/workflows.md#workflow-files) names it).
It picks the workflow from the skills you load and the subagents you start; with an open change and nothing else loaded, it
is EPIC delivery, starting at `ready`. The phase follows the skills you load and the state of the change's files: ticking
the last task of `tasks.md` moves `apply` to `accept`, and `accept` passes its gate when
`evidence/acceptance.md` is written. The docs stage between `accept` and `archive` is the documentation
workflow: load `technical-writing` and navigator is in it; loading `openspec-archive-change` moves
it to `archive`. Merging the change's pull request also moves it to `archive`, but only once every task is
ticked: a staged EPIC merges one stage at a time, and a stage's merge with tasks still open moves
nothing. Archiving the change (its folder moves under `archive/`) moves it there too. In DevOps,
the commands move it: `terraform plan` reaches the consent card, your answer to the card reaches
`apply`.

A release starts from its commands as well as from `meaningfy-release`: creating a `release/` or
`hotfix/` branch (`git switch -c release/0.2.0`), `gh release create v1.2`, or pushing a version
tag (`git push origin v1.2.0`) switches the session to the release workflow, in the phase that
command completes (after `git switch -c release/0.2.0` it is in `bump`). A tag you only
create locally (`git tag v1.2.0`) and `git push --follow-tags` do not. If `meaningfy-release` has
not been loaded, a warning names it.

A file you write can move the phase too. A phase may name a file gate, a glob for the artifact
that starts the next phase. When a written file matches it, the session moves to the next phase:
writing the first use case ends `drivers` and enters `use-cases` in architecting; writing under
`architecture/model/` ends `decide` and enters `domain`. It only moves forward, it never blocks, and it does not
pick a workflow. The globs are in the `gates` of each workflow file.

A phase may also limit the model's tools. In EPIC shaping all six phases refuse `Edit`, `Write` and
`NotebookEdit` on any file of the repository outside `openspec/` and `docs/`, so shaping cannot
change code. The refusal names the phase and the file and says to ask you; typing `navigator: loose`
lifts it, as it lifts every strict check (a repository is loose unless it opts in to strict). A file outside the repository is not limited. A phase
states this with `deny` rules (tools, paths, and `except` paths) in its workflow file. Once a change
has a ticked task, loading `clarity-gate` or `openspec-update-change` no longer switches to EPIC
shaping, so a re-gate in the middle of a build leaves the delivery where it is.

A repository can change a workflow with its own file in `docs/navigator/`; see
[`workflows.md`](../../development/workflows.md#workflow-files). A file navigator cannot read shows as a
warning naming the file, and the default is used.

## When a step is skipped

Navigator warns when the cases below happen. Whether it also refuses depends on the mode and the
workflow's stage (see *Loose and strict*); a building workflow warns and goes on.

- you commit during a phase without a skill the phase expects at each commit (for example a commit
  in `apply` without `test-driven-development`);
- you leave a phase without a skill it expects, or with a gate not passed (the `full-gates` command,
  `make check-all` unless the repository sets another, with no pass recorded at the current tree);
- you enter a phase whose precondition did not run (`apply` without `clarity-gate` on the current
  PLAN);
- a DevOps apply command runs with no consent card answered;
- a skill of another phase runs, or an external skill does a job a Meaningfy skill owns
  (`writing-plans` where `epic-planning` owns the PLAN).

Each warning names, in brackets, the skill that owns the rule. A warning about a missing skill
clears when that skill runs; a warning about a gate clears when the gate passes (the model runs the
runner, see *Passing a check gate*). A warning about a skill of another phase is
information only and stays for the session.

When you open a session in the middle of a phase, navigator places you there without checking what
earlier sessions did: it warns only about what happens in this session.

## When the work drifts from the plan

While a change is open, navigator compares the branch's changes with the change's EPIC and PLAN at
the end of each turn. It warns when:

- a changed file is named nowhere in `tasks.md`, `design.md` or `proposal.md` (not the file, its
  folder, or its name);
- a ticked task names files and none of them changed;
- a new `shortcut:` comment, or a new `DD-` or `DEC-` decision id, is not in `design.md`.

A worked example. Your branch changes `mods/navigator/lib/view.ts`, which `tasks.md` names through
`mods/navigator/lib/`, and `tools/repo_lint/lint.py`, which no task names. The warning reads
`⚠ tools/repo_lint/lint.py changed; no task, design or proposal names it (epic-planning)`. You have two ways out:

- **Reconcile** with `/openspec-update-change <id>` to put the file into the PLAN, then
  `/clarity-gate <id>`. The next read finds the file covered and the warning goes.
- **Accept** the deviation, with a reason: `/navigator accept plan:outside:tools/repo_lint/lint.py
  "lint check added for DD-10"`. Navigator adds one
  line to the change's `deviations.md`; the warning then counts as accepted.

Before you archive, the Archive check (`/navigator check`) lists what is still open, what was
accepted, the gate states and the `openspec validate --strict` result. `spec-stewardship` archives
a change only when nothing is open.

## Keeping the session lean

Navigator reads the thresholds in `guardrails` and, at the end of each turn:

- advises compacting at a safe point (a commit, after a phase or a task group is done) once the
  context is large enough;
- advises a fresh session at a task boundary (a commit with every task ticked, an archived change, or
  a merged PR when no EPIC is open);
- mid-step, with a large context, warns `context N% mid-step`: finish the step, commit, then
  compact (`guardrails`).

These are advice in a warning; there is no button, and you compact or start the session yourself.

A stage merge inside an open EPIC (a followed change that is not archived and still has an unticked
task) offers a fresh session: the stage ends at its merge, and the next starts from the hand-over
note. Where the Orca bot is installed, the next stage starts by itself on the merge
([`orca-bot.md`](../../development/orca-bot.md)); otherwise start it yourself from the note's Prompt.
The stage ends with a hand-over note committed as its pull request's last commit (`epic-delivery`).
A merged PR after the archive still offers a fresh session.

It also flags a subagent that only did a lookup, a subagent report longer than the limit, more
reviewers in one turn than the appetite's review set, a missing second check before a push, PR or
archive, a worker (implementer or code-reviewer) dispatched in a session that follows an open change
(the branch names it) and has shown no mark line (`epic-delivery`; once per session, at the end of
the turn, never blocking; on `develop` no change is followed, so it stays silent), and a skill
loaded and left unused
(if it should not have fired, run `skillery-feedback`).
The unused check judges each agent apart: a skill preloaded into a subagent counts as that
subagent's, and is used when that subagent acts after loading it. It shows these; it never decides
for you.

Warnings are ranked: skipped steps and gates first, then plan drift, then subagent and review
warnings, then session hygiene, and unused skills last.

## Loose and strict

Loose is the default: navigator only warns (the spawn rule below still refuses). A repository opts in
to strict, where navigator acts on the actions below and warns about the rest, with a workflow file of its own,
`docs/navigator/epic-delivery.workflow.json`:

```json
{ "name": "epic-delivery", "extends": "epic-delivery", "mode": "strict" }
```

No file, or files that name no mode or only loose, give loose. A file that cannot be read, or two files
that disagree on the mode, keep the repository strict: the safe side stays.

A repository whose files live elsewhere changes a glob with `extends`. The merge is shallow: a field
you give replaces the whole field of the default. To move the use-case glob, give the full `gates`
object, not only the one glob (copy `gates` from the
[default file](../../../skills/architecture/assets/workflows/architecting.workflow.json) and change the one glob):

```json
{ "name": "architecting", "extends": "architecting",
  "gates": { "usecases": { "kind": "file", "glob": "docs/uc/**" }, "c4": { "kind": "file", "glob": "**/*[Cc]4*" },
             "adr": { "kind": "file", "glob": "**/[Aa][Dd][Rr]-[0-9]*" }, "model": { "kind": "file", "glob": "architecture/model/**" } } }
```

What strict does depends on the workflow's `stage`. A workflow file can set it to `shaping`,
`building` or `operating`. Without the field, the stage is `building`. EPIC shaping, architecting
and modelling are `shaping`, DevOps is `operating`, and EPIC delivery and the rest are `building`.
A file that extends another can set its own `stage`. A project file with `"extends": "devops"`
and `"stage": "building"` turns DevOps refusals and consent cards into warnings, so set it only
if that is what you want.

- **Building never blocks.** A commit while the phase's expected skill or a gate is missing (a skill
  a subagent loaded counts), a push, or an archive while plan or process drift is open goes through.
  Navigator then warns you and the model and writes each warning to the change's `deviations.md`
  as `warned:<key>`. That line does not accept the warning, so the next push warns again. If the
  write fails, the warning says so. The warning tells the model to list it in the PR body and the
  acceptance demo. A merge or a release whose gate fails is still refused.
- **Shaping and operating refuse.** The same commit, push or archive is refused. A refusal tells the
  model its reason and what to run, never how to get round it. You get the way out as a notice: the
  exact `navigator: accept …` line, or `/navigator mode loose`. A command that needs a consent card,
  such as `terraform apply`, is refused until you answer the card. A building workflow asks for no
  consent card.
- **The model is reminded** of the current phase at each prompt.
- **Your verbs.** Only a prompt you type counts, and only at its start (the lines are under *The
  person's verbs*). An accept is one line in the change's `deviations.md`, once per key, or kept for
  this session when no change is followed. A prompt answers a consent card unless it starts with no,
  stop, wait or cancel.
- **Protected paths.** In strict mode, with a workflow or without one, the model may not write
  `docs/navigator/`, a change's `deviations.md`, navigator's store (the `meaningfy-navigator` folder
  in the repository's git directory), the plugin folder, `~/.claude/plugins/`, the session
  transcripts in `~/.claude/projects/`, or `settings*.json` under `.claude/` in the repository or
  your home folder. This covers `Edit`, `Write`, `NotebookEdit` and a `Bash` command that
  redirects, `tee`s, `sed -i`s, copies, moves, removes, truncates or `dd`s onto them, or runs an
  interpreter's `-c` or `-e` code that names them. It also covers a symlink to them. A command that
  navigator cannot read in full and that may name one of them is refused. Running `hook.mjs` is
  refused; `gate.mjs` runs. A `Bash` command that sends a prompt starting with `navigator:` or
  `/navigator` to a session (`orca agent send`, `orca orchestration send`, `claude -p`) is refused.
  The refusal says "ask the person" and gives you `navigator: loose`. Loose lifts all of it, and a
  building workflow does not turn it into a warning. What it misses is under *Known leaks*.
- **A failed check holds the turn.** In strict mode, when the model ends its turn and a `check`
  gate of the current phase has failed since your last prompt (its latest result, by time), navigator
  holds the turn once with the gate and its exit, so the model fixes it or tells you. A pass after
  the failure, a failure from before your last prompt, loose mode and no workflow let the turn end. A
  subagent is never held, and a turn held once ends the second time.
- **A reminder of the phase, every prompt.** In strict mode, at the start of a session (start,
  resume, clear and compact) and with each of your prompts, navigator tells the model the phase it
  is in, what is expected, the gates, and for each `check` gate it does not run itself the command
  that runs it (`node <plugin>/mods/navigator/gate.mjs <workflow>/<gate>`). You are not shown it.
  Loose mode and no workflow add nothing. When the model's turn ends, navigator also notes the end of the
  turn, which restarts the count of reviewers allowed per turn; the reminders about a missing mark,
  unused skills and a context reset reach the model with your next prompt.

### Check gates and the actions they guard

A **check gate** is a command the workflow file names, with the actions it guards. Navigator never
guesses from the text of a command that it passed: the runner (below) runs the command and records
the result. An action is allowed when every gate that guards it passed at the content the action
would carry, or was accepted. The default files guard these:

| Action | What navigator recognises | Gates that guard it |
|---|---|---|
| ship | a non-draft `gh pr create`, `gh pr ready`, a push to `main`, `master`, `develop` or the default branch | `full-gates` (EPIC delivery, `make check-all`); `docs-gate` (documentation); `generate` (modelling); `validated` (release) |
| merge | `gh pr merge`, a merge through `gh api` or an MCP tool | `full-gates`; `validated` and `approved` (release) |
| publish | `gh release create`, a `v…` tag push, `--tags`, `--follow-tags` | `validated` (release) |
| archive | `openspec archive`, a move into `openspec/changes/archive/`, the archive skill | `acceptance` (the file `evidence/acceptance.md`), `openspec` (`openspec validate <id> --strict`); no open drift |
| spawn | the `Agent` tool | the reviewer count and the model rule, in every mode |

A draft pull request, a push of any other branch and a local `git tag` are not guarded. The
repository's own `docs/navigator/` files may name another command for a gate, as this repository
does with `make validate`.

What happens when a guarded action meets a gate that has not passed depends on the mode and the
stage, as described above: a building workflow warns for a ship or an archive and refuses a merge or
a publish; shaping and operating refuse; loose lets through all but the spawn rule.

### Passing a check gate

A gate that has not passed is not a dead end. Three ways get past it, in this order of preference.

1. **Run it.** The refusal, and the reminder at each prompt, give the model the exact command:

   ```
   node <plugin>/mods/navigator/gate.mjs <workflow>/<gate>
   ```

   For example `gate.mjs epic-delivery/full-gates`. The runner accepts nothing else. It runs the
   gate's command at the repository root, passes its output and exit status through, and records the
   result against the *tree key*: the git tree of the tracked content, without a change's
   `handover.md`. A pass counts for that content only. Any later edit to a tracked file makes it
   stale, and committing exactly the content that was checked keeps it. If the tree changes while
   the command runs, the result is recorded as a failure. A command that takes longer than its
   limit (900 seconds unless the gate says otherwise) is killed. A few gates (`openspec validate`, the release `approved` check) are *inline*: navigator
   runs them live at each guarded action, for 10 seconds at most, so there is nothing to run first.
2. **Accept it.** You type the line, the model cannot (see *Your verbs*):

   ```
   navigator: accept <key> "<reason>"
   ```

   The refusal shows you the exact line, with the key filled in. A gate's key ends in `@<tree key>`,
   so accepting it covers that content only; an edit asks again. The reason goes to the change's
   `deviations.md`.
3. **Go loose.** `navigator: loose` (or `/navigator mode loose`) lifts every strict check for the
   session of a strict repository, and `navigator: strict` puts them back (or turns them on in a loose one). Reach for it last: it lifts the protected
   paths as well.

### The person's verbs

These are the only lines that change navigator's mode or accept a warning. Each starts your prompt:

| You type | Does |
|---|---|
| `navigator: loose` | this session is loose |
| `navigator: strict` | this session is strict |
| `navigator: accept <key> "<reason>"` | accepts one warning or gate, with a reason |
| `/navigator mode loose`, `/navigator mode strict`, `/navigator accept <key> "<reason>"` | the same, as commands |

A verb counts only at the start of a prompt you typed. Navigator logs each prompt as it arrives and
reads your acts from that log alone, never from a transcript, so text in a brief, a subagent's
prompt or a file does nothing. A prompt that starts with `<` (a task notice, another session) is not
logged. `navigator: accept` without a key and a quoted reason answers with its usage line.

### Known leaks

Strict mode is a guard rail, not a security boundary (see
[`workflow-engine.md`](../../development/workflow-engine.md#what-it-does-not-guarantee-today)). What it does not catch:

- **Writes by a path it cannot see.** A script written elsewhere and then run, a path or command
  built at run time, and a symlink under a path a phase allows (the shaping limit does not resolve
  it). A command it cannot read in full that may name a protected path is refused, but a determined
  one gets round it.
- **A verb sent by a script.** A direct `orca agent send` or `claude -p` with a verb is refused; a
  script that sends one is not caught. A plain prompt sent to answer a consent card is not either.
  In Orca, a prompt an agent sends looks like a typed one.
- **A cd that leads astray.** In `cd x; git push` navigator takes the `cd` to have run; if it fails
  and the push meant another repository, the check ran against the wrong one.
- **Races.** Two spawns that claim at the same instant may both be refused (a retry passes). Two
  writers of one `deviations.md` at once may lose a line. A failed check in another worktree of the
  repository can hold a turn.
- **A file gate reads presence, not content.** `acceptance` passes once `evidence/acceptance.md`
  exists and is not empty; nobody reads what it says.

CI and review remain the boundary.

Navigator does not read the repository's merge policy, the `merge-on:` and `ci-lanes:` line in
`AGENTS.md` or a rule ([`epic-delivery` → Authority](../../../skills/epic-delivery/SKILL.md#authority)).
It sees a `gh pr merge` and moves the phase; it neither waits for CI nor checks the pasted gate
result. Those checks belong to the merge command of the stage loop and its script,
`merge-ready.sh`. One gap remains: the `apply` phase's criterion still names green CI before the
merge, which does not fit `merge-on: local-gates`. The `review-restructure` change rewords that
criterion for the merge policy.

One rule holds in every mode, loose included: a subagent spawn over the appetite's review set, or
one asking a model above yours, is refused. The refusal names the number or the model that is
allowed, so Claude retries within it. It shows no accept line and asks you nothing. A refused
spawn does not count towards the review set. If Navigator cannot rank the model asked for, it
refuses the spawn and Claude retries without a model, on the caller's. This happens with a model
missing from the thresholds file's `model_rank`, or when the file is missing.

`/navigator mode loose|strict` switches this session either way: drop a strict repo
to loose, or try strict in a loose one (the default). The next session follows the repository again.

## The role rules

Four rules hold a session's agents to their role. What a role is, and which agent plays it, is the
inventory of [`guardrails`](../../../skills/guardrails/SKILL.md) (`assets/role-inventory.json`); Navigator
only applies it. The rules run in this order on every tool call:

1. **Inventory notes** warns when the inventory, or a repository file over it, could not be used.
2. **Denied commands** refuses a subagent's `Bash` command that matches a denied entry. One entry
   holds for every subagent: killing by pattern (`pkill -f`, `killall`). A role's row may add more.
3. **Spawn model** warns when an `Agent` spawn passes no model for an agent that needs one, or a
   fork gives no reason.
4. **Sandbox bypass** warns when a command run with the sandbox off is outside the command families
   of the caller's role.

Only the second refuses; the others warn, as long as the inventory's `modes` say `warn`. Each text ends in `[role-rule: <id>]`, so you can tell which
rule spoke.

### A refused kill

A builder runs `pkill -f vite` to stop the dev server it started. Navigator refuses the call and
tells it that this kills every process that matches, also another session's, and to kill the process
id it started. The builder starts the server with `npm run dev &`, keeps `$!`, and later runs
`kill <pid>`. A cd, a `uv run` or a quoted word in front does not hide the kill.

### A repository's own list

A repository may keep `docs/navigator/role-inventory.json` and replace the `deny_commands` list of a
role the shipped inventory knows, for instance to let its builders run a lane the shipped list holds
back. Nothing else is taken from it: another key, an unknown role or a file that does not parse is
ignored, and the first rule warns on each call and names what it ignored. The kill entry cannot be
removed this way.

### What does not work

- **Without the bundle.** The shipped inventory is a copy at `data/role-inventory.json` that the
  bundle build adds; in this repository the hook reads the original. When neither is readable, only
  the kill rule holds, and every caller is unknown to the other rules. The first rule warns with the
  file and the reason.
- **Outside git.** With no repository there is no session for Navigator, so none of the four rules
  runs. That is accepted.
- **A kill in a form it cannot recognise**, such as `pgrep vite | xargs kill`, passes. A command too
  deeply nested to read in full is still matched on its raw text, only to deny; past 200,000
  characters a subagent's such command is refused unread. Quotes do not hide a kill: `pkill "-f" x`
  is refused like `pkill -f x`.
- **Loose mode and `NAVIGATOR_DISABLE=1`.** In loose mode the refusal is a warning; disabled, nothing
  is checked (see [Loose and strict](#loose-and-strict)).

## Commands

Navigator draws nothing: no status line and no band. Its hooks decide; you talk to it with these
commands, which change the current session only.

| Command | Does |
|---|---|
| `/navigator` | prints this session's last denial, with its accept line |
| `/navigator validate` | runs the gate commands of the current phase |
| `/navigator check` | the Archive check |
| `/navigator accept <key> "<reason>"` | records a deviation |
| `/navigator mode loose`, `mode strict` | switches the mode for this session |

`accept` and `mode` write the same line to the session's acts log as the typed `navigator: …` verbs
do, so both routes act alike.

A typed archive command, `/openspec-archive-change <id>` (or the OpenSpec 1.x form, `opsx:archive <id>`
after the slash), in a building workflow whose archive gate would warn brings the warning to the model
and to you before the command runs; the model's own call of the archive skill is warned the same way.

There are no settings.

## Turn it off

`/plugin disable meaningfy-navigator` turns it off; `/plugin uninstall meaningfy-navigator`
removes it. The only file navigator writes in your repository is a change's `deviations.md`, when you
accept a deviation.

To run one session without navigator, start it with `NAVIGATOR_DISABLE=1` in the environment: every hook
allows everything. You also need it when navigator itself breaks (a failed load, an error or no answer in
25 seconds): then a ship, merge, publish or archive in a repository with `openspec/` or `docs/navigator/`
is denied with the error named, and every other call goes through. A repository known to be loose (a cached
loose mode for the session, or, by default, no workflow file naming `"mode": "strict"`, none unreadable) is not denied.

Developers changing navigator: see [`docs/development/mods.md`](../../development/mods.md).
