# Why skillery has its own workflow engine

**Audience:** a Meaningfy developer who uses Claude Code, perhaps knows LangGraph, and wonders why we
built our own. To install or use the engine, read [`navigator.md`](../bundles/meaningfy-navigator/navigator.md); to change it, read
[`mods.md`](mods.md).

In a rally car, one person drives and another reads the route notes. Claude Code is our driver: it
calls the model, picks the next action and runs the tools. The engine, called **navigator**, is a
*mod*: an add-on that runs inside Claude Code and reacts to what happens there. It knows the route, says when a turn was missed, and can refuse a few actions.

That is the short answer to "why not LangGraph?". LangGraph is a driver. We already have one, and what
we lacked was somebody reading the notes.

## The problem it solves

Our methods live in skills, as Markdown. The delivery method, for example, says: write the test first,
run the full checks, show the result, then archive. Claude reads this and usually follows it. But in a
long session a step can be skipped, and nothing in the text notices.

CI and review notice some of it, later. They see the pushed code. They do not see that the
test-driven development skill was never loaded, or that the full checks last ran ten edits ago.

The engine covers the space between the two: the session itself, while the work is happening.

## How it works: one change, start to finish

Take a change called `tenant-dump-restore`, on the branch `feature/tenant-dump-restore`. Its plan is
approved and some of its tasks are ticked. You open Claude Code to continue.

**It finds its place.** The branch name leads the engine to the change folder, and the task list tells
it the phase. The phases come from a *workflow file*, a piece of JSON kept in the skill that owns the
method. The one for [delivery](../../skills/epic-delivery/assets/workflows/epic-delivery.workflow.json)
has four phases: `ready`, `apply`, `accept`, `archive`. This change is in `apply`.

**It watches.** Claude edits a file, loads a skill, runs a command, starts a subagent. Each event
updates the engine's picture of the session. Claude never reports its own progress to the engine; the
picture is derived from what happened, from git and from the files.

```mermaid
flowchart LR
    CC["<b>Claude Code</b><br/>decides and acts"] -->|"events: skills, commands,<br/>edits, subagents"| ST["<b>The engine's state</b><br/>change, phase, gates"]
    FILES["git and the<br/>change's files"] --> ST
    WF["workflow file<br/>(owned by a skill)"] --> ST
    ST -->|"always"| WARN["show the phase,<br/>warn"]
    ST -->|"strict"| DENY["warn or refuse a commit, ship,<br/>merge, publish or archive"]
    ST -->|"every mode"| SPAWN["refuse an over-sized<br/>or over-ranked spawn"]
    SPAWN --> CC
    DENY --> CC
```

**It compares.** Claude runs `git commit`, but the test-driven development skill has not been loaded
since `apply` began, and the workflow file expects it before a commit. What happens next depends
on the mode:

- In **strict** mode, the default, while building (`apply` is a building phase), the commit goes
  through with a warning. The warning names the missing skill and is written to the change's
  deviations log. Claude lists it in the PR body and the acceptance demo. While shaping or operating,
  the commit is refused before it runs. Strict mode also reminds Claude of the current phase at
  each prompt.
- In **loose** mode, which a repository or a person switches on, the commit goes through and you see
  a warning; only you see where the work stands.

Whatever the mode, a subagent spawn over the allowed number of reviewers, or above your model, is
refused. The refusal names what is allowed, so Claude retries on its own.

