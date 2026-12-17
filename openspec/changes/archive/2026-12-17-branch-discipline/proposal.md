# EPIC: branch-discipline — one EPIC, one branch, one worktree, and nothing left behind

**Dropped:** 2026-12-17 by owner decision (skillery development halted). Merged whole into `roadmap-lead`, archived 2026-12-17; no spec delta merged here.

**Parked:** 2026-12-16. Merged whole into [`roadmap-lead`](../archive/2026-12-17-roadmap-lead/proposal.md) by the owner (its DEC-1, DEC-9); resumes only if the owner splits it back out. What moved: `../roadmap-lead/inputs/merge-2026-12-16.md`; the gated PLAN is at `9ffea2a1`.

**Starts after:** none

Shares `skills/epic-delivery/` and `docs/environment/orca-bot.md` with `orca-binding`, and
`skills/epic-delivery/` with `workflow-contract`. All three start; the second to land rebases.

Golden-thread parents:
- The failure record: `inputs/seeds/cleanup-analysis-2026-12-16.md`.
- `initiative-flow` DEC-1 to DEC-4, DEC-13 and DEC-15 (archived 2026-12-15).
- The rule P-0012.
- `orca-binding` DEC-9, DEC-15 and DEC-20.
- The `skillery-lead` bot of `hook-driven-sessions`.
- The `epic-delivery`, `stage-automation` and `release-lifecycle` specs.

## Appetite

**LARGE.** Several related capabilities, and a boundary moves:

- branch and worktree mechanics leave `epic-delivery` and the bot's prompt for
  `meaningfy-git-workflow`;
- two scripts, a census and a merge driver;
- a setup target;
- a rule for `meaningfy-release`.

## Why

On 2026-12-16, cleaning up took 15 worktrees down to 2 and deleted 42 merged branches. It
hand-resolved five PRs and rescued two commits that existed only on a laptop. Every conflict was in
a generated file or a duplicated section, never in code.

The rules existed: "one EPIC, one branch", P-0012 and the prefix table. But two things went wrong:

- Nothing checked them, nobody owned the cleanup, and the standard sat partly in a bot prompt.
- Orca and Claude Code create branches and worktrees at their own defaults.

Bots now start stages unattended, so every miss compounds.

## Solution outline

Outcomes:

- At any time, each live EPIC has exactly one branch and one EPIC worktree, wherever it was made.
- Any stray worktree or branch, or any unpushed commit, is reported at the next session start.
- Nothing of an EPIC outlives its archive.
- The roadmap pages never conflict.

How:

1. **One owner for the mechanics.** `meaningfy-git-workflow` gains a branch and worktree lifecycle:
   - the location (DEC-1) and the prefixes (DEC-11);
   - the EPIC branch kept across stages, resynced right after each stage merge, with every commit
     pushed the same day (DEC-10);
   - task branches for parallel builders (DEC-5, DEC-6);
   - the close-out (DEC-4).

   `epic-delivery` and the bot cite it (DEC-7, DEC-9).
2. **A census** (`make branches`). It reports, never deletes, against the derived set of live
   changes (DEC-12):
   - worktrees and branches, local and remote;
   - unpushed commits and dirty trees.

   It runs at the bot's session start and in the Assessment session (DEC-3).
3. **A close-out at archive**, guarded by the census (DEC-4, I-3).
4. **A merge driver** that regenerates the roadmap pages instead of conflicting, installed by
   **`make worktree-setup`**, which also links `.venv` and `node_modules` (DEC-8).
5. **The same-day hotfix back-merge** in `meaningfy-release` (DEC-2).
6. **One writer per worktree:** a claim in the worktree's private git directory, taken before the
   first write and released at the end. The census shows it (DEC-13).
7. **The Orca spike first:** set skillery's Orca Worktree Location and prove one worktree lands in
   `<repo>/.worktrees/<id>` (DEC-1).

Invariants I-1 to I-4 are in `inputs/qa.md`, with I-5 (one writer per worktree, DEC-13) confirmed
by the owner; the design half restates them with their tests.

## Key decisions

Every decision is the owner's, 2026-12-16, unless marked by recommendation. Reasons are in
`inputs/qa.md`.

