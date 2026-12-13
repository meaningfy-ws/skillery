# Seeds: workflow-engine

**Secondary input, never groomed or deleted.** The EPIC (`../proposal.md`) is the shaped truth.

## Where this EPIC comes from

- Split out of `agent-runtime` on 2026-12-11: its re-shaped stage 1 ("workflow engine: keep,
  enforce, harden", DEC-19 to DEC-26 there) moves here whole. The owner's re-shape words are in
  [`../../archive/2026-12-13-agent-runtime/inputs/qa.md`](../../archive/2026-12-13-agent-runtime/inputs/qa.md), round 3, and the owner's
  round 4 answers on the same file (runtime, opt-out, split, release, progress card, order). The
  engine comparison seed was written there and moved here on 2026-12-11:
  [`research-engines.md`](research-engines.md).
- A design conversation with the owner on 2026-12-11 (session "Workflow systems for agent skills"),
  quoted below.

## The owner's words, verbatim (typos theirs)

On external engines (answer given: not inside the skills; maybe outside, for unattended runs):

> tell me more about temporal and the likes, and lang graph? si it worth integrating them into
> skillery skills executed in claude code?

The ask:

> okay think bout this: claude harness alread has lots of hooks mechanisms and skill mechanisms, can
> we make something a bit mre formal? where we are able to define states/tages and transitions
> between them and then teh agents when execute basiclly move through tehese procedures, but i want
> to executed them with a deterministic ehck, maybe writign the tasks or teh procedure in a md file
> is enoough bit i do nto trust it that much ... what do you think ?

The decision:

> no wait do not delete what exists, come pne you could plan to refactor it, tehn better to move out
> into a new epic refactoring of the navigator into a solid workflow system,

## What the shaper proposed in that conversation (not yet decided)

1. **Gates check outcomes, not activity.** Read from
   `skills/meaningfy-release/assets/workflows/release.workflow.json`: `validated` passes when a
   command matching `make validate` is seen, `merged` when `gh pr merge` is seen, `bumped` when
   `CHANGELOG.md` is touched; the `criteria` prose is never run. A solid gate is a check the engine
   runs itself at the transition (an exit code, the version file against the changelog, an approved
   human review read from `gh api`). The engine has more kinds of gate than these (plan hash, drift,
   skills run, see `research-engines.md`); which are activity-only is for the comparison to confirm.
2. **One writer of state.** A transition is requested; the engine runs its check and moves only if
   it passes. The model never writes state or workflow files.
3. **Hooks at few points.** Per-state tool limits (PreToolUse), no stopping while a gate is open
   (Stop, SubagentStop), state re-injected (SessionStart, UserPromptSubmit).
4. **Human gates the model cannot pass.** A transition marked human clears only on the person's own
   prompt.
5. **Coarse states.** About five to seven per workflow; a gate only where a mistake is costly.
6. **Honest limit.** It stops drift and skipped steps, not a determined agent (a Bash wrapper can
   still escape a hook, #441); quality stays with review and human gates.
7. **Pilot one workflow** (release: clear states, every check scriptable) before the rest.