**It tracks gates.** A *gate* is a condition attached to a phase. In `apply` the gate is the project's
full checks, `make check-all` by default. The workflow file marks the gates that guard shipping,
merging, publishing and archiving as *check gates*. Navigator does not read a command's text to
decide that such a gate passed. A small runner, `gate.mjs`, runs the gate's command, passes its output
and exit status through, and records the result against the *tree key*: the git tree of the tracked
content, without a change's `handover.md`. One more edit and the result no longer applies, because the
checks judged the content as it was before. The runner and the ways past a gate that has not passed
are in [`navigator.md`](../bundles/meaningfy-navigator/navigator.md#passing-a-check-gate).

**It moves on.** Claude ticks the last task and the phase becomes `accept`. If the full checks have
not passed since the last edit, or the code review skill was never loaded, the engine says so at this
point. Writing the acceptance record, a file that says what was shown and who accepted it, passes the
next gate. Loading the archive skill enters `archive`.

**It watches the last door.** The engine recognises the archive command, a move into
`openspec/changes/archive/` and the archive skill, and flags them while any warning about a skipped
step or a departure from the plan is open. A changed file that the plan never mentions is one such
departure. While building, strict mode lets the archive through and records each open warning
beside the plan. Elsewhere it refuses the archive until you fix the warning or accept it with a
reason, which is written beside the plan.

So the engine never tells Claude *how* to write a test or review code. The skills do that. It only
knows which step comes when, and whether there is evidence that it happened.

**The hook adapter.** Claude Code calls one small launcher (`hook.mjs`) for every matched tool call. It
hands the event to the adapter (`hook.ts`, with `hook-io.ts` for the files and git), which finds the session's state by reading the transcript again (a cache in the
repository's git folder only saves time; losing it changes no answer), then decides on the call. A
push, merge, publish or archive is checked against the gates of the active workflow at the tree it
would act on; a spawn is checked against the reviewer count and your model. Every role rule is
asked too, with or without a workflow. A warning lets the call run, and the adapter records it
beside the plan only after the call has run and not failed. If the adapter itself breaks, the
launcher refuses a guarded action in a repository that uses the engine, unless it is loose.
The navigator's `hooks.json` registers the adapter for `PreToolUse`, `PostToolUse`,
`PostToolUseFailure`, `UserPromptSubmit`, `SessionStart` and `Stop`.

## What it does not guarantee today

How far can you trust a passed gate? Less than the word suggests. These limits were checked in the code:

- **It warns more than it refuses while building.** In every mode it refuses a subagent over the
  allowed number of reviewers or above your model. In a building workflow, strict mode warns and
  records a commit, a ship or an archive whose gate has not passed, and refuses a merge or a publish.
  Shaping and operating workflows refuse all of them.
- **An open gate does not always stop the action.** During `apply`, a commit after a failed
  `make check-all` goes through, even in strict mode: this is intended in a building phase, and the
  checks guard shipping and merging instead.
- **Some warnings are false.** Any edit makes passed checks stale, including ticking the last task. So
  `accept` can open with a warning about the full checks although no code changed since they passed.
- **A file gate reads presence, not content.** The acceptance gate passes when
  `evidence/acceptance.md` exists and is not empty; nobody reads what it says.
- **Writes and commands it cannot see.** A script written elsewhere and then run, a path or command
  built at run time, and a symlink under a path a phase allows get past the checks. Two spawns that
  claim at the same instant may both be refused; a retry passes.
- **The way out is guarded, not sealed.** A refusal does not tell Claude how to accept the warning or
  switch to loose mode; that goes to you, and Claude may not write the protected files. Your verbs
  count only at the start of a prompt you typed, read from a log of prompts. A script that sends a
  verb is not caught.
- **In Orca it cannot tell who is asking.** Some of us run Claude Code through Orca, a desktop client that
  manages several agent sessions. The engine loads and refuses there; that was
  [tested](../../openspec/changes/archive/2026-12-13-workflow-engine/evidence/spikes.md). But a prompt that an agent sends
  through Orca looks the same as one a person typed.

[`navigator.md`](../bundles/meaningfy-navigator/navigator.md#known-leaks) lists the known leaks in full.

This makes the engine a guard rail, not a security boundary. In loose mode it informs you; in strict
mode it also helps a willing agent stay on the road, and a determined one can get round it. **CI and
review remain the boundary.**

## How it was built

The [workflow engine EPIC](../../openspec/changes/archive/2026-12-13-workflow-engine/proposal.md) hardened the engine in
four stages.

- **The decision.** Harden our engine, or replace it with another tool that guards Claude Code
  sessions. It was taken in December 2026, after testing the engine in Orca and reading the code of the
  alternatives: we harden ours. LangGraph was not among the candidates. The EPIC rules it out because it
  owns the agent loop, which Claude Code already does.
- **Stage 3, the hooks.** The navigator's `mods/navigator/hooks.json` registers the launcher
  `hook.mjs` and the adapter `hook.ts` (with `hook-io.ts`) for the events listed above. The hooks
  decide; the in-app module (`register.tsx`) tracks the session and answers `/navigator`. The status
  line and band are gone, and a short progress report after each phase or gate replaces them.
- **Stage 4, the check gates.** The gates that guard ship, merge, publish and archive became check
  gates, recorded by `gate.mjs`, and the default workflow files were migrated to them. Strict is the
  default.

Two limits stay by design: a commit after failed checks still passes while building, because the
checks guard shipping and merging instead, and nobody reads what the acceptance record says. The
EPIC is archived; its [acceptance record](../../openspec/changes/archive/2026-12-13-workflow-engine/evidence/acceptance.md)
names what was not shown live in Orca. The leaks above are not planned fixes.

## Why not LangGraph?

The EPIC gives that reason in one line. This section spells it out; it is our reasoning, not the result
of a trial. We have not built a LangGraph version.

**The usual way, LangGraph runs the agent.** Your code calls the model, chooses the next node and
executes the tools. Claude Code already does all three. Adopting LangGraph this way means replacing
Claude Code, not adding to it. A mixed form exists, where a LangGraph node starts Claude Code without a
person present. That suits unattended work, but it gives up the interactive session we work in.

**It could also work inside Claude Code**, as an MCP server, a service that offers Claude extra tools.
For `tenant-dump-restore` there are two versions:

- *As a worker.* Claude calls one tool, "run the release checks", and a fixed pipeline does the rest
  and returns a result.
- *As a guide.* Each node calls `interrupt()` to pause and hand Claude a goal, such as "implement task
  3.1". When Claude comes back, the node runs the tests itself and moves on only if they pass.

The guide is a good idea, and its check is better than ours today. But look at what it replaces: the
step logic. That means steps, transitions, retries, loop limits, saved state, and a check at each
transition. Three things stay unsolved:

1. **It cannot stop Claude's own tools.** Claude can still run `git commit` directly. Refusing that at
   the right moment takes a hook: code that Claude Code runs before an action and that can refuse it.
2. **It does not see the session.** An MCP server sees only the calls made to it. An edit, a skill
   loaded or a subagent started is invisible unless Claude reports it.
3. **It does not, by itself, ensure that a person approved.** The graph waits for a call to resume, and
   in this design Claude makes that call. Asking the person needs an extra step, such as a permission
   prompt on the tool.

We would still need the hooks, so we would run two systems. We would also keep two records of where the work stands. If the graph says "task 3.1 done" and
git says otherwise, which one is right?

**Where LangGraph is the better choice.** Its real advantage is that order holds by construction: code
picks the next step, so a step cannot be forgotten. Choose it for an unattended pipeline with fixed
steps, for real branching or parallel paths, for work that pauses for days, or for an agent inside a
product we ship. In those cases nobody is sitting in Claude Code, and you do need a driver.

## The alternatives side by side

| Approach | Who picks the next step | What it can stop in a session | What it costs | Choose it when |
|---|---|---|---|---|
| Skill text only | Claude, from the text | Nothing | Nothing to run; a skipped step goes unseen | A skipped step is cheap |
| CI and review only | Claude | Nothing; it stops the merge | Problems surface after the push, and the process is not visible | The result shows everything you care about |
| Navigator, today | Claude; the engine follows and compares | An extra reviewer or a model above yours; in strict mode, a ship, merge, publish or archive whose check has not passed (building warns on a ship or an archive) | Our own code to maintain, with the limits above | A person works in Claude Code and the method matters |
| LangGraph as an MCP server | The graph, for calls made to it | Nothing outside its own calls | A second service and a second state; hooks still needed | One fixed pipeline deserves its own tool |
| LangGraph as the agent | The graph | It is the session, so anything | You build what Claude Code gives you | The work runs unattended or ships in a product |

These are not exclusive. We use the first three together: the skill teaches, the engine watches, and CI
and review decide.

### Other Claude Code workflow tools

We are not the only ones filling this gap. The EPIC's
[comparison](../../openspec/changes/archive/2026-12-13-workflow-engine/inputs/research-engines.md) read the code of seven
tools, without running them. To replace ours, a tool must refuse actions inside Claude Code, check
results rather than the model's word, and take our workflows as data. None does all three:

- **Correctless** has the best enforcement: it refuses actions and limits what each phase may write. Its
  phases are fixed in its script, so it cannot hold our workflows.
- **Exarchos** is the closest in design. Its hooks only observe, and its newer version dropped the part
  that tracked states.
- **Contentful skill-kit** is a runner, not a guard, closer in spirit to LangGraph. The agent carries the
  history and can forge it.
- **bergant-workflow** acts only when Claude tries to stop, and trusts a state file the model writes.
- **pi-workflows** limits which tools a phase may use, but for another host than Claude Code.
- **inertia-forge** refuses actions, but lets them through when it breaks. **forge-editor** is not usable:
  scripts that its hooks need are missing.

The reading also confirmed what we lack, such as limits on tools per phase and a check before Claude ends
its turn. Both are in the EPIC's plan.

## What would change our mind

Building our own is a choice with a running cost. These triggers are this page's view, not a recorded
decision. We would revisit the choice if:

- the hardened engine still does not hold agents to the workflow in daily use;
- our workflows come to need real branching or pauses of days;
- we want the same workflows to run unattended, outside Claude Code.

Until then the division of work is simple. Claude Code drives, navigator reads the route, and CI and
review decide whether the change arrives.
