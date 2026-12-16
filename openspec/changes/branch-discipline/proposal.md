# EPIC: branch-discipline — one EPIC, one branch, one worktree, and nothing left behind

**Parents:** the failure record `inputs/seeds/cleanup-analysis-2026-12-16.md`; `initiative-flow` DEC-1 to DEC-4, DEC-13 and DEC-15 (archived 2026-12-15); the rule P-0012; `orca-binding` DEC-9 and DEC-15; the `skillery-lead` bot of `hook-driven-sessions`; the `epic-delivery`, `stage-automation` and `release-lifecycle` specs
**Starts after:** none. Shares `skills/epic-delivery/` and `docs/environment/orca-bot.md` with `orca-binding`, and `skills/epic-delivery/` with `workflow-contract`; the second to land rebases.

## Why

On 2026-12-16, cleaning up took 15 worktrees down to 2 and deleted 42 merged branches. It
hand-resolved five PRs and rescued two commits that existed only on a laptop. Every conflict was in
a generated file or a duplicated section, never in code.

The rules existed ("one EPIC, one branch", P-0012, the prefix table), but nothing checked them,
nobody owned the cleanup, the standard sat partly in a bot prompt, and Orca and Claude Code create
branches and worktrees at their own defaults. Bots now start stages unattended, so every miss
compounds: an hour after shaping, the bot's "Plan shaped EPICs" started a planner in
`feature/roadmap-dates` while the shaping session was still committing there
(`inputs/seeds/planning-collision-2026-12-16.md`).

## Appetite

**VERY LARGE** (raised from LARGE, D-13). Several related capabilities, and a boundary moves:

- branch and worktree mechanics leave `epic-delivery` and the bot's prompt for
  `meaningfy-git-workflow`;
- two scripts, a census and a merge driver;
- a setup target;
- a rule for `meaningfy-release`.

## Solution outline

Outcomes:

- At any time, each live EPIC has exactly one branch and one EPIC worktree, wherever it was made.
- Any stray worktree or branch, or any unpushed commit, is reported at the next session start.
- Nothing of an EPIC outlives its archive.
- The roadmap pages never conflict.

How:

1. One owner for the mechanics: `meaningfy-git-workflow` gains the lifecycle; `epic-delivery` and
   the bot cite it (DEC-1, DEC-4 to DEC-7, DEC-9 to DEC-11).
2. A census (`make branches`) that reports, never deletes (DEC-3, DEC-12), and a close-out at
   archive guarded by it (DEC-4, I-3).
3. A merge driver that regenerates the roadmap pages, installed by `make worktree-setup` (DEC-8),
   and the same-day hotfix back-merge (DEC-2).
4. One writer per worktree, by a claim the census shows (DEC-13).
5. The Orca spike first: one worktree must land in `<repo>/.worktrees/<id>` (DEC-1).

Invariants I-1 to I-4 are in `inputs/qa.md`, I-5 (DEC-13) is confirmed by the owner; `design.md`
restates them with their tests.

## Key decisions

The owner's, 2026-12-16, unless marked; reasons are in `inputs/qa.md`.

