# The roadmap lead's loop

How one unattended session runs when the precheck has printed an item. The stage loop is
[`stage-loop.md`](stage-loop.md) and is unchanged; this page says what surrounds it. The rules for
the claim are in `meaningfy-git-workflow` (`references/branch-lifecycle.md`, *One writer per
worktree*); the ids below are `roadmap-lead`'s.

## The session

One session runs on each trigger (a merge, or the hourly tick). It does one item and ends.

1. **Precheck.** Run `scripts/lead-precheck.py ... --peek`. It prints one item line or nothing. With
   nothing, read its stderr: each `<id> live: <reason>` is an EPIC held back, and a reason `open` is
   handled as *A stale or open blocker* below; a `<id> held: live cap <n> full: ...` line names the
   roadmap EPICs holding the slots. With no `live:` line, end in one line quoting any `held:` line.
   It reads and never claims; the session claims. (D-4)
2. **Worktree and claim.** Create the EPIC's worktree and branch when they are missing, where
   and as `meaningfy-git-workflow` says. Take the claim there before the first write, `take <kind> --task
   <task>`, with kind `plan` or `stage`. If it is refused, end with one line naming the holder. Then
   bring the worktree up to date with the base. (D-2, D-6)
3. **Act on the item kind.**
   - `plan`: apply D-5 below, then release.
   - `ready` or `next`: run the stage loop, unchanged. Commit and push the hand-over note, then
     **release the claim before `gh pr merge`**, so the merge event finds the EPIC free. (D-6)
   - `close`: every build box is ticked. Take the one step after the build that the note's Next
     names, in the stage loop's close order: the acceptance report and the close PR (never merged
     by the lead), the accept, the docs stage, or the archive, whose session merges the archive PR
     after the local gates and then runs the close-out. Commit the note with Next naming the
     following step, release, end. A Next that names no such step is a stop for the owner.
4. **End.** The next merge or tick starts the next session. A session never starts another.

## A plan PR (D-5)

The owner opens a plan PR as a draft and marks it ready: ready is the owner's consent. The
precheck prints a plan item only when the PR is not a draft, its head is `feature/<id>`, its body
names `openspec/changes/<id>`, `<id>` is listed outside `deferred-epics`, the head holds `design.md`
and `tasks.md`, a passing clarity-gate line, and the decisions-log line `closing round · answered`.

The session then runs `make validate` on the head, then `merge-ready.sh local-gates <pr> <head>
<id>`, then `gh pr merge --merge`; the branch stays. Every outcome other than merged (red
gates, a conflict, a required review, branch protection) sets the PR back to draft with
`gh pr ready --undo` and a comment naming the reason. A draft is never retried by the lead.

## A stop for the owner

An open question, a scope change or a breaking interface is a stop. The session commits the question
under `## Open` of the hand-over note and pushes. It marks the stage PR as a draft, releases the
claim and ends. The EPIC reads live until the owner answers, so the precheck starts nothing on it.
`merge-ready.sh` refuses a stage merge while `## Open` is not `none` (INV-3).

## A stale or open blocker

The precheck names an EPIC with reason `open` while its note's `## Open` is not `none`. The lead never
ends in one silent line on it.

- **Stale: the lead clears it.** An Open line that only waits on a PR, and `gh pr view <n> --json
  state` shows that PR `MERGED`, is provably stale. The lead sets `## Open` to `none` in a hand-over
  fix PR (`fix: <id> hand-over open line is stale`) off the base, in the EPIC's worktree under its
  claim (step 2), records a delivery D-n in `evidence/decisions-log.md` naming the line and the merged
  PR, merges that fix PR by the stage loop's merge command, releases the claim and ends. The next
  trigger starts the next stage. (INV-3 of `merge-ready.sh` is unchanged: it still refuses a note whose
  Open is not `none`.)
- **Every other line needs the owner.** The lead raises it once per EPIC through the runtime's
  decision channel (in Orca, a Needs-you item), quoting the Open lines and naming `answer <id>: <text>`
  as the way to clear them. Raising records a delivery D-n titled `open raised to owner` in
  `evidence/decisions-log.md` on the base, with the Open text; before raising, look for that D-n with
  the same text and, if present, end in one line. The hourly tick must not repeat it.

## The owner's three Prompts

Each names the EPIC, and the loop handles it after its own claim. No other start bypasses the
precheck.

- `answer <id>: <text>`: clear `## Open`, mark the PR ready, resume the stage.
- `accept <id>`: the acceptance of the close PR, which only the owner gives.
- `reject <id>: <text>`: log the rejection in `evidence/decisions-log.md` and plan a fix stage.

The bot's own prompt holds only: follow this page.
