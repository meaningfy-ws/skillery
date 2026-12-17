# EPIC: roadmap-lead — the lead takes the next ready EPIC from the roadmap and delivers it

**Parents:** `orca-binding`, `branch-discipline` and the roadmap row `acceptance-report` (all merged here, DEC-1); `hook-driven-sessions`, `initiative-flow`, `roadmap-spine` (archived); specs `epic-delivery`, `stage-automation`, `merge-policy`, `release-lifecycle`, `roadmap`; `inputs/seeds/bot-findings-2026-12-16.md`.
**Starts after:** none

Shares `skills/epic-delivery/` with `workflow-contract` and `lean-shaping-planning`, and
`skills/epic-planning/` with `lean-shaping-planning`, and the roadmap files with `roadmap-dates`:
all start, and the second to land rebases (DEC-15).

## Why

The `skillery-lead` bot already starts the next stage of an EPIC under way when a stage PR merges.
It cannot start a new, gated EPIC by itself (seed, gaps G1 to G7):

- Nobody merges a plan PR that already holds a gated PLAN, so "next stage after merge" never fires.
- It reads prose, not `openspec/roadmap.yaml`: it does not check whether the EPIC is listed or its
  group deferred, and it misreads several dependencies.
- No claim stops a second lead, and nothing finds an EPIC that stalled.
- Its rules live in three automation prompts, apart from the skills.
- Branches and worktrees multiply. The cleanup of 2026-12-16 took 15 worktrees down to 2.

Three EPICs each planned a piece, with two different claims. The owner merged them into this one
(2026-12-16), so that the roadmap becomes the lead's one work queue.

## Appetite

**VERY LARGE.** It cuts across the delivery method (the lead, the branch lifecycle, the close), the
roadmap tool and the bot's binding; the bot's rules migrate out of its prompts. It is delivered in
stages. The PLAN starts from two gated PLANs, `branch-discipline` and `orca-binding`, as they stand
at `9ffea2a1`; it re-derives them, it does not copy them.

## Solution outline

Outcomes:

- **The roadmap is the queue.** Take an EPIC that is listed in an active group, with a gated PLAN
  and every `starts_after` EPIC archived. Its stage 1 starts with no person once its plan PR
  merges. Each later stage starts when the stage before it merges. If that event was missed, or the
  session died, the stage starts within one hourly tick. An EPIC in a deferred group never starts.
- **One way in.** Every start, by an event, the tick or a manual Prompt, runs one roadmap command
  and takes one claim. Two starters never both start an EPIC.
- **One EPIC, one branch, one worktree, nothing left behind.** This is `branch-discipline`, whole:
  - the lifecycle in `meaningfy-git-workflow`;
  - the census;
  - the close-out at archive;
  - the roadmap merge driver and worktree setup;
  - the same-day hotfix back-merge.
- **The lead stops only where the owner decides.** That means the acceptance report, a scope change,
  a breaking public interface, an open question, or a red base.
- **The rules live in the skills.** The bot's prompts shrink to pointers, and the owner installs them.

How, in delivery order:

1. **Spike** (owner steps). Orca's Worktree Location (`branch-discipline` DEC-1). Then check that a
   bot automation takes a schedule and a precheck, and that a live session can be seen in a worktree
   (`orca-binding` S-6, S-8, S-9).
2. **The branch lifecycle, census and claim** (`branch-discipline` stages 1 and 2).
3. **The queue.** `python -m tools.roadmap next` prints what may start, in roadmap order (DEC-5).
4. **The lead's loop**, in `epic-delivery`. On a merge or a tick it runs `next` and the guards, then
   claims, then either merges a gated plan PR or delivers the named stage (DEC-6 to DEC-8, DEC-12).
5. **The close.** It writes the acceptance report and stops for the owner. On `accept` it runs the
   docs stage, the archive and the close-out (DEC-10, `branch-discipline` DEC-4).
6. **The merge driver, the setup and the back-merge** (`branch-discipline` stages 4 and 5).
7. **The binding page.** It ships the bot's new prompts for the owner to install: two automations
   in place of three. It also ships the acceptance demo (DEC-6, DEC-11).

## Key decisions

Carried as they stand, and cited, not restated:

- `branch-discipline` DEC-1 to DEC-13: the owner's, validated 2026-12-16.
- From `orca-binding`:
  - `orca-binding` DEC-2: state lives in the repository;
  - `orca-binding` DEC-8: the lead commits;
  - `orca-binding` DEC-12: a manual Prompt still works;
  - `orca-binding` DEC-18: the bot is the one runtime;
  - `orca-binding` DEC-21: `## Next` is read through `check-handover.py`.

