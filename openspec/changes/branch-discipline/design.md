> Derives from: EPIC `branch-discipline` (`proposal.md`, DEC-1 to DEC-12; invariants I-1 to I-4 in `inputs/qa.md`). The decisions below are `D-n`; the EPIC's are cited as `DEC-n`.

## Context

The 2026-12-16 cleanup (`inputs/seeds/cleanup-analysis-2026-12-16.md`) found the rules written and
nothing checking them. This PLAN adds the checks and moves the standard into one skill. It adds no
hook that denies a command (DEC-3 and the no-gos). Everything runs from `git`, `gh` and the standard
library; the repository already tests such scripts in `tests/` (`test_stage_feed.py`).

**Succeeds when** the owner's cleanup could be replaced by one `make branches` run that names every
stray, one close-out per EPIC, and two roadmap-changing branches that merge locally without a
hand-resolved conflict. **Fails when** a close-out deletes a commit that exists nowhere else (I-3), or
the census stays silent on a stray.

## Goals / Non-Goals

**Goals:** the lifecycle in `meaningfy-git-workflow`; the census; the close-out; the roadmap merge
driver and its regenerating hook; `make worktree-setup`; the same-day back-merge; the shorter bot text.

**Non-Goals:** the bot that takes EPICs from the roadmap; a deny hook; deleting outside the close-out;
a changelog merge driver; a roadmap Branch column (DEC-12); editing the bot's installed prompt.

## Decisions

Settled in the EPIC and cited, not repeated: DEC-1 (location, the spike), DEC-2 (scope), DEC-3
(report only), DEC-4 (close-out), DEC-5 and DEC-6 (task branches), DEC-7 (bot text), DEC-8 (setup),
DEC-9 (one owner), DEC-10 (EPIC branch kept), DEC-11 (prefixes), DEC-12 (derived branch).

<a id="d-1"></a>
**D-1. One state reader, one pure classifier.** `skills/meaningfy-git-workflow/scripts/branch_state.py`
reads git into a `RepoState` (worktrees, local and remote branches, ahead counts, dirty flags, live and
archived change ids, open PR heads) and exposes the safety predicate `holds_unique_work(branch)`: the
branch has a commit reachable from neither `origin/<branch>` nor `origin/develop`. `classify(state)` is
a pure function from `RepoState` to findings. The census and the close-out both import it, so I-3 and the
census can never disagree. Rejected: two scripts each shelling out to git (two definitions of unpushed).
Projects other than skillery inherit the scripts through the skill (Impact in the EPIC).

<a id="d-2"></a>
**D-2. The findings.** One line each, `<CODE> <ref> <detail>`, in this order of check:

| Code | Reported when |
|---|---|
| `DUPLICATE` | a live id `x` has a second branch or worktree besides `feature/x` and `.worktrees/x` (any `*/x`, `x`, or two worktrees on `feature/x`) |
| `PREFIX` | a branch is not `feature/`, `release/`, `hotfix/`, `develop`, `main`, `master` or `releases` |
| `ARCHIVED` | `feature/x`, `feature/x-t<n>-<m>` or worktree `x` exists and `x` is archived |
| `TASK-MERGED` | a task branch `feature/x-t<n>-<m>` whose tip is contained in `feature/x` or `develop` |
| `ORPHAN` | a branch outside the bases that is neither a live EPIC's, an open PR's head, nor a `release/` or `hotfix/` branch not yet merged into `main` |
| `UNPUSHED` | a worktree's branch holds unique work (D-1), with the count |
| `DIRTY` | a worktree has uncommitted changes |

A live id is a folder of `openspec/changes/` other than `archive`; an archived id is `archive/<date>-<id>`
(DEC-12). Exit 0 with findings or without; exit 2 only when git cannot be read. Clean output is the line
`branches: clean`. The census reads `git worktree list --porcelain`, never a path (RISK-1). A
`feature/<descriptor>` branch pushed before its PR exists reads `ORPHAN` until the PR opens: a short,
safe false alarm.

<a id="d-3"></a>
**D-3. Remote reads.** The census runs `git fetch --prune --quiet origin` first, which refreshes
remote-tracking refs only; it changes no branch, worktree or remote. When the fetch or `gh pr list`
fails it prints `branches: remote not read, results may be stale` and goes on: an ORPHAN or UNPUSHED
verdict on stale refs is only ever a false alarm, never a hidden stray (error matrix).

<a id="d-4"></a>
**D-4. The close-out contract.** `closeout.py <id>` runs on the main checkout after the archive PR is
merged and fetched. It (1) checks that `<id>` is archived, (2) collects `.worktrees/<id>`, every
`<id>--t*` worktree, `feature/<id>` and `feature/<id>-t*`, local and remote, (3) refuses, deleting
nothing, when any holds unique work or a dirty tree or when its own cwd is inside one, naming each
reason, (4) otherwise removes worktrees, deletes branches (`-D` after its own check, since a lagging local
`develop` makes `-d` refuse a merged branch), `git push origin --delete`, `git worktree prune`. It is
idempotent: a second run finds nothing and exits 0. `--dry-run` prints the plan. A branch whose PR was
squash-merged and whose remote was deleted reads as unique work and is refused: safe, and the lead
decides by hand (RISK-6).

