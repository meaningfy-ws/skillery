> Derives from: EPIC `branch-discipline` (`proposal.md`, DEC-1 to DEC-13; invariants I-1 to I-4 in `inputs/qa.md`, I-5 with DEC-13). The decisions below are `D-n`; the EPIC's are cited as `DEC-n`.

## Context

The 2026-12-16 cleanup (`inputs/seeds/cleanup-analysis-2026-12-16.md`) found the rules written and
nothing checking them. This PLAN adds the checks and moves the standard into one skill. It adds no
hook that denies a command (DEC-3 and the no-gos). Everything runs from `git`, `gh` and the standard
library, tested in `tests/` like `test_stage_feed.py`.

**Succeeds when** the owner's cleanup could be replaced by one `make branches` run that names every
stray, one close-out per EPIC, and two roadmap-changing branches that merge locally without a
hand-resolved conflict. **Fails when** a close-out deletes a commit that exists nowhere else (I-3),
the census stays silent on a stray, or two sessions write one worktree at once (I-5).

## Goals / Non-Goals

**Goals:** the lifecycle in `meaningfy-git-workflow`; the census; the close-out; the roadmap merge
driver and its regenerating hook; `make worktree-setup`; the same-day back-merge; the shorter bot text;
the worktree claim.

**Non-Goals:** the bot that takes EPICs from the roadmap; a deny hook; deleting outside the close-out;
a changelog merge driver; a roadmap Branch column (DEC-12); editing the bot's installed prompt.

## Decisions

Settled in the EPIC and cited, not repeated: DEC-1 (location, the spike), DEC-2 (scope), DEC-3
(report only), DEC-4 (close-out), DEC-5 and DEC-6 (task branches), DEC-7 (bot text), DEC-8 (setup),
DEC-9 (one owner), DEC-10 (EPIC branch kept), DEC-11 (prefixes), DEC-12 (derived branch), DEC-13
(one writer per worktree, amendment).

<a id="d-1"></a>
**D-1. One state reader, one pure classifier.** `skills/meaningfy-git-workflow/scripts/branch_state.py`
reads git into a `RepoState` (worktrees, local and remote branches, ahead counts, dirty flags, live and
archived change ids, open PR heads) and exposes the safety predicate `holds_unique_work(branch)`: the
branch has a commit reachable from neither `origin/<branch>` nor `origin/develop`. `classify(state)` is
a pure function from `RepoState` to findings. The census and the close-out both import it, so I-3 and the
census can never disagree. Rejected: two scripts each shelling out to git (two definitions of unpushed).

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
| `STALE-CLAIM` | a worktree's claim holder is dead and its tree is dirty (D-11) |

A live id is a folder of `openspec/changes/` other than `archive`; an archived id is `archive/<date>-<id>`
(DEC-12). Exit 0 with findings or without; exit 2 only when git cannot be read. Clean output is the line
`branches: clean`. The census reads `git worktree list --porcelain`, never a path (RISK-1). A branch
pushed before its PR reads `ORPHAN` until the PR opens: a safe false alarm.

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
reason (another session's live claim too, D-11), (4) otherwise removes worktrees, deletes branches (`-D` after its own check, since a lagging local
`develop` makes `-d` refuse a merged branch), `git push origin --delete`, `git worktree prune`. It is
idempotent: a second run finds nothing and exits 0. `--dry-run` prints the plan. A branch whose PR was
squash-merged and whose remote was deleted reads as unique work and is refused: safe, and the lead
decides by hand (RISK-6).

<a id="d-5"></a>
**D-5. The merge driver cannot regenerate alone.** Git runs a driver per file while other files still
merge, so the generator would read unmerged inputs. Two parts: `roadmap-merge-driver.sh %A` exits 0
keeping the current side, and a `pre-merge-commit` hook runs `.venv/bin/python -m tools.roadmap`
(`python3` without `.venv`) and stages both pages once every input is merged; a generator error aborts
the merge commit. `make worktree-setup` installs the driver config (`.git/config`, shared) and the hook
(only when absent or carrying our marker line). Limits: `rebase`, `cherry-pick` and GitHub merges run
no hook or driver; stale pages fail the freshness tests in `make validate`, DEC-10's regeneration
repairs them, and a GitHub conflict is resolved by merging `develop` locally. DEC-8's outcome (I-4
after a local merge) stands; no re-shape.

<a id="d-6"></a>
**D-6. `worktree-setup.sh`.** Run from a worktree, it links `.venv` and `node_modules` from the main
checkout (found by `git worktree list`, first entry) unless present, then installs D-5. Idempotent:
a second run changes nothing and exits 0. A missing `.venv` in the main checkout exits 1 naming
`make install`. It does not run `make install` (DEC-8).

