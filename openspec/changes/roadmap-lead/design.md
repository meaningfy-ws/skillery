> Derives from: EPIC `roadmap-lead` (`proposal.md`, DEC-1 to DEC-15; invariants I-1 to I-4 and RISK-1 to RISK-4 in `inputs/qa.md`).

## Context

The bot `skillery-lead` starts a stage only from a merge event, reads proposal prose, and keeps its
rules in three prompts (`docs/environment/orca-bot.md`). Two gated PLANs fed this one. They are
read with `git show 9ffea2a1:openspec/changes/<name>/design.md`. `branch-discipline` D-1 to D-12
are the design of the branch stages (2, 5 and 6), cited, not copied; D-2 lists the changes. From
`orca-binding` this PLAN keeps only the starter and its guards, re-derived as D-3 to D-7. The tick,
the bot form of a precheck and the session's pid are unverified, so the spike goes first (D-1).

Existing code this PLAN edits:
- `tools/roadmap/cli.py` `run`: called by `__main__.py`, the `skillery-roadmap` entry point and
  `tests/test_roadmap_cli.py`.
- `skills/epic-delivery/scripts/stage-feed.py` `feed`: called by `main` and `tests/test_stage_feed.py`.

- `skills/epic-delivery/scripts/merge-ready.sh`: run by the stage loop and `tests/test_merge_ready.py`.

The GitNexus index is stale and does not hold these, so their callers come from a text search.

**Succeeds when** the owner marks a gated plan PR ready, and from there the EPIC reaches its
acceptance report with no prompt from a person, while a listed EPIC with an unarchived dependency
does not start. **Fails when** two sessions write one EPIC, a deferred, unlisted or waiting EPIC
starts, or a failure restarts every hour.

## Goals / Non-Goals

**Goals:** the EPIC's five outcomes in seven stages. `make validate` stays green after every task.
**Non-Goals:** the EPIC's no-gos, and the Orca-worker stage run (DEC-2, row `orca-workers`).

## Decisions

### D-1 The spike runs in skillery, by the owner
The owner and the lead record each check as verified or refuted, with its command and Orca's
version, in `evidence/spike.md`. The scratch automation's prompt is "reply ok and stop":

| Id | Check | If refuted |
|---|---|---|
| L-1 | Orca's Worktree Location is `<repo>/.worktrees` (`branch-discipline` D-9) | P-0012 amended (task 7.4) |
| L-2 | A bot automation takes an hourly schedule (`orca-binding` S-9) | the tick is cut by a logged re-shape (DEC-6) |
| L-3 | A bot automation runs on precheck exit 0, skips on exit 1; the record names the precheck's working directory (`orca-binding` S-6) | the prompt runs the precheck first |
| L-4 | `pr_merged` filters on the base branch | the precheck alone guards (it reads the base) |
| L-5 | The session sees `ORCA_HOOK_AGENT_PID` or a `claude` ancestor, and the precheck sees that pid alive | claims carry no pid and stay live until released: no double start, no automatic resume (RISK-8) |

Because: one scratch run prints once and does no work, so no approvals row is needed (DEC-13).
So: stage 1 waits only for the owner's setting; only task 7.1 depends on L-2 to L-4.

### D-2 What changes in the carried branch design
`branch-discipline` D-1 to D-12 stand, with these changes:
- The worktree claim (`branch-discipline` D-11) records an optional `task`; `show --json` prints it.
- For kinds `plan` and `stage`, a dead holder is taken over only over a clean tree, whatever the
  holder string: every bot session shares one. This is how a stall resumes (DEC-7).
- The planner wake-up by PR title goes with "Plan shaped EPICs" (DEC-6). The shaping session ends:
  commit, push, release, then open the PR as a draft.
- Their bot-text task (`branch-discipline` 5.2) becomes task 7.2.

Because: one claim (DEC-7). So: the claim script keeps its one home in `meaningfy-git-workflow`.