<a id="d-5"></a>
**D-5. The merge driver cannot regenerate alone.** Git runs a merge driver per file while other files are
still being merged, so the generator would read unmerged inputs. The design is two parts:
`roadmap-merge-driver.sh %A` exits 0 leaving the current side (no conflict), and a `pre-merge-commit`
hook runs `.venv/bin/python -m tools.roadmap` (`python3` when no `.venv`) and stages both pages once every input is merged; a generator error
aborts the merge commit with its message. `make worktree-setup` installs the driver config (shared by all
worktrees, in `.git/config`) and the hook (only when no hook of that name exists or it carries our marker
line). Limits, stated honestly: `rebase`, `cherry-pick` and a merge made on GitHub run no
`pre-merge-commit` hook or no driver, so the pages may be stale or conflict there. Stale pages are caught
by the freshness tests (`tests/test_roadmap.py`) in `make validate`, and DEC-10's "regenerate just before
each stage PR" repairs them. A conflict on GitHub is resolved by merging `develop` into the branch
locally, where the driver applies. This revises the EPIC's phrase "a merge driver that regenerates":
the outcome (I-4 after a local merge) stands, the mechanism needs the hook. No re-shape: DEC-2 and DEC-8
still hold.

<a id="d-6"></a>
**D-6. `worktree-setup.sh`.** Run from a worktree, it links `.venv` and `node_modules` from the main
checkout (found by `git worktree list`, first entry) unless present, then installs D-5. Idempotent:
a second run changes nothing and exits 0. A missing `.venv` in the main checkout exits 1 naming
`make install`. It does not run `make install` (DEC-8).

<a id="d-7"></a>
**D-7. The session-start line.** `stage-feed.py` already acts at the bot's merge-event prompts, which
start its sessions. After the hand-over text (if any) it runs `census.py --summary` and prints
`branches: clean` or `branches: <n> findings, run make branches`. The census runs under a 20-second timeout
(the hook must not stall a session); a timeout or error is one stderr line, stdout unchanged; exit 0
always, as today. `hooks.yaml`'s intent for `stage-feed` is updated in the same
task. The census is therefore *run* at session start from the repository the hook runs in.

<a id="d-8"></a>
**D-8. Placement and no new trigger surface.** Scripts live in `skills/meaningfy-git-workflow/scripts/`,
the lifecycle in `references/branch-lifecycle.md`; `SKILL.md` gains pointers only and its `description`
is not changed, so no trigger probe is owed. `epic-delivery` stays over budget by its recorded reason and
grows only by pointers (DEC-9). The Makefile targets call the scripts.

<a id="d-9"></a>
**D-9. The spike is the owner's step.** Orca's Worktree Location is an Orca UI setting; no agent sets it.
Task 1.1 lists the owner's setting and the lead's check (create one worktree with `orca worktree create`,
read its path and branch with `git worktree list`) and records go or no-go in `evidence/spike.md`. On go,
P-0012 stands (task 5.4 closes as "unchanged"); on no-go, 5.4 amends P-0012 to one place per tool through
`rulebook`. Nothing else in the PLAN depends on the answer (RISK-1).

<a id="d-10"></a>
**D-10. Planning deviations.** At LARGE the plan attack, gate run 1 and the spec deltas belong to
subagents; this planning session was dispatched with "no subagents", so the attack and both gate runs
are inline and the three deltas of the modified capabilities were written inline (the `branch-lifecycle`
delta was shaped earlier). The coordinator may re-run gate run 1 with `gate-runner`. Spec deltas use
ADDED requirements only, so no `MODIFIED` header has to match a living spec.

## Algorithm / approach

Census, one pass: `state = read()`; `findings = classify(state)`; print by code order then ref;
`--summary` prints the one-line form.

1. Census, the cleanup day: `feat/hook-driven-sessions` beside live `hook-driven-sessions` prints
   `PREFIX feat/hook-driven-sessions`, `DUPLICATE hook-driven-sessions feat/hook-driven-sessions` and
   `UNPUSHED feat/hook-driven-sessions 2`; `feature/initiative-flow` after its archive prints `ARCHIVED`.
2. Close-out of `x` (archived, `feature/x` pushed and merged, worktree clean): plan lists worktree `x`,
   `feature/x` local and remote; no refusal; removes, deletes, prunes; a second run prints "nothing to
   close". With one unpushed commit: no change, `refused x: 1 unpushed commit on feature/x`.
3. Merge: `develop` and `feature/y` both regenerated the pages; `git merge develop` on `feature/y` → the
   driver keeps the current pages, no conflict → `pre-merge-commit` regenerates and stages them → commit.