- **DEC-1** (owner, 2026-12-16) One EPIC absorbs `orca-binding`, `branch-discipline` and the
  `acceptance-report` row whole. The first two are parked, and the row is deferred as merged.
  Because: two claims, three homes for the bot's rules, and the roadmap bot reserved for "a later
  EPIC". So: the PLAN is derived anew from both gated PLANs. Not: keeping `branch-discipline`
  separate and first (recommended; it would have kept this EPIC LARGE).
- **DEC-2** (owner) The stage run as Orca workers is deferred to a new row, `orca-workers`. That
  covers `orca-binding` DEC-9, DEC-10, D-3, D-4, D-6, `worker-spec.sh` and checks S-1 to S-5 and
  S-7. Because: it is how a stage runs, not which EPIC runs next. So: the lead starts its workers as
  `SOUL.md` says today.
- **DEC-3** (owner) The lead goes alone up to the acceptance report. It merges a gated plan PR
  (DEC-8), starts stage 1, runs every stage and stops at the report. It starts only what `next`
  prints, so never an EPIC that is unlisted or deferred. Because: code flows without asking; the
  owner keeps the accept.
- **DEC-4** (owner) The red-`develop` fix ships first as its own direct PR. That fix: the hand-over
  commit leaves the roadmap pages stale. This EPIC assumes it has merged. Because: a stage on a red
  base is refused (DEC-12).
- **DEC-5** (by recommendation) The roadmap is the only queue. `python -m tools.roadmap next
  [--json]` prints one line per startable item, `<id> <stage> <task> ready|next`:
  - `ready`: stage 1 of a listed EPIC in an active group, PLAN gated, every `starts_after` archived;
  - `next`: the open task that `## Next` of a delivering EPIC's `handover.md` names on the base.

  The order is the group order, then the yaml order. It shares the page's derivation. Because: G2 and
  G3, and roadmap INV-5 already keeps each proposal's `Starts after:` line equal to the yaml. So: no
  prompt parses prose. Not: `orca-binding` D-9's read of the Markdown page's column 5.
- **DEC-6** (by recommendation) One automation, "Roadmap lead", with two triggers: `pr_merged` on
  `develop` and an hourly tick. Both use the same precheck and the same prompt. It replaces "Next
  stage after merge" and "Plan shaped EPICs". "Fix failed CI on a stage PR" stays. Because: one
  path, and `lean-shaping-planning` makes the planning worker redundant (G6). So: if the spike
  refutes the tick, the tick is cut by a logged re-shape, and the event and a manual Prompt remain
  (`orca-binding` DEC-25).
- **DEC-7** (by recommendation) One claim: the worktree claim of `branch-discipline` DEC-13 (one
  per worktree, live by pid, no lease). A starter takes the claim on `.worktrees/<id>` with kind
  `stage`, and records the task. A dead holder over a clean tree is taken over: that is how a
  stalled EPIC resumes. `orca-binding`'s `claims` file and `--stale-hours` lease go. A `starts` log
  stays, only to count the daily cap. Because: one EPIC has one worktree, so one claim covers both
  (`branch-discipline` RISK-8). Not: two claims, or a time lease (`branch-discipline` rejected it).
