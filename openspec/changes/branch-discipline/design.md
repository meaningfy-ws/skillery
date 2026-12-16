> Derives from: EPIC `branch-discipline` (`proposal.md`, DEC-1 to DEC-13; invariants I-1 to I-4 in `inputs/qa.md`, I-5 with DEC-13). Decisions here are `D-n`; the EPIC's are `DEC-n`.

## Context

The 2026-12-16 cleanup (`inputs/seeds/cleanup-analysis-2026-12-16.md`) found the rules written and
nothing checking them. This PLAN adds the checks and moves the standard into one skill, with no hook
that denies a command (DEC-3). Everything runs from `git`, `gh` and the standard library, tested in
`tests/` like `test_stage_feed.py`.

**Succeeds when** one `make branches` run names every stray the owner's cleanup found, one close-out
per EPIC removes its branches, and two roadmap-changing branches merge locally without a
hand-resolved conflict. **Fails when** a close-out deletes a commit that exists nowhere else (I-3),
the census stays silent on a stray, or two sessions write one worktree at once (I-5).
**Non-Goals:** the no-gos, a changelog merge driver, a roadmap Branch column (DEC-12).

## Decisions

Settled in the EPIC and cited, not repeated: DEC-1 to DEC-13. D-10 (planning deviations) and D-12 (the
owner's answers, 2026-12-16) are in the log; D-12's live-claim refusal is in D-4.

### D-1 One state reader, one pure classifier
`skills/meaningfy-git-workflow/scripts/branch_state.py` reads git into a `RepoState` (worktrees,
local and remote branches, ahead counts, dirty flags, live and archived change ids, open PR heads)
and exposes `holds_unique_work(branch)`: the branch has a commit reachable from neither
`origin/<branch>` nor `origin/develop`. `classify(state)` is a pure function from `RepoState` to
findings. The census and the close-out both import it, so I-3 and the census cannot disagree. Not:
two scripts each shelling out to git (two definitions of unpushed).

### D-2 The findings
One line each, `<CODE> <ref> <detail>`, in this order of check:

| Code | Reported when |
|---|---|
| `DUPLICATE` | a live id `x` has a second branch or worktree besides `feature/x` and `.worktrees/x` (any `*/x`, `x`, or two worktrees on `feature/x`) |
| `PREFIX` | a branch is not `feature/`, `release/`, `hotfix/`, `develop`, `main`, `master` or `releases` |
| `ARCHIVED` | `feature/x`, `feature/x-t<n>-<m>` or worktree `x` exists and `x` is archived |
| `TASK-MERGED` | a task branch `feature/x-t<n>-<m>` whose tip is contained in `feature/x` or `develop` |
| `ORPHAN` | a branch outside the bases that is neither a live EPIC's, an open PR's head, nor a `release/` or `hotfix/` branch not yet merged into `main` |
| `UNPUSHED` | a worktree's branch holds unique work (D-1), with the count |
| `DIRTY` | a worktree has uncommitted changes |
| `STALE-CLAIM` | a worktree's claim holder is dead and its tree is dirty (D-11) |

A live id is a folder of `openspec/changes/` other than `archive`; an archived id is
`archive/<date>-<id>` (DEC-12). Exit 0 with or without findings; exit 2 only when git cannot be read.
Clean output is `branches: clean`. The census reads `git worktree list --porcelain`, never a path
(RISK-1). A branch pushed before its PR reads `ORPHAN` until the PR opens: a safe false alarm.

### D-3 Remote reads
The census first runs `git fetch --prune --quiet origin` (remote-tracking refs only). When the fetch
or `gh pr list` fails it prints `branches: remote not read, results may be stale` and goes on: stale
refs give only false alarms, never a hidden stray.

### D-4 The close-out contract
`closeout.py <id>` runs on the main checkout after the archive PR is merged and fetched. It
(1) checks that `<id>` is archived, (2) collects `.worktrees/<id>`, every `<id>--t*` worktree,
`feature/<id>` and `feature/<id>-t*`, local and remote, (3) refuses, deleting nothing, when any holds
unique work or a dirty tree, holds another session's live claim (the lead releases its own first),
or when its own cwd is inside one, naming each reason, (4) otherwise removes the worktrees (and
their claims), deletes the branches (`-D` after its own check, since a lagging local `develop` makes
`-d` refuse a merged branch), runs `git push origin --delete` and `git worktree prune`. A second run
finds nothing and exits 0; `--dry-run` prints the plan. A squash-merged branch whose remote was
deleted reads as unique work and is refused: safe, and the lead decides by hand (RISK-6).

### D-5 The merge driver cannot regenerate alone
Git runs a driver per file while other files still merge, so the generator would read unmerged
inputs. Two parts: `roadmap-merge-driver.sh %A` exits 0 keeping the current side, and a
`pre-merge-commit` hook runs `.venv/bin/python -m tools.roadmap` (`python3` without `.venv`) and
stages both pages once every input is merged; a generator error aborts the merge commit.
`make worktree-setup` installs the driver config (`.git/config`, shared) and the hook (only when
absent or carrying our marker line). `rebase`, `cherry-pick` and GitHub merges run no hook or driver:
stale pages fail the freshness tests in `make validate`, DEC-10's regeneration repairs them, and a
GitHub conflict is resolved by merging `develop` locally. The owner accepted this (log).

### D-6 `worktree-setup.sh`
Run from a worktree, it links `.venv` and `node_modules` from the main checkout (the first entry of
`git worktree list`) unless present, then installs D-5. A second run changes nothing and exits 0. A
missing `.venv` in the main checkout exits 1 naming `make install`; it never runs `make install`
(DEC-8).

### D-7 The session-start line
`stage-feed.py` acts at the bot's merge-event prompts, which start its sessions. After the hand-over
text it runs `census.py --summary` under a 20-second timeout and prints `branches: clean` or
`branches: <n> findings, run make branches`; a timeout or error is one stderr line, stdout unchanged,
exit 0 as today. `hooks.yaml`'s `stage-feed` intent changes in the same task.

### D-8 Placement and no new trigger surface
Scripts live in `skills/meaningfy-git-workflow/scripts/`, the lifecycle in
`references/branch-lifecycle.md`; `SKILL.md` gains pointers only and its `description` is unchanged,
so no trigger probe is owed. `epic-delivery` grows only by pointers (DEC-9).

### D-9 The spike is the owner's step
Orca's Worktree Location is a UI setting no agent sets. Task 1.1 holds the owner's setting and the
lead's check (`orca worktree create`, then `git worktree list`) and records go or no-go in
`evidence/spike.md`. Go: P-0012 stands; no-go: 5.4 amends it to one place per tool through
`rulebook`. Nothing else depends on the answer (RISK-1).

### D-11 The worktree claim (DEC-13)
`<skill>/scripts/worktree_claim.py take|release|show <kind>` keeps one claim per worktree in its
private git directory (`$(git rev-parse --git-dir)/claim`: holder, kind `shape|plan|stage|build|other`,
pid, host, time), read and written under `flock` on `claim.lock`, so two takers never both win. The
main checkout's claim is `.git/claim`; the census finds each worktree by `git worktree list` and its
claim by `git -C <wt> rev-parse --git-dir`.

- **Live:** unreleased, written on this host, and its pid runs (the agent's CLI:
  `ORCA_HOOK_AGENT_PID`, else the first `claude` ancestor). A claim with no pid, from another host or
  pid namespace, or unreadable (holder "unknown") is live until released: no timer, no lease
  (DEC-13). `--claims` shows its age; a person runs `release --force`.
- **Own:** the recorded pid is the caller's, or it is dead and the holder string is the caller's
  (`--holder`, default `<user>@<host>:<kind>`): a resumed session re-takes its own claim, dirty tree
  or not. A live pid under the same holder string is another session and is refused.
- **Dirty:** `git status --porcelain` not empty; ignored files (`.venv`, `node_modules`) never count.
- `take` exits 0 for a free, dead or own claim and 1 naming a live holder; a dead claim over a dirty
  tree is refused unless own (census `STALE-CLAIM`). `release` by a non-holder exits 1 naming the
  holder. `flock` not granted in 10 s, or `git rev-parse --git-dir` failing, exits 2 with one line and
  writes nothing. The file is written to a temporary name and renamed, so a reader never sees half.
- `read_claim(worktree) -> Claim | None` reads without the lock; the census and the close-out use it.
  The census reports `STALE-CLAIM` after `DIRTY`, and prints `CLAIMED <wt> <kind> <age>` only with
  `--claims`: information, never counted.
- **Shaping end, in order:** commit, push, release, then open the PR (it writes nothing in the
  worktree). Once the PR is open the planner owns the worktree; review fixes go through it.

### D-13 Appetite raised to VERY LARGE
The PLAN has 23 tasks over 5 stages and touches 5 skills, and it did not fit the LARGE budget of
32,768 bytes once history was moved out (35.5 KB). The owner chose to raise the appetite to VERY LARGE
(45,056) rather than cut design content (2026-12-16). Undo: split the change, then return to LARGE.

## Algorithm / approach

Census, one pass: `state = read()`; `findings = classify(state)`; print by code order then ref;
`--summary` prints the one-line form.

1. Census, the cleanup day: `feat/hook-driven-sessions` beside live `hook-driven-sessions` prints
   `PREFIX feat/hook-driven-sessions`, `DUPLICATE hook-driven-sessions feat/hook-driven-sessions` and
   `UNPUSHED feat/hook-driven-sessions 2`; `feature/initiative-flow` after its archive prints
   `ARCHIVED`.
2. Close-out of `x` (archived, `feature/x` pushed and merged, worktree clean): it removes worktree
   `x`, deletes `feature/x` local and remote, prunes; a second run prints "nothing to close". With one
   unpushed commit: no change, `refused x: 1 unpushed commit on feature/x`.
3. Merge: `develop` and `feature/y` both regenerated the pages; `git merge develop` on `feature/y`
   → the driver keeps the current pages → `pre-merge-commit` regenerates and stages them → commit.

Census, `--dry-run`, close-out and `worktree-setup` are idempotent; the hook regenerates from inputs.
Don't read a fixed worktree path
(use `git worktree list --porcelain`, RISK-1), delete in the census (DEC-3), hand-merge a roadmap
page (regenerate, I-4), state the branch rule outside `meaningfy-git-workflow` (DEC-9), or trust
`git branch -d` on a lagging `develop` (the D-1 predicate, then `-D`).

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | (I-1) The census reports `DUPLICATE` for every live id with more than one branch or worktree, and for none with one | holds: `feature/x` + worktree `x` is silent; breaks: `feat/x` beside `feature/x` unreported | create: a tool makes a second branch or worktree; update: `git branch -m`; replace: none; delete: none, it lowers the count; bulk or import: a fetch brings a remote `x`; internal: tool auto-names | one Hypothesis property over generated `RepoState`s, `tests/test_branch_census.py` |
| INV-2 | (I-2) Every non-base remote branch is accounted for (live change, open PR, release or hotfix in flight) or appears in a finding | holds: `feature/evidence-scope` while live; breaks: `feature/x` archived, unreported | create: a push; update: a force-push; replace: none; delete: a merged PR's branch leaves the set; bulk or import: a mirror push; internal: none | one property over generated states, same file |
| INV-3 | (I-3) The close-out deletes no branch or worktree that holds unique work, a dirty tree or another session's live claim; with any such, it deletes nothing | holds: deletion after push and merge; breaks: deleting `feat/hook-driven-sessions` with 2 local-only commits | create: a commit or claim between plan and delete (the check reruns per item); update: an amend after the check (same rerun); replace: none; delete: a second run finds nothing; bulk or import: none; internal: none | one property plus one example for the rerun race, `tests/test_branch_closeout.py` |
| INV-4 | (I-4) After a local merge with the setup installed, both roadmap pages equal the generator's output on the merged inputs | holds: two branches regenerated, merged, no diff to `make roadmap`; breaks: one side picked by hand | create: `git merge`; update: a hand-resolved conflict, then `git commit` (the hook runs on the concluding commit); replace: none; delete: none; bulk or import: `rebase` or `cherry-pick` (pages stale, freshness fails: caught, not prevented); internal: none | three examples, `tests/test_roadmap_merge.py`, real git in a temp repository |
| INV-5 | (I-5) At most one live claim per worktree; a dead claim over a dirty tree is taken only by its own holder | holds: the planner is refused while the shaping session holds `x`; breaks: two live sessions with one holder string both take | create: two concurrent `take`s; update: a re-take by the live or the resumed owner; replace: a dead claim taken over; delete: `release` by a non-holder, `--force`, the worktree removed; bulk or import: none, one file per git directory; internal: the holder's pid ends | one Hypothesis property over claim states, holders (with collisions) and pid liveness, plus a two-process example, `tests/test_worktree_claim.py` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `git` unreadable | non-zero from `git worktree list` | census exit 2, one-line reason |
| `fetch` or `gh` offline | non-zero from the call | stale-results line, continue (D-3); close-out refuses, since it cannot prove "unique" |
| Squash-merged PR's remote branch already deleted | no `origin/<b>`, commit not in `develop` | `UNPUSHED`, or refused by close-out; owner decides (RISK-6) |
| Close-out run from inside a target worktree, or interrupted | cwd under a target; next run recomputes from git | refused naming it; a rerun converges, nothing deleted twice |
| `worktree-setup` with no main `.venv`; a `pre-merge-commit` hook not ours; the generator failing in the hook | missing path; no marker line; non-zero from `python -m tools.roadmap` | exit 1 "run make install"; not overwritten, print the line to add; the merge commit aborts with the error (spec scenarios) |
| Ids `foo` and `foo-bar`, task branch `feature/foo-t1-1` | exact `feature/<id>` or `feature/<id>-t<n>-<m>` | `foo-bar` is never a task of `foo` |
| A claim edge: no pid, other host, unreadable, dead over a dirty tree, resumed session, two live sessions with one holder | the D-11 rules | as D-11 says; the second live session and a non-holder `release` exit 1 naming the holder |
| The bot's planner refused (live or stale claim) | `take` exits 1 | one line naming the holder; the PR stays unplanned until a person releases and restarts it (RISK-10) |
| A writer that never claims (editor, plain git) | none at write time | not prevented; `DIRTY` under no claim in the census (RISK-10) |
| Shaping PR not titled `docs: shape the` | the filter does not match | not planned; a person starts the planner; a re-shape pushed to the open PR wakes nothing |

## Risks / Trade-offs

- **RISK-1** Orca changes paths or names. Mitigated: `git worktree list`; D-9's spike. Accepted (qa).
- **RISK-2** The merge driver is repository config, not in a clone. Mitigated: `worktree-setup`; without it a normal conflict stays. Accepted (qa).
- **RISK-3** A close-out deletes live work. Mitigated: INV-3. Accepted (qa).
- **RISK-4** `orca-binding` edits the same files. Mitigated: the second to land rebases. Accepted (qa).
- **RISK-5** The hook runs only on local `git merge`; a GitHub-side conflict needs a local merge of `develop`. Mitigated by D-5, DEC-10 and the freshness tests. Accepted (owner, 2026-12-16).
- **RISK-6** The census or close-out reads a squash-merged branch as unique work. Safe: a false alarm or a refusal. Accepted (owner, 2026-12-16).
- **RISK-7** The spike needs the owner's Orca setting; task 1.1 waits for it, the rest do not. Accepted (owner, 2026-12-16); the setting is made.
- **RISK-8** `orca-binding` designs its own start-once claim. Mitigated: the generic claim lives here; the EPIC landing second makes its claim take this one too. Accepted (qa).
- **RISK-9** A reused pid, or an idle session, keeps a claim live. Safe (a refusal naming the holder; `CLAIMED` shows its age); a person releases. Accepted (qa).
- **RISK-10** The claim is advisory: it binds only sessions that take it, and a refused bot session is not retried. Mitigated: the census shows `DIRTY`, `CLAIMED` and `STALE-CLAIM`; a deny hook is rejected by DEC-13. Accepted (qa).
