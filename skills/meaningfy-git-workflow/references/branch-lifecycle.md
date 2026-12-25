# Branch lifecycle

The one home of branch and worktree mechanics for every tool (Claude Code, Orca, the bot).
`epic-delivery`, the bot's prompt and the docs cite this page and restate nothing. Each rule carries
the id of the decision that owns it (`branch-discipline` DEC-n, `roadmap-lead` for the claim's task).

## Location and names

- **One place per tool.** A worktree git makes sits at `<repo>/.worktrees/<id>`; one Orca makes stays
  in Orca's own folder, because `orca worktree create` ignored the Worktree Location (spike L-1,
  Orca 1.4.310; P-0012). The name is `<id>` either way. Tools find worktrees with
  `git worktree list --porcelain`, never by a fixed path. (DEC-1, `roadmap-lead` D-9)
- **One branch and one worktree per live EPIC:** branch `feature/<id>`, worktree `<id>`. A live id is
  a folder of `openspec/changes/` other than `archive`; an archived id is `archive/<date>-<id>`.
  The branch is derived from the id, never kept in a roadmap column. (DEC-12)
- **Prefixes.** Only `feature/`, `release/` and `hotfix/`, with no author or tool prefix. Docs, fix
  and chore work go under `feature/<descriptor>`. (DEC-11)
- **Task branches** are for parallel builders only: `feature/<id>-t<n>-<m>` off `feature/<id>`, in
  a child worktree `<id>--t<n>-<m>`. The hyphen is required: refs cannot nest under `feature/<id>/`.
  A stage with one builder works on `feature/<id>` in the EPIC worktree. (DEC-5)

## The EPIC branch

- It lives from stage 1 to the archive, not one branch per stage. (DEC-10)
- Right after a stage PR merges, resync it with `develop` before any new commit. (DEC-10)
- Push every commit the same day. (DEC-10)
- Regenerate the roadmap just before each stage PR. (DEC-10)
- A commit after a stage merge that is not in a PR is a stop. (DEC-10)

## Task branches and their PR

- A task branch returns by a PR into `feature/<id>` whose body names `openspec/changes/<id>`.
  (DEC-6)
- The lead merges it with a merge commit after the stage's review, with `--delete-branch`, and
  removes the child worktree. (DEC-6)
- Local gates run once, on `feature/<id>`, before the stage PR. (DEC-6)

## Close-out

- After the archive PR merges and is fetched, the lead removes the EPIC worktree and every task
  worktree, deletes the local and remote branches, and prunes. (DEC-4)
- It refuses, and deletes nothing, on a commit that exists nowhere else, a dirty tree, another
  session's live claim, or a cwd inside a target. (DEC-4)
- It releases its own claim first. A second run finds nothing and exits 0. (DEC-4)
- The script is `scripts/closeout.py <id>` (`--dry-run` prints the plan). It re-reads the state
  before each delete, so a commit or claim made meanwhile stops it, and deletes a remote branch only
  at the tip it read. A remote branch, or a detached worktree's HEAD, not contained in
  `origin/develop` counts as unique work. Exit 0 done or nothing to do, 1 refused, 2 git failed.
  (DEC-4, `roadmap-lead` D-20)

## One writer per worktree

A session takes the worktree's claim before its first write and releases it at its end. (DEC-13)

- **Claim kinds:** `shape`, `plan`, `stage`, `build`, `other`. A claim records holder, kind, pid,
  host, time, the session id where the runtime gives one, and an optional task (`--task <task>`;
  `show --json` prints it). The session that took a claim releases or re-takes it in any later turn,
  under any pid. (DEC-13, `roadmap-lead` D-2)
- **Live holder.** A live claim held by another session makes the caller stop in one line naming the
  holder. A claim with no pid, or from another host, is live until released: no timer. (DEC-13)
- **Handed off.** On Linux a claim whose pid is dead stays live while another `claude` process of its
  session, or one working in its worktree or a task worktree of it, runs on this host. An idle session
  left open there counts: close it to free the claim.
- **Dead holder.** Over a clean tree its claim may be taken over. Over a dirty tree it waits for a
  person, except that a resumed session re-takes its own claim: by its session id, else under its
  holder string. (DEC-13)
- **Kinds `plan` and `stage`:** a dead holder is taken over only over a clean tree, whatever the
  holder string, because every bot session shares one; this is how a stall resumes.
  (`roadmap-lead` D-2)
- **Shaping end, in order:** commit, push, release, then open the PR as the last act, titled
  `docs: shape the <id> EPIC`. Once the PR is open the planner owns the worktree. (DEC-13,
  `roadmap-lead` D-2)
- **Advisory:** the claim binds only sessions that take it; no hook denies a command. (DEC-3, DEC-13)

## Census findings

`make branches` reports and changes nothing. One line each, `<CODE> <ref> <detail>`, in this order.
(DEC-3)

| Code | Reported when |
|---|---|
| `DUPLICATE` | a live id has a second branch or worktree besides `feature/<id>` and `.worktrees/<id>` |
| `PREFIX` | a branch is not `feature/`, `release/`, `hotfix/`, `develop`, `main`, `master` or `releases` |
| `ARCHIVED` | `feature/<id>`, `feature/<id>-t<n>-<m>` or worktree `<id>` exists and `<id>` is archived |
| `TASK-MERGED` | a task branch whose tip is contained in `feature/<id>` or `develop` |
| `ORPHAN` | a branch outside the bases that is no live EPIC's, no open PR's head, no unmerged `release/` or `hotfix/` |
| `UNPUSHED` | a worktree's branch has a commit reachable from neither `origin/<branch>` nor `origin/develop` |
| `DIRTY` | a worktree has uncommitted changes |
| `STALE-CLAIM` | a worktree's claim holder is dead and its tree is dirty |

Clean output is `branches: clean`.