Idempotency: census and `--dry-run` write nothing; close-out and `worktree-setup` converge (a retry finds
nothing left to do); the hook regenerates from inputs, so running it twice yields the same pages.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Read a fixed worktree path in a tool | `git worktree list --porcelain` | Orca may move its paths (RISK-1) |
| Delete in the census | Report only; delete in the close-out | DEC-3, no-go |
| Hand-merge a roadmap page | Regenerate | I-4 |
| State the branch rule in `epic-delivery` or the bot prompt | Cite `meaningfy-git-workflow` | DEC-9, the cause of today's disagreement |
| Trust `git branch -d` on a lagging `develop` | The D-1 predicate, then `-D` | `-d` refuses merged branches |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | (I-1) The census reports `DUPLICATE` for every live id with more than one branch or worktree, and for none with one | holds: `feature/x` + worktree `x` is silent; breaks: `feat/x` beside `feature/x` unreported | create: Orca, Claude Code or the bot makes a second branch or worktree; update: `git branch -m` to another name; replace: none, a reset keeps the name; delete: none, removal only lowers the count; bulk or import: a fetch brings a remote `x` branch; internal: tool auto-names (`worktree-x`) | one Hypothesis property over generated `RepoState`s covering all paths (`tests/test_branch_census.py`) |
| INV-2 | (I-2) Every non-base remote branch is accounted for (live change, open PR, release or hotfix in flight) or appears in a finding | holds: `feature/evidence-scope` while live; breaks: `feature/x` after `x` is archived and not reported | create: a push of a new branch; update: a force-push; replace: none; delete: a merged PR's branch deleted (leaves the set); bulk or import: a mirror push; internal: none, nothing writes remote branches by itself | one property over generated states (`tests/test_branch_census.py`) |
| INV-3 | (I-3) The close-out deletes no branch or worktree that holds unique work or a dirty tree; with any such, it deletes nothing | holds: deletion after push and merge; breaks: deleting `feat/hook-driven-sessions` with 2 local-only commits | create: a commit made between the plan and the delete (the check reruns per item before each delete); update: an amend after the check, same rerun; replace: none; delete: a second close-out run (finds nothing, safe); bulk or import: none; internal: none | one property over generated states plus one example for the rerun race (`tests/test_branch_closeout.py`) |
| INV-4 | (I-4) After a local merge made with the setup installed, both roadmap pages equal the generator's output on the merged inputs | holds: two branches regenerated, merged, no diff to `make roadmap`; breaks: one side picked by hand | create: a merge commit made by `git merge` (example); update: a conflict resolved by hand then `git commit` (example: the hook runs on the concluding commit); replace: none; delete: none; bulk or import: `rebase` or `cherry-pick` (example: pages stale, `tests/test_roadmap.py` freshness fails, so caught not prevented); internal: none | three examples in `tests/test_roadmap_merge.py`, real git in a temp repository |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `git` unreadable (not a repository) | non-zero from `git worktree list` | census exit 2, one-line reason |
| `fetch` or `gh` offline or unauthenticated | non-zero from the call | print the stale-results line, continue (D-3); close-out refuses, since it cannot prove "unique" |
| Remote branch of a merged, squash-merged PR already deleted | no `origin/<b>`, commit not in `develop` | reported `UNPUSHED` or refused by close-out; owner decides (RISK-6) |
| Close-out run from inside the worktree it removes | cwd under a target | refuse, name it |
| Close-out interrupted after some deletions | next run recomputes from git | converges; nothing left is deleted twice |
| `worktree-setup` with no `.venv` in the main checkout | missing path | exit 1, "run make install in the main checkout" |
| Existing `pre-merge-commit` hook not ours | no marker line | do not overwrite; print the line to add; the driver alone leaves stale pages that tests catch |
| Generator fails in the hook | non-zero from `python -m tools.roadmap` | abort the merge commit with the generator's error (spec scenario) |
| Duplicate stage-feed event | `stage-feed` is stateless | the census line repeats; harmless |
| Two EPIC ids where one is a prefix of the other (`foo`, `foo-bar`) and task names `feature/foo-t1-1` | id match is exact `feature/<id>` or `feature/<id>-t<n>-<m>` | `foo-bar` is never read as a task of `foo` |

## Risks / Trade-offs

- **RISK-1** Orca changes paths or names. Mitigated: `git worktree list`; D-9's spike. Accepted by the owner (qa).
- **RISK-2** The merge driver is repository config, not in a clone. Mitigated: `worktree-setup`; without it a normal conflict stays. Accepted (qa).
- **RISK-3** A close-out deletes live work. Mitigated: INV-3. Accepted (qa).
- **RISK-4** `orca-binding` edits the same files. Mitigated: the second to land rebases. Accepted (qa).
- **RISK-5** The hook runs only on local `git merge`. A GitHub-side conflict still needs a local merge of `develop`. Mitigated by D-5, DEC-10 and the freshness tests. Proposed, to accept.
- **RISK-6** The census or close-out reads a squash-merged branch as unique work. Failure is safe (a false alarm or a refusal). Proposed, to accept.
- **RISK-7** The spike needs the owner's Orca setting; stage 1 task 1.1 waits for it, the rest do not. Proposed, to accept.

## Open Questions

- **OQ-1** Is a hook-based regeneration (D-5) acceptable in place of "the driver regenerates"? Recommendation: yes. It is the only version that reads merged inputs.
