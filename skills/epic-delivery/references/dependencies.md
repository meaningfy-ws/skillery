# Dependencies: our libraries and external ones

What to do when a library falls short. The rule depends on who owns the library.

- **Our library**: one Meaningfy develops, usually alongside the project that uses it. Never worked
  around.
- **External library**: anyone else's. Settled by a recorded decision.

## Our library: report it there, never work around it here

**Never**, to get past a problem in our library:

- patch, monkeypatch or subclass its internals, or import a non-public module;
- copy its code into the consumer and change it;
- write in the consumer what the library should do (a mapper, a repository, an adapter, a model);
- edit or post-process code it generates;
- weaken a consumer requirement, test or check so the library's behaviour passes;
- leave a "temporary" shim, a `TODO` or a skipped test that stands in for the fix.

**Do** this, every time:

1. **Stop the task** that hit the problem. Merge nothing that depends on it being solved another way.
2. **Check it is the library's.** Reproduce it with the library alone and read its docs. If the
   consumer used it wrongly, fix the consumer. A gap in the library's docs is an issue too.
3. **Search the open issues.** If one exists, add the consumer's case as a comment.
4. **File the issue** in the shape below. The lead files it without asking first and reports the
   link. Members never file; they report under *Upstream findings*.
5. **Record the block.** In `tasks.md`, mark the task `blocked by <owner>/<repo>#<n>`. In
   `design.md`, list the issue under the change's dependencies with one line on what waits.
6. **Tell the developer** in the PR and the hand-over note: the link, what is blocked, what goes on
   meanwhile. Nobody is asked; the library's own EPIC schedules the fix.
7. **Resume after the upstream release.** The fix is a change in the library's own repository.
   Once a release holds it, pin that release tag in the consumer (`tag = "vX.Y.Z"` in
   `[tool.uv.sources]`, never a branch or an unreleased commit), refresh the lock in the
   consumer's PR and unblock the task.

Other tasks go on while one is blocked. If the whole stage is blocked, it is a stop (`SKILL.md`,
*Questions to the developer*); it does not ship around the gap.

### The shape of the issue

The issue lets a library developer act without asking the consumer anything. Its body is the
template [`upstream-issue.md`](../assets/templates/upstream-issue.md). The title says what is wrong
or missing in the library's words, not the consumer's. Label: `bug`, `enhancement` or
`documentation`. Everything a library change would copy from it is written in generic terms, so it
can be lifted straight into the library's own EPIC.

### Working on both at once

- The developer's clone of the library is read-only to agents: never commit, stash or switch
  branches there; another session may be using it.
- Library work happens in a worktree of that clone, on a branch named for the library's own change,
  following that repository's `AGENTS.md` and gates.
- To try an unmerged fix, install the worktree as editable into the consumer's environment. Never
  commit a lock or project file that points at it.
- **Library first.** The library PR merges and is released; then the consumer PR pins that release
  and uses it.
- **One repository per commit**, each citing its own change id.
- **References point one way.** Nothing written into the library (an issue, a comment, docs,
  code) names the consumer; the consumer keeps the link on its own side.
- Remove the worktree after its PR merges.

## External library: a recorded decision

When an external library falls short, the lead writes the options in `design.md` before any code,
with a recommendation. Speed is a legitimate reason. Who decides depends on when the gap is known:

- **Known at planning:** the options go into planning's closing round (`epic-planning`, step 8);
  the developer decides.
- **Met in building:** the lead takes its recommendation as a `D-n` with its undo, without asking,
  when it stays in this repository (a workaround in one adapter, or a released upstream fix). A new
  dependency, a fork, or a contribution to the foreign project (it leaves the company) is asked.

| Option | What it means |
|---|---|
| **Contribute upstream** | A PR to the foreign project; the task waits for it, or uses a released fix |
| **Fork and release** | Fork into the Meaningfy GitHub, fix there, release from the fork |
| **Work around** | Local code, isolated in one adapter, marked as a shortcut with its limit |

The `design.md` record holds: the gap, the options considered, the recommendation and its reason,
the choice and who made it, and for a workaround the issue that tracks its removal. A workaround's code
carries a `shortcut: <the limit>, <when to remove it>` comment pointing to that issue.