### D-3 `python -m tools.roadmap next [--json] [--repo PATH]`
`tools/roadmap/queue.py` holds the pure function `startable(repo, doc, found)`. It reuses
`_positions` and keeps its own set `archived`. It does not reuse `view`'s `finished`, which also
counts delivered EPICs. In group order, then yaml order, it yields `Item(id, stage, task, kind)`:

- **`ready`**: the group is not `deferred-epics`, the position label is `gated <score>` (no task
  ticked), and every
  `starts_after` id is archived. `stage` is 1 and `task` is the first unchecked task of stage 1.
- **`next`**: the position kind is `delivering`, and `## Next` of `handover.md` names `task n.m`,
  unchecked in `tasks.md`. `stage` is n and `task` is n.m.
- **`close`**: the position is `delivered` and `## Next` starts with `Accept`. The line is
  `<id> close - close`.

Text output is one line per item, `<id> <stage> <task> <kind>`. `--json` prints `{"startable":
[...], "delivering": [ids]}`. Exit codes: 0 with or without items, 1 on a source error, 2 on a bad
call. `cli.run` sends an argv that starts with `next` to the queue parser; every other argv behaves
as today. Because: DEC-5. So: no prompt parses prose.

### D-4 The precheck, `skills/epic-delivery/scripts/lead-precheck.py`
Call: `lead-precheck.py --repo <abs> --claim-script <path> [--base develop] [--max-per-day 3]
[--max-live 2] [--peek]`. It is stdlib Python and never writes to the repo. In order:

1. **Base.** Run `git fetch -q origin <base>`. If `gh run list --commit <head> --json conclusion`
   holds `failure` or `timed_out`, print `base head is red` and exit 1. A pending or absent run is
   not red.
2. **Daily cap.** If today's lines for this repo in the attempts log reach `--max-per-day`, exit 1.
   A day is the UTC date.