- **DEC-1** One location for every tool, `<repo>/.worktrees/<id>`, kept by setting Orca's
  per-project Worktree Location (stablyai/orca#27015). So: the stage 1 spike proves it with one
  Orca-created worktree; if it fails, P-0012 is amended to one place per tool (Orca's folder for
  Orca, `.worktrees/` for the rest), the worktree named `<id>` either way. Not: amending P-0012
  before trying; moving every worktree to Orca's folder.
- **DEC-2** The scope is four pieces: the lifecycle rules, the census, the roadmap merge driver and
  the same-day back-merge rule.
- **DEC-3** The census reports and blocks nothing. So: it runs at the bot's session start, as a line
  from the `stage-feed` hook, and in the Assessment session; this reverses `initiative-flow` DEC-13
  for the census only. Not: a deny hook, since Orca and Claude Code name branches themselves.
- **DEC-4** The close-out is part of the EPIC's archive. So: after the archive PR merges, the lead
  removes the EPIC and task worktrees, deletes the local and remote branches, and prunes; it refuses
  on an unpushed commit or a dirty tree (I-3). This replaces `initiative-flow` DEC-3's cleanup in the
  Assessment session.
- **DEC-5** Task branches are for parallel builders only. So: a stage with one builder works on
  `feature/<id>` in the EPIC worktree (`orca-binding` DEC-9); parallel builders each get
  `feature/<id>-t<n>-<m>` off `feature/<id>`, in a child worktree `<id>--t<n>-<m>` (a hyphen, since
  git refs cannot nest). This overrides `initiative-flow` DEC-2, and the bot prompt's "workers
  create no branch", for parallel stages. Not: detached child worktrees (the recommendation).
- **DEC-6** A task branch returns by a PR into `feature/<id>` whose body names
  `openspec/changes/<id>`. So: the lead merges it with a merge commit after the stage's review, uses
  `--delete-branch`, removes the child worktree, and runs local gates once, on `feature/<id>`.
- **DEC-7** The bot's branch rule leaves its prompt. So: `docs/environment/orca-bot.md` ships the
  shorter prompt and the `SOUL.md` lines, which point to `meaningfy-git-workflow`; the owner installs
  them, and no agent edits the bot.
- **DEC-8** `make worktree-setup` links `.venv` and `node_modules` from the main checkout and
  installs the merge driver; it is Orca's repo setup hook for skillery.
- **DEC-9** Branch and worktree mechanics are single-sourced in `meaningfy-git-workflow`;
  `epic-delivery` cites them, since both stating them caused their disagreement.
- **DEC-10** The EPIC branch lives from stage 1 to the archive. So: right after a stage merges it is
  resynced with `develop` before any new commit; every commit is pushed the same day; the roadmap is
  regenerated just before each stage PR; a commit after a stage merge outside a PR is a stop.
- **DEC-11** The only branch prefixes are `feature/`, `release/` and `hotfix/`, with no author or
  tool prefix. So: docs, fix and chore work go under `feature/<descriptor>`.
- **DEC-12** (by recommendation; validated by the owner) No typed branch field. So: a live EPIC's
  branch is derived as `feature/<id>` for each change folder not archived.
- **DEC-13** One writer per worktree (the owner, 2026-12-16; after the collision in *Why*, since
  DEC-1 sends every session to the one EPIC worktree).
  - **Claim.** A session takes the worktree's claim before its first write and releases it at its
    end; a live claim held by another session makes it stop in one line, naming the holder. A dead
    holder's claim over a clean tree may be taken over; over a dirty tree it waits for a person, as
    `orca-binding` DEC-15 requires.
  - **Shaping.** A shaping session releases its claim, then opens its PR as its last act, titled
    `docs: shape the <id> EPIC` (or `… initiative`).
  - **The bot.** Its planner and stage sessions take the claim first; "Plan shaped EPICs" filters on
    `docs: shape the`, which the owner installs (DEC-7).
  - **Ownership.** The claim is the generic writer lock and lives in `meaningfy-git-workflow`;
    `orca-binding`'s start-once claim stays its own and takes this one too, whichever lands second.
  - Not: a deny hook (DEC-3); a time-only lease; relying on the bot to notice a live session.

## Rabbit-holes

- **A clever census.** It only reads git, `gh pr list`, `openspec/changes/` and the DEC-13 claims:
  no daemon, no deletion, no state.
- **A clever claim.** One file per worktree, a process check and a lock: no heartbeat, lease or server.
- **Orca internals.** Only the documented per-project setting and `--setup run`; if the spike
  fails, take DEC-1's fallback.
- **The `CHANGELOG.md` conflict in back-merges.** The rule is same-day; no changelog merge driver.
- **The live `orca-binding`.** Its sweep reuses `feature/<id>` (`orca-binding` DEC-15), which this EPIC keeps;
  its edits to `epic-delivery` and `orca-bot.md` are rebased onto, not redone.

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

- `skills/meaningfy-git-workflow/`: the lifecycle reference, the fixed prefix table, the census,
  merge driver and claim scripts with their tests.
- `skills/epic-planning/` and `skills/epic-delivery/`: pointers to the lifecycle; the close gains
  the close-out; the Assessment row drops the cleanup.
- `skills/meaningfy-release/`: the same-day back-merge.
- `Makefile` (`branches`, `worktree-setup`), `.gitattributes`, the `stage-feed` hook, `tests/features/`,
  `CHANGELOG.md`.
- `docs/environment/orca-bot.md`: the shorter prompt, the `SOUL.md` lines and the Orca Worktree
  Location setting; `docs/rules/` P-0012 confirmed or amended per DEC-1 (through `rulebook`).

## Capabilities

New: `branch-lifecycle` (worktree location, branch names, EPIC and task branches to close-out, the
census, the merge driver, worktree setup, one writer per worktree). Modified: `epic-delivery` (the
close removes the EPIC's branches and worktrees; parallel builders use task branches; mechanics are
cited), `stage-automation` (the census line at session start; sessions take the claim first; "Plan
shaped EPICs" wakes only on a shaping PR's title), `release-lifecycle` (a hotfix is back-merged the
day it is released).

## Impact

Bundles core (`meaningfy-git-workflow`) and building (`epic-delivery`, `epic-planning`,
`meaningfy-release`); the `Makefile`, `.gitattributes` and `stage-feed`; the owner's Orca setting and
the bot's install text. Every spine-wired project inherits the lifecycle through the skill; the
census and the merge driver are skillery's tools first.