- **DEC-8** (by recommendation) The lead merges a plan PR when five things hold:
  - it is not a draft (marking it ready is the owner's consent);
  - the last line of `evidence/clarity-gate.md` passes, or names its accepted DEC ids;
  - the closing decision round is recorded;
  - the local gates are green;
  - its body names `openspec/changes/<id>`.

  Because: G1. So: a draft waits for the owner.
- **DEC-9** The branch lifecycle is `branch-discipline`'s, single-sourced in `meaningfy-git-workflow`.
  Its design (`branch-discipline` D-1 to `branch-discipline` D-12) and invariants are the base of
  this PLAN's branch stages.
- **DEC-10** The acceptance report moves from the bot's prompt (its step 4) into `epic-delivery`'s
  close. The report is `evidence/acceptance-report.md`, opened as a close PR the lead never merges.
  The owner replies `accept <id>` or `reject <id>: …`. Because: the report is method, not binding
  (the `acceptance-report` row).
- **DEC-11** The lead's rules have one home: a new `epic-delivery` reference for the loop, and
  `meaningfy-git-workflow` for branches. `docs/environment/orca-bot.md` ships the prompts and
  `SOUL.md` lines, which point to them, and the owner installs them (`branch-discipline` DEC-7,
  `orca-binding` DEC-20). No agent edits the bot.
- **DEC-12** (carries `orca-binding` DEC-7, DEC-15, DEC-16) The guards run before any start. Nothing
  starts in any of these cases:
  - the base head is red;
  - the EPIC is live: an open PR, a dirty worktree, a live claim, or `## Open` other than `none`;
  - a cap is reached: 3 starts a day, 2 live EPICs (defaults; the owner sets them as flags at
    install, design D-7).
- **DEC-13** The spike goes first. The owner sets Orca's Worktree Location, and an Orca run outside
  `skillery` waits for a dated approvals row (`orca-binding` DEC-11). The spike gates only what
  depends on it: the location and the tick.
- **DEC-14** The live bot keeps running as it is until the owner installs the new prompts (task in
  the last stage). Because: an accepted EPIC's starter is never disabled (`orca-binding` DEC-18).
- **DEC-15** (owner, 2026-12-16) `roadmap-lead` takes `orca-binding`'s place in the token-economy
  MVP initiative. `roadmap-dates`, which the owner ordered after `branch-discipline`, starts after
  none. Because: it only shares files, and a VERY LARGE EPIC would hold it up. So: the second to
  land rebases.

## Rabbit-holes

- A clever scheduler: no scores, no estimates. The order is the owner's yaml order (RISK-1).
- Rebuilding what `hook-driven-sessions` delivered: `check-handover.py`, `stage-feed.py`,
  `stop-gate.py` and the bot are reused.
- A clever census or claim: one file per worktree, no daemon, no heartbeat (`branch-discipline`).
- Orca internals: only the documented settings and commands. A refuted spike check cuts its part.
- Two EPICs live at once: allowed up to the cap. The second to land rebases (RISK-2).

## No-gos

- No shaping or planning by the lead. It starts only gated EPICs.
- No Orca-worker binding inside a stage (DEC-2), and no navigator change (`next-session-note` stays
  deferred).
- No hosted service, Remote Orca Server, second machine or chat channel (`orca-binding` X-9).
- No agent edits the bot's prompt, `SOUL.md`, hooks or settings (DEC-11).
- No hook that denies a git command, and no deletion outside the close-out (`branch-discipline`).
- No new key in `openspec/roadmap.yaml`. `roadmap-dates` owns dates and targets.
- No accept by the lead. Every EPIC is accepted by the owner.
- No change to the steps of the stage loop. Only who starts it, and when, changes.

---

## What Changes

- `tools/roadmap/`: the `next` command and its tests.
- `skills/epic-delivery/`:
  - a new reference for the roadmap lead;
  - the close gains the acceptance report and the close-out;
  - the branch text becomes citations;
  - the claim at Prepare.
- `skills/epic-delivery/scripts/`: the precheck and the automation renderer.
- `skills/meaningfy-git-workflow/`: the branch lifecycle, census, claim, close-out, merge driver and
  worktree setup (`branch-discipline`).
- `skills/epic-planning/SKILL.md`: the shaping end releases the claim.
- `skills/meaningfy-release/`: the same-day back-merge.
- `Makefile` (`branches`, `worktree-setup`), `.gitattributes`, `hooks.yaml` (`stage-feed`).
- `docs/environment/orca-bot.md`: two automations to install, `SOUL.md` lines (**BREAKING** for the
  installed bot until the owner reinstalls).
- `tests/features/` (`@manual`), `docs/rules/` P-0012 (through `rulebook`), `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `roadmap-lead`: the queue, the starters and their guards, the claim at a start, the plan PR rule,
  and the stop at acceptance.
- `branch-lifecycle`: from `branch-discipline`, unchanged in scope.

### Modified Capabilities

- `epic-delivery`: the close holds the acceptance report and the close-out; branch mechanics are
  cited.
- `stage-automation`: one "Roadmap lead" automation, event and tick; every starter claims; the
  census line at session start.
- `release-lifecycle`: the same-day hotfix back-merge.
- `roadmap`: a `next` command beside the pages.

## Impact

- Bundles: core (`meaningfy-git-workflow`) and building (`epic-delivery`, `epic-planning`,
  `meaningfy-release`).
- `tools/roadmap`, the `Makefile`, `.gitattributes`, the `stage-feed` hook.
- The owner's Orca settings and the bot's install text.