3. **Live set.** An EPIC is live when any of these holds:
   - an open PR's body names `openspec/changes/<id>`;
   - the worktree of `feature/<id>` (from `git worktree list --porcelain`) is dirty;
   - `<claim-script> show --json` there reports a live claim;
   - `## Open` of its note on the base is not `none` (`check-handover.py`'s `section`);
   - its position is `delivering`.
4. **Plan PRs first.** A plan PR that passes D-5's checks prints `<id> plan <pr> plan`. Each PR head
   is read with `git fetch origin pull/<n>/head` and `git show FETCH_HEAD:<path>`. A plan item ignores its own PR as a live reason, is skipped for every
   other live reason, and is not counted by `--max-live`.
5. **Then `next` on the base.** Extract `git archive origin/<base>` into a temporary folder and run
   `<repo>/.venv/bin/python -m tools.roadmap next --json` there, falling back to `python3` as
   `merge-ready.sh` does. Take items in order:
   - skip an item whose EPIC is live, unless the item is `next` or `close` and its only live reason
     is `delivering`;
   - skip a `ready` item when the live set already has `--max-live` ids.
6. **Print** the first item left, append `<utc-iso> <repo> <line>` under `flock` to
   `${XDG_STATE_HOME:-$HOME/.local/state}/skillery-lead/attempts`, and exit 0. With none left,
   exit 1. `--peek` prints and appends nothing.

Errors: `git`, `gh`, the archive, `next` or the claim script failing exits 2 with one stderr line.
Because: DEC-5, DEC-7 and DEC-12; a tick costs no model call, and every printed attempt counts
toward the cap, whatever happens next. So: the precheck reads; the session claims.

### D-5 The plan PR rule
A plan PR merges when all of these hold:
- **Not a draft.** The PR was opened as a draft (D-2), and the lead never marks one ready.
- **Head and body.** The head is `feature/<id>` and the body names `openspec/changes/<id>`.
- **Listed.** `<id>` is in the head's yaml and outside `deferred-epics`.
- **Gated on the head.**
  - `design.md` and `tasks.md` are present.
  - The last run line of `evidence/clarity-gate.md` passes, or names its accepted DEC ids
    (`derive._gate_score`).
  - `evidence/decisions-log.md` holds a line with `closing round · answered`, written only after
    the owner answers.
- **Local gates green.** The session runs `make validate` on the head, then `merge-ready.sh
  local-gates <pr> <head> <id>`, then `gh pr merge --merge`.

Every outcome other than "merged" sets the PR back to draft (`gh pr ready --undo`) and comments the
reason: red gates, a conflict, a required review, or branch protection. Because: DEC-8. A draft is
never retried. So: `epic-planning`'s closing round writes that log line (task 4.5).

### D-6 The lead's loop, `skills/epic-delivery/references/roadmap-lead.md`
One session runs on each trigger:
1. Run the precheck with `--peek` (without `--peek` when L-3 is refuted). If it prints nothing, end
   in one line.
2. Create `.worktrees/<id>` on `feature/<id>` if it is missing, per `meaningfy-git-workflow`. Run
   `take <kind> --task <task>` there; if refused, end with a line naming the holder. Then bring the
   worktree up to date.
3. **`plan`:** follow D-5, then release.
4. **`next` or `ready`:**
   1. Run the stage loop, unchanged.
   2. Commit and push the hand-over.
   3. Release the claim **before** `gh pr merge`, so that the merge event finds the EPIC free.
5. **`close`:** write the acceptance report (D-8), open the close PR, release, end.

**A stop for the owner** (an open question, a scope change, a breaking interface) commits the
question under `## Open` and pushes. The session marks the stage PR as a draft, releases and ends.
The EPIC reads live until the owner answers.

**The owner's three manual Prompts** each name the EPIC, and the loop handles them after its own
claim: `answer <id>: …`, `accept <id>`, `reject <id>: …`. On `answer`, the session clears
`## Open`, marks the PR ready and resumes the stage. No other start bypasses the precheck.
Because: DEC-3 and DEC-12. So: the bot's prompts hold only "follow `roadmap-lead.md`".

### D-7 The automation renderer, `skills/epic-delivery/scripts/lead-automation.py`
It prints, and never runs, one `orca automations create` per trigger: `github.pr_merged
in=meaningfy-ws/skillery` (with the base filter when L-4 holds), and an hourly schedule in the form
L-2 recorded. Both use the name stem "Roadmap lead", the same prompt and the same precheck.

The precheck is a `sh -c` that resolves the newest installed `meaningfy-building` and
`meaningfy-core` as the hook commands in `docs/environment/orca-bot.md` do. It passes `--claim-script` from the core plugin and the cap flags
(defaults 3 and 2). The prompt is `Act as the roadmap lead: follow
skills/epic-delivery/references/roadmap-lead.md; unattended run.`

Because: DEC-6, DEC-11 and DEC-14. So: the owner sets the caps as flags at install. This replaces
DEC-12's approvals row, since nothing runs outside skillery; it is to validate in the closing round.

### D-8 The close
`references/stage-loop.md` replaces "After the last build stage … accept, docs and archive follow in
the same session" with the close below. It holds the old prompt's step 4: the report's eight
sections, plain British English, at most two pages, and the demo rule of
`verification-validation.md`.

The report goes in `evidence/acceptance-report.md`, opened as the PR `docs: <id> acceptance
report`, which the lead never merges. Then:
- on `accept <id>`, the lead adds `evidence/acceptance.md`, merges the close PR, runs the docs
  stage, then the archive, then the close-out (`branch-discipline` D-4);
- on `reject <id>: …`, it logs the rejection in `evidence/decisions-log.md` and plans a fix stage.

Because: DEC-10. So: an unanswered close PR keeps the EPIC live.

## Delivery decisions

### D-9 The spike refuted L-1 and L-4 (2026-12-16)
`evidence/spike.md`, Orca 1.4.310. **L-1 refuted:** `orca worktree create` put its worktree under
`~/orca/workspaces/agent-skills/`, not `<repo>/.worktrees`. So task 7.4 amends P-0012 to one place
per tool (Orca's folder for Orca, `.worktrees/` for the rest, the worktree named `<id>` either way).
Undo: set the Worktree Location and repeat L-1; if it verifies, 7.4 confirms P-0012 unchanged.
**L-4 refuted:** `pr_merged` takes no base filter (`Unknown filter "base=…"`). So the precheck alone
guards the base, the fallback already named in D-1; task 7.1 sets no base filter on the rule.

## Algorithm / approach

A merge or a tick wakes the automation. The precheck costs no model call. On exit 0, a session runs
D-6: claim, then plan, stage or close, then release, then end. The next merge wakes the next start.
Retries are safe: the precheck only reads and logs, `take` converges, and a refused session ends.

**Example 1, the plan merge.** `demo` is in `normal`, with `starts_after: []`. The owner marks its
draft PR #9 ready, after the gate passes and the line `closing round · answered` is written. The
tick prints `demo plan 9 plan`. The session claims, `make validate` is green, and it merges. The
merge event's precheck then prints `demo 1 1.1 ready`, and stage 1 runs.

**Example 2, waiting and deferred.** `b` has `starts_after: [demo]`. Nothing prints for `b` while
`demo` is `delivered` and unaccepted; only `demo close - close` prints. A gated `c` in
`deferred-epics` never prints.

**Example 3, a stall.** A session dies after the claim, before any PR, over a clean tree. The next
tick prints `demo 2 2.1 next`, and the new session takes over the dead claim. Over a dirty tree,
nothing prints, and the census shows `STALE-CLAIM`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Read `Starts after:` prose or the Markdown page | `next --json` | DEC-5 |
| Claim in the precheck | Claim in the session, before any write | the pid must be the session's |
| Update the worktree before `take` | `take`, then update | a second session overwrites a first one's edits |
| Leave a stop with an open, ready PR or none | A draft PR with `## Open` | else the tick restarts it (RISK-5) |
| Start on an event or tick the precheck did not print | Run the precheck | I-2; the owner's three Prompts are the only bypass |
| Merge a stage PR whose note has `## Open` filled | `merge-ready.sh` refuses it (task 4.6) | I-4 |

## Invariants

The branch invariants `branch-discipline` INV-1 to INV-4 carry over, with their tests in tasks 2.2
and 5.1 and stage 6. `branch-discipline` INV-5 is replaced by INV-4 below, which is I-1.

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | (I-3) `next` prints `ready` only for a non-deferred, gated EPIC whose `starts_after` are archived; `next` only for a delivering EPIC whose note names an unchecked task; `close` only for a delivered EPIC whose note starts `Accept` | holds: Example 2; breaks: `b` printed while `demo` is delivered | create: a yaml row or folder added; update: a group moved, a gate line or a tick changed; replace: a note rewritten; delete: a folder archived; bulk: many rows; internal: none, `next` writes nothing | one Hypothesis property over generated docs and folders (`tests/test_roadmap_queue.py`) |
| INV-2 | (I-2) The precheck prints an item only when it is in `next` or is an eligible plan PR, its EPIC is not live (D-4), and the caps allow it | holds: Example 3 dirty; breaks: a start while a PR names the EPIC, or a third ready EPIC while two stage-1 PRs are open | create: a PR opened, a claim taken, an attempt logged; update: a tree dirtied, `## Open` filled; replace: a dead claim taken over; delete: a PR closed, a claim released; bulk: three ready EPICs, `--max-live 2`; internal: `gh` or `git` failing (exit 2) | one example per path, bare remote and stub `gh` (`tests/test_lead_precheck.py`) |
| INV-3 | (I-4) No plan PR merges while a D-5 check fails; no stage PR merges while its note's `## Open` is not `none`; the close PR never merges before `accept` | holds: Example 1; breaks: a stage PR merged with a question open | create: a PR opened not as a draft by hand; update: the gate line set to fail, `## Open` filled; replace: the head force-pushed; delete: the closing line removed; bulk: two plan PRs, one eligible; internal: a merge refused, so back to draft | one example per D-5 check (`tests/test_lead_precheck.py`); `## Open` in `tests/test_merge_ready.py`; the close in `@manual` 7.3 |
| INV-4 | (I-1) At most one live claim per worktree; for kinds `plan` and `stage` a dead claim is taken over only over a clean tree, whatever the holder string, since bot sessions share one | holds: Example 3; breaks: a second bot session takes a dead claim over a dirty tree | create: two concurrent `take`s; update: a re-take by the live owner; replace: a dead claim, clean or dirty tree; delete: `release` by a non-holder, `--force`, the worktree removed; bulk: none, one file per git directory; internal: the holder's pid ends | one Hypothesis property over claim states, holders and pid liveness, plus a two-process example (`tests/test_worktree_claim.py`) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `gh` offline, fetch or claim script fails | non-zero exit | precheck exit 2; next tick |
| Base head red | `gh run list` | nothing starts |
| Merge event and tick fire together | both print | the second `take` is refused before any write; it ends |
| Session dies before `take` or the worktree cannot be made | an attempt logged, no claim | retried at most `--max-per-day` times a day |
| Session dies after `take`, tree clean, no PR | dead pid | resumed at the next tick (Example 3) |
| Session dies with a dirty tree or an open PR | live (D-4) | nothing starts; the census and the PR show it (RISK-6) |
| Stop for the owner | draft PR, `## Open` | live until `answer <id>` |
| Plan PR not merged, for any reason | `gh pr merge` or the gates | back to draft, with a comment |
| Claim released after the merge by mistake | the merge event sees it live | the tick starts it (RISK-9) |
| Caps reached | attempts log, live set | exit 1 |
| Precheck path gone after a plugin update | Orca's skipped record | re-render (D-7); a manual Prompt meanwhile |
| Old and new automations both installed | two sessions | the claim lets one through; the install deletes the old ones (task 7.2) |

## Risks / Trade-offs

- **RISK-1** (qa) A stale roadmap starts the wrong EPIC. Likelihood low, impact a wasted stage.
  Mitigated: `next` reads the yaml and folders, never the pages. To accept.
- **RISK-2** Two live EPICs edit one file. Likelihood medium, impact a rebase. Mitigated: the cap;
  the second to land rebases. To accept.
- **RISK-3** The spike refutes L-2 or L-3. Likelihood medium, impact no tick or one model call per
  event. Mitigated: D-1's fallbacks. To accept.
- **RISK-4** VERY LARGE delays `roadmap-dates` (DEC-15). Likelihood certain. To decide by the owner.
- **RISK-5** A failure restarts every hour. Likelihood low after D-4 to D-6, impact cost. Mitigated:
  attempts count toward the cap, and drafts. To accept.
- **RISK-6** A session that dies with an open PR never resumes alone. Likelihood low, impact delay;
  a person looks. To accept.
- **RISK-7** The claim is advisory, so a person's session without a claim is not stopped. Mitigated:
  the dirty-tree guard. To accept.
- **RISK-8** The bot acts as the owner's GitHub account, so "marked ready" cannot be attributed.
  Mitigated: plan PRs open as drafts, and the lead never marks one ready. Also, if L-5 is refuted,
  no stall resumes alone. To accept.
- **RISK-9** Without L-2, a merge whose session released late waits for a person. To accept.

The branch risks `branch-discipline` RISK-1 to `branch-discipline` RISK-10, accepted by the owner,
carry over under that name; a bare RISK-n here is this PLAN's.
Tests moved: none.

## Open Questions

None. The owner's validations go to the closing round.