<a id="d-7"></a>
**D-7. The session-start line.** `stage-feed.py` acts at the bot's merge-event prompts, which start its
sessions. After the hand-over text it runs `census.py --summary` under a 20-second timeout and prints
`branches: clean` or `branches: <n> findings, run make branches`; a timeout or error is one stderr
line, stdout unchanged, exit 0 as today. `hooks.yaml`'s `stage-feed` intent is updated in the same task.

<a id="d-8"></a>
**D-8. Placement and no new trigger surface.** Scripts live in `skills/meaningfy-git-workflow/scripts/`,
the lifecycle in `references/branch-lifecycle.md`; `SKILL.md` gains pointers only and its `description`
is not changed, so no trigger probe is owed. `epic-delivery` grows only by pointers (DEC-9).

<a id="d-9"></a>
**D-9. The spike is the owner's step.** Orca's Worktree Location is a UI setting no agent sets. Task 1.1
holds the owner's setting and the lead's check (`orca worktree create`, then `git worktree list`) and
records go or no-go in `evidence/spike.md`. Go: P-0012 stands; no-go: 5.4 amends it to one place per
tool through `rulebook`. Nothing else depends on the answer (RISK-1).

<a id="d-10"></a>
**D-10. Planning deviations.** Dispatched with "no subagents": at LARGE the first attack, both first
gate runs and the three modified-capability deltas ran inline. The DEC-13 re-gate used `plan-attacker`
and `gate-runner`; its deltas were written inline, a deviation for their small size. Deltas are ADDED only, so no `MODIFIED` header must match a living spec.

<a id="d-11"></a>
**D-11. The worktree claim (DEC-13).** `<skill>/scripts/worktree_claim.py take|release|show <kind>`
keeps one claim per worktree in its private git directory (`$(git rev-parse --git-dir)/claim`:
holder, kind `shape|plan|stage|build|other`, pid, host, time), read and written under `flock` on
`claim.lock`, so two takers never both win. The main checkout's claim is `.git/claim`; the census finds
each worktree by `git worktree list` and its claim by `git -C <wt> rev-parse --git-dir`.

- **Live:** unreleased, written on this host, and its pid runs (the agent's CLI:
  `ORCA_HOOK_AGENT_PID`, else the first `claude` ancestor). A claim with no pid, or from another host
  or pid namespace, is live until released: no timer, so no lease (DEC-13).
- **Own:** the recorded pid is the caller's, or it is dead and the holder string is the caller's
  (`--holder`, default `<user>@<host>:<kind>`): a resumed session re-takes its own claim, dirty tree
  or not. A live pid under the same holder string is another session and is refused.
- **Dirty:** `git status --porcelain` not empty; ignored files (`.venv`, `node_modules`) never count.
- `take` exits 0 for a free, dead or own claim, 1 naming a live holder; a dead claim over a dirty tree
  is refused unless own. `release` by a non-holder exits 1 naming the holder; a person may
  `release --force`. The file is written to a temporary name and renamed, so a reader never sees half.
- `read_claim(worktree) -> Claim | None` reads without the lock; the census and the close-out use it.
  The census reports `STALE-CLAIM` (dead holder, dirty tree) as a finding after `DIRTY`, and prints
  `CLAIMED <wt> <kind> <age>` only with `--claims`: information, never counted.
- **Shaping end, in order:** commit, push, release, then open the PR (it writes nothing in the
  worktree). Once the PR is open the planner owns the worktree; review fixes go through it.

<a id="d-12"></a>
**D-12. The owner's answers, 2026-12-16.** The owner accepted D-5 (the driver keeps the current side
and a `pre-merge-commit` hook regenerates the roadmap; rebase and GitHub-side merges are caught only by
the freshness tests), signed off the added scenarios (the census line at the bot's session start, the
hook regeneration, the same-day back-merge), and accepted RISK-5, RISK-6 and RISK-7. The Orca
Worktree Location is set, so task 1.1 can run. These are validated decisions; a change is a logged re-shape.
- The close-out (D-4) refuses a worktree with a live claim other than its caller's; the lead releases
  its own claim before it runs. Removing a worktree removes its claim.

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