- **DEC-1** One location for every tool, `<repo>/.worktrees/<id>`, kept by setting Orca's
  per-project Worktree Location (stablyai/orca#27015).
  - The stage 1 spike proves it with one Orca-created worktree. If the spike fails, P-0012 is
    amended to one place per tool: Orca's folder for Orca, `.worktrees/` for the rest, with the
    worktree named `<id>` either way.
  - Rejected: amending P-0012 before trying; moving every worktree to Orca's folder.
- **DEC-2** The scope is four pieces:
  - the lifecycle rules;
  - the census;
  - the roadmap merge driver;
  - the same-day back-merge rule.

  Rejected: the driver or the back-merge as later work.
- **DEC-3** The census reports and blocks nothing. It runs at the bot's session start, as a line
  from the `stage-feed` hook, and in the Assessment session.
  - This reverses `initiative-flow` DEC-13 for the census only.
  - Rejected: a deny hook on branch and worktree commands, since Orca and Claude Code name branches
    themselves; a census that runs only on demand.
- **DEC-4** The close-out is part of the EPIC's archive.
  - After the archive PR merges, the lead removes the EPIC worktree and any task worktree, deletes
    the local and remote branches, and prunes.
  - It refuses on an unpushed commit or a dirty tree (I-3).
  - This replaces `initiative-flow` DEC-3's cleanup in the occasional Assessment session.
  - Rejected: the owner confirming each deletion.
- **DEC-5** Task branches are for parallel builders only.
  - A stage with one builder works on `feature/<id>` in the EPIC worktree, keeping `orca-binding`
    DEC-9.
  - Parallel builders each get `feature/<id>-t<n>-<m>` off `feature/<id>`, in a child worktree
    `<id>--t<n>-<m>`. The name uses a hyphen, never `feature/<id>/…`, because git refs cannot nest.
  - This overrides `initiative-flow` DEC-2, and the bot prompt's "workers create no branch", for
    parallel stages.
  - Rejected: detached child worktrees with no branch (the recommendation); task branches for every
    builder.
- **DEC-6** A task branch returns by a PR into `feature/<id>` whose body names
  `openspec/changes/<id>`.
  - The lead merges it with a merge commit after the stage's review, uses `--delete-branch`, and
    removes the child worktree.
  - Local gates run once, on `feature/<id>`, before the stage PR.
  - Rejected: a local merge without a PR.
- **DEC-7** The bot's branch rule leaves its prompt. `docs/environment/orca-bot.md` ships the
  shorter prompt and the `SOUL.md` lines, which point to `meaningfy-git-workflow`. The owner
  installs them (`orca-binding` DEC-20 stands). Rejected: an agent editing the bot.
- **DEC-8** `make worktree-setup` links `.venv` and `node_modules` from the main checkout and
  installs the merge driver. It is Orca's repo setup hook for skillery. Rejected: a full install in
  each worktree.
- **DEC-9** Branch and worktree mechanics are single-sourced in `meaningfy-git-workflow`;
  `epic-delivery` cites them. Rejected: both skills stating them, the cause of their disagreement
  today.
- **DEC-10** The EPIC branch lives from stage 1 to the archive.
  - Right after a stage merges, it is resynced with `develop` before any new commit.
  - Every commit is pushed the same day.
  - The roadmap is regenerated just before each stage PR.
  - A commit after a stage merge that is not in a PR is a stop.
  - Rejected: a short-lived branch per stage.
- **DEC-11** The only branch prefixes are `feature/`, `release/` and `hotfix/`, with no author or
  tool prefix. Docs, fix and chore work go under `feature/<descriptor>`.
- **DEC-12** (by recommendation; validated by the owner, 2026-12-16) No typed branch field. A live EPIC's branch is
  derived as `feature/<id>` for each change folder not archived. Rejected: a roadmap Branch column
  kept by hand, which is state that goes stale.

**Amendment of 2026-12-16 (logged; the owner's).** Why: an hour after shaping, two sessions wrote
one worktree at once. The bot's "Plan shaped EPICs" started a planner in `feature/roadmap-dates` while
the shaping session was still committing there (`inputs/seeds/planning-collision-2026-12-16.md`).
DEC-1 sends every session to the one EPIC worktree, but nothing says who may write there now. The bet
holds and gains one rule; it is not a re-shape.

- **DEC-13** (the owner, 2026-12-16) One writer per worktree.
  - **Claim.** A session takes the worktree's claim before its first write and releases it at its
    end. A live claim held by another session makes it stop in one line, naming the holder.
  - **Dead holder.** A dead holder's claim over a clean tree may be taken over. Over a dirty tree it
    waits for a person, as `orca-binding` DEC-15 already requires.
  - **Shaping.** A shaping session releases its claim, then opens its PR as its last act, titled
    `docs: shape the <id> EPIC` (or `… initiative`).
  - **The bot.** The bot's planner and stage sessions take the claim first. "Plan shaped EPICs"
    filters on `docs: shape the`, which the owner installs (DEC-7).
  - **Ownership.** The claim is the generic writer lock and lives in `meaningfy-git-workflow`.
    The start-once claim of `orca-binding` DEC-20 stays its own and takes this one too, whichever
    lands second.
  - **Rejected:**
    - a deny hook (DEC-3);
    - a time-only lease;
    - relying on the bot to notice a live session.

## Rabbit-holes

- **A clever census.** It reads:
  - `git worktree list`;
  - local and remote refs;
  - `git status` and the ahead count of each worktree;
  - the folders under `openspec/changes/`;
  - `gh pr list`.

  No daemon, and it never deletes. It writes no state; it reads the claims of DEC-13.
- **A clever claim.** One file per worktree, a process check and a lock. No heartbeat, no lease
  renewal, no server.
- **Orca internals.** Only the documented per-project setting and `--setup run`. If the spike
  fails, take DEC-1's fallback and do not dig.
- **The `CHANGELOG.md` conflict in back-merges.** The rule is same-day. A changelog merge driver is
  not in scope.
- **The live `orca-binding`.** Its sweep reuses `feature/<id>` (`orca-binding` DEC-15), which this EPIC keeps.
  Its edits to `epic-delivery` and `orca-bot.md` are rebased onto, not redone.

## No-gos

- No bot that takes EPICs from the roadmap and delivers them stage by stage. That is a later EPIC
  the owner will specify, after `orca-binding`.
- No agent edits the bot's prompt, `SOUL.md`, hooks or settings: the owner installs them (DEC-7).
- No hook that denies a git command (DEC-3).
- No automatic deletion outside the close-out; the census only reports.
- No change to the roadmap file format or its views (`roadmap-spine` owns them, DEC-12).
- No change to commit-message rules or the PR body format beyond the task PR's Trace line.

---

## What Changes

- `skills/meaningfy-git-workflow/`:
  - a branch and worktree lifecycle (a new reference) and the prefix table fixed;
  - the census script and the merge driver with their tests;
  - the worktree claim script with its tests (DEC-13).
- `skills/epic-planning/SKILL.md`: the shaping session releases its claim and opens its PR last
  (DEC-13).
- `skills/epic-delivery/`: `SKILL.md`, `references/stage-loop.md` and
  `references/team-and-briefs.md` cite the lifecycle. The close gains the close-out, and the
  Assessment row drops the cleanup.
- `skills/meaningfy-release/`: the same-day back-merge.
- `Makefile`: `branches` and `worktree-setup`. `.gitattributes` gains the roadmap pages' merge
  driver.
- `docs/environment/orca-bot.md`: the shorter prompt and the `SOUL.md` lines to install, and the
  Orca Worktree Location setting.
- `docs/rules/` P-0012: confirmed, or amended per DEC-1's fallback (through `rulebook`).
- The `stage-feed` hook prints the census line.
- `tests/features/` for the `@manual` scenarios.
- `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `branch-lifecycle`: where worktrees live; branch names; the EPIC branch and task branches from
  creation to close-out; the census and its findings; the generated-file merge driver; worktree
  setup; one writer per worktree.

### Modified Capabilities

- `epic-delivery`: the close removes the EPIC's branches and worktrees. Parallel builders use task
  branches. The mechanics are cited, not stated.
- `stage-automation`: the bot's session start shows the census line, its branch rule points to the
  skill, its sessions take the worktree claim first, and "Plan shaped EPICs" wakes only on a shaping
  PR's title.
- `release-lifecycle`: a hotfix is back-merged into `develop` on the day it is released.

## Impact

- **Bundles:** core (`meaningfy-git-workflow`) and building (`epic-delivery`, `epic-planning`,
  `meaningfy-release`).
- **Tooling:** the repository's `Makefile`, `.gitattributes` and the `stage-feed` hook.
- **Install:** the owner's Orca project setting and the bot's install text.
- **Projects:** every spine-wired project inherits the lifecycle through the skill. The census and
  the merge driver are skillery's tools first.
