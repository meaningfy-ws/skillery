# Why skillery has its own workflow engine

**Audience:** a Meaningfy developer who uses Claude Code, perhaps knows LangGraph, and wonders why we
built our own. To install or use the engine, read [`navigator.md`](navigator.md); to change it, read
[`mods.md`](../development/mods.md).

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
    ST -->|"strict, outside building"| DENY["refuse a commit,<br/>a push or an archive"]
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
full checks, `make check-all` by default. Claude runs them, they pass, and the gate is marked as
passed. One more edit and the mark goes stale, because the checks judged the code as it was before.

**It moves on.** Claude ticks the last task and the phase becomes `accept`. If the full checks have
not passed since the last edit, or the code review skill was never loaded, the engine says so at this
point. Writing the acceptance record, a file that says what was shown and who accepted it, passes the
next gate. Loading the archive skill enters `archive`.

**It watches the last door.** The engine flags the archive command while any warning about a skipped
step or a departure from the plan is open. A changed file that the plan never mentions is one such
departure. While building, strict mode lets the archive through and records each open warning
beside the plan. Elsewhere it refuses the archive until you fix the warning or accept it with a
reason, which is written beside the plan.

So the engine never tells Claude *how* to write a test or review code. The skills do that. It only
knows which step comes when, and whether there is evidence that it happened.

**The hook adapter.** Claude Code calls one small launcher for every tool call. It hands the event to
the adapter, which finds the session's state by reading the transcript again (a cache in the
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

- **It refuses little while building.** In every mode it refuses a subagent over the allowed number
  of reviewers or above your model. Strict mode refuses a commit or an archive only outside the
  building phases; while building it warns and records. It does not act on a push or a merge yet:
  the guard that reads those is built and tested, and the hook that applies it comes next.
- **The archive check has a hole.** It recognises only `openspec archive` and a typed `/opsx:archive`.
  The archive skill itself moves the change folder with `mv`, and that passes.
- **An open gate does not always stop the action.** Most gate warnings appear only when a phase ends.
  During `apply`, a commit after a failed `make check-all` goes through, even in strict mode: this is
  intended in a building phase.
- **Some warnings are false.** Any edit makes passed checks stale, including ticking the last task. So
  `accept` can open with a warning about the full checks although no code changed since they passed.
- **Some gates trust the surface.** A command gate looks at the text of a command and at whether the
  call reported an error. A failing `make check-all` is recorded as failed, and `echo make check-all`
  no longer counts, but `make check-all | tail` in a plain shell passes, because it reports the
  success of `tail`. The acceptance gate passes when the file is written; nobody reads what it says.
- **A broken rule allows.** If a strict rule crashes, the action goes ahead.
- **The way out is close at hand.** A refusal no longer tells Claude how to accept the warning or
  switch to loose mode; that goes to you. But nothing stops Claude typing those lines itself or
  editing the file that makes a repository loose.
- **In Orca it cannot tell who is asking.** Some of us run Claude Code through Orca, a desktop client that
  manages several agent sessions. The engine loads and refuses there; that was
  [tested](../../openspec/changes/workflow-engine/evidence/spikes.md). But a prompt that an agent sends
  through Orca looks the same as one a person typed.

This makes the engine a guard rail, not a security boundary. In loose mode it informs you; in strict
mode it also helps a willing agent stay on the road, and a determined one can get round it. **CI and
review remain the boundary.**

## What is planned

An EPIC is our name for a planned piece of work. The
[workflow engine EPIC](../../openspec/changes/workflow-engine/proposal.md) targets most of these limits.
In its plan, the engine runs the checks itself instead of reading command text, strict is the default
(done), pushes and merges wait for the checks, a broken rule refuses the risky actions, and loosening the rules is kept for a person, as far as
Orca allows. The continuous display goes, and a short progress report after each phase or gate replaces
it.

Two limits stay by design: a commit after failed checks still passes, because the checks will guard
shipping and merging instead, and nobody reads what the acceptance record says.

One decision came first: harden our engine, or replace it with another tool that guards Claude Code
sessions. It was taken in December 2026, after testing the engine in Orca and reading the code of the
alternatives: we harden ours. LangGraph was not among the candidates. The EPIC rules it out because it
owns the agent loop, which Claude Code already does.

When this page was written, that decision was made and the hardening itself had not shipped. The
[task list](../../openspec/changes/workflow-engine/tasks.md) shows where it stands.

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
| Navigator, today | Claude; the engine follows and compares | An extra reviewer or a model above yours; in strict mode outside building, a commit or an archive | Our own code to maintain, with the limits above | A person works in Claude Code and the method matters |
| LangGraph as an MCP server | The graph, for calls made to it | Nothing outside its own calls | A second service and a second state; hooks still needed | One fixed pipeline deserves its own tool |
| LangGraph as the agent | The graph | It is the session, so anything | You build what Claude Code gives you | The work runs unattended or ships in a product |

These are not exclusive. We use the first three together: the skill teaches, the engine watches, and CI
and review decide.

### Other Claude Code workflow tools

We are not the only ones filling this gap. The EPIC's
[comparison](../../openspec/changes/workflow-engine/inputs/research-engines.md) read the code of seven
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