Idempotency: census and `--dry-run` write nothing; close-out and `worktree-setup` converge; the hook
regenerates from inputs, so a second run yields the same pages.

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
| INV-3 | (I-3) The close-out deletes no branch or worktree that holds unique work, a dirty tree or another session's live claim; with any such, it deletes nothing | holds: deletion after push and merge; breaks: deleting `feat/hook-driven-sessions` with 2 local-only commits | create: a commit or a claim made between the plan and the delete (the check reruns per item before each delete); update: an amend after the check, same rerun; replace: none; delete: a second close-out run (finds nothing, safe); bulk or import: none; internal: none | one property over generated states plus one example for the rerun race (`tests/test_branch_closeout.py`) |
| INV-4 | (I-4) After a local merge made with the setup installed, both roadmap pages equal the generator's output on the merged inputs | holds: two branches regenerated, merged, no diff to `make roadmap`; breaks: one side picked by hand | create: a merge commit made by `git merge` (example); update: a conflict resolved by hand then `git commit` (example: the hook runs on the concluding commit); replace: none; delete: none; bulk or import: `rebase` or `cherry-pick` (example: pages stale, freshness fails, so caught not prevented); internal: none | three examples in `tests/test_roadmap_merge.py`, real git in a temp repository |
| INV-5 | (I-5) At most one live claim per worktree; a dead claim over a dirty tree is taken only by its own holder | holds: the planner is refused while the shaping session holds `x`; breaks: both write `x`, or two live sessions with one holder string both take | create: two concurrent `take`s, holder strings equal or not (two-process example); update: a re-take by the live owner, and by a resumed owner (examples); replace: a dead claim taken over, clean or dirty tree (property); delete: `release` by a non-holder, `release --force`, the worktree removed (examples); bulk or import: none, claims are never copied or imported (one file per git directory); internal: the holder's pid ends (property, generated pid liveness) | one Hypothesis property over generated claim states, holders (with collisions) and pid liveness, plus the examples named, in `tests/test_worktree_claim.py` |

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
| Duplicate stage-feed event | stateless feed | the census line repeats; harmless |
| Two EPIC ids where one is a prefix of the other (`foo`, `foo-bar`) and task names `feature/foo-t1-1` | id match is exact `feature/<id>` or `feature/<id>-t<n>-<m>` | `foo-bar` is never read as a task of `foo` |
| Claim with no pid (no `ORCA_HOOK_AGENT_PID`, no `claude` ancestor), or from another host | no pid recorded, host differs | live until released; `--claims` shows its age (D-11) |
| Claim file unreadable | parse error | read as live, holder "unknown"; a person runs `release --force` |
| `flock` not granted in 10 s, or `git rev-parse --git-dir` fails | timeout, non-zero | exit 2 with one line; nothing written |
| `release` by a non-holder | pid and holder differ | exit 1 naming the holder |
| Dead claim over a dirty tree | pid gone, `git status --porcelain` not empty | `take` exits 1; census `STALE-CLAIM`; a person runs `release --force` |
| The bot's planner refused (live or stale claim) | `take` exits 1 | one line naming the holder; the PR stays unplanned until a person releases and restarts it (RISK-10) |
| A writer that never claims (an editor, plain git) | none at write time | not prevented; `DIRTY` under no claim in the census (RISK-10) |
| Resumed session, new pid | old pid dead, holder string equals | own claim, re-taken (D-11) |
| Two live sessions, one holder string | recorded pid alive, not the caller's | the second is refused (D-11) |
| Shaping PR not titled `docs: shape the` | the filter does not match | not planned; a person starts the planner; a re-shape is pushed to the open PR, which wakes nothing |

## Risks / Trade-offs

- **RISK-1** Orca changes paths or names. Mitigated: `git worktree list`; D-9's spike. Accepted by the owner (qa).
- **RISK-2** The merge driver is repository config, not in a clone. Mitigated: `worktree-setup`; without it a normal conflict stays. Accepted (qa).
- **RISK-3** A close-out deletes live work. Mitigated: INV-3. Accepted (qa).
- **RISK-4** `orca-binding` edits the same files. Mitigated: the second to land rebases. Accepted (qa).
- **RISK-5** The hook runs only on local `git merge`. A GitHub-side conflict still needs a local merge of `develop`. Mitigated by D-5, DEC-10 and the freshness tests. Proposed, to accept.
- **RISK-6** The census or close-out reads a squash-merged branch as unique work. Failure is safe (a false alarm or a refusal). Proposed, to accept.
- **RISK-7** The spike needs the owner's Orca setting; stage 1 task 1.1 waits for it, the rest do not. Proposed, to accept.
- **RISK-8** `orca-binding` designs its own start-once claim. Mitigated: the generic claim lives here;
  whichever EPIC lands second makes its claim take this one too. Accepted by the owner (qa).
- **RISK-9** A reused pid, or a session left open idle, keeps a claim live. Safe (a refusal naming the
  holder; `CLAIMED` shows its age); a person releases. Accepted by the owner (qa).
- **RISK-10** The claim is advisory: it binds only sessions that take it, and a refused bot session
  is not retried. Mitigated: the census shows `DIRTY`, `CLAIMED` and `STALE-CLAIM`; a deny hook is
  rejected by DEC-13. Accepted by the owner (qa).

## Open Questions

- **OQ-1** Is a hook-based regeneration (D-5) acceptable in place of "the driver regenerates"? Recommendation: yes. It is the only version that reads merged inputs.
