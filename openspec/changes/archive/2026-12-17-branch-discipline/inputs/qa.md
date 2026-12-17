# Q&A record: branch-discipline

Shaping session, 2026-12-16, owner present. Four rounds, the LARGE cap. Before round 1 the owner
accepted the analysis's recommendations as a whole (`seeds/owner-request-2026-12-16.md`):

- keep the EPIC branch between stages;
- move Orca's worktree location to `.worktrees/`;
- shape an EPIC;
- adopt rules 1 to 10 of `seeds/cleanup-analysis-2026-12-16.md`.

Those are DEC-9 to DEC-11.

## Round 1

## Q: Orca's worktrees go to `~/orca/workspaces/<repo>/<name>` and its CLI takes no path. What should P-0012 become?
- Asked because: P-0012 cannot hold for sessions that Orca starts.
- Answer: one place per tool. Orca's folder for Orca, `.worktrees/<id>` for everything else, and the
  name is the identity. Revised in round 4.
- → DEC-1 (the fallback)

## Q: Which pieces does this EPIC deliver?
- Asked because: the analysis named more than one EPIC's worth of work.
- Answer: all four.
  - The git-workflow rules: a lifecycle section, pointers from `epic-delivery`, the bot's rule moved
    into the skill, and the prefix table fixed.
  - The census check.
  - The roadmap merge driver.
  - The same-day back-merge rule.
- → DEC-2

## Q: How hard should the rules bite?
- Asked because: `initiative-flow` DEC-13 chose no check, and the rules were broken anyway.
- Answer: the census plus a session-start line. It runs at the bot's session start and in the
  Assessment session, reports only, and blocks no command. It reverses DEC-13 for the census only.
- → DEC-3

## Q: At archive, who removes the worktree and the branches?
- Asked because: `epic-delivery` and `meaningfy-git-workflow` disagree, and the Assessment session
  is occasional.
- Answer: the archive step. After the archive PR merges, the lead removes the worktree, deletes both
  branches and prunes, but only when the census shows no unpushed commit or dirty tree.
- → DEC-4

## Round 2 (it confirmed round 1: LARGE, starts after none, shares files with `orca-binding`)

## Q: When a stage runs several builders, how does each get its own working tree?
- Asked because: the owner's seed names "subbranches each with a workingtree".
- Answer: task branches `feature/<id>-<task>`, merged into `feature/<id>` by a PR and deleted on
  merge. This is against the recommendation, which was detached child worktrees.
- → DEC-5

## Q: Should this EPIC fix the missing `.venv` and `node_modules` in new worktrees?
- Answer: yes. A `make worktree-setup` that links both from the main checkout, wired as Orca's repo
  setup hook.
- → DEC-8

## Invariants asked
- **I-1** A live EPIC has at most one EPIC branch (`feature/<id>`) and one EPIC worktree. Holds: one
  `feature/x` and one worktree `x`. Breaks: `feature/x` beside `feat/x`, or two worktrees on
  `feature/x`.
- **I-2** Every remote branch other than `develop`, `main` and `releases` belongs to one of these:
  - a live change;
  - an open PR;
  - a release or hotfix in flight.
  Holds: `feature/evidence-scope` while `evidence-scope` is live. Breaks: `feature/x` after `x` is
  archived.
- **I-3** No close-out deletes a branch or worktree that holds a commit missing from both its remote
  and `develop`, or whose tree is dirty. Holds: deletion after push and merge. Breaks: deleting
  `feat/hook-driven-sessions` with its 2 local-only commits.
- **I-4** After any merge, `docs/development/roadmap.{md,html}` equal the generator's output on the
  merged inputs. Breaks: one side of a conflict picked by hand.
- Answer: all four accepted.

## Risk question
- **RISK-1** Orca changes its paths or names. Mitigation: the census reads `git worktree list`,
  never a fixed path.
- **RISK-2** The merge driver lives in `.git/config`, not in a clone. Mitigation: `worktree-setup`
  installs it, and when it fails a normal conflict stays.
- **RISK-3** A close-out deletes live work. Mitigation: I-3.
- **RISK-4** `orca-binding` edits the same files. Mitigation: the second to land rebases.
- Answer: all accepted as mitigated.

## Round 3 (it noted that DEC-5 overrides `initiative-flow` DEC-2 for parallel stages, and the bot's "workers create no branch" line)

## Q: When does a builder get its own task branch and worktree?
- Answer: only for parallel builders. A stage with one builder works on `feature/<id>` in the EPIC
  worktree. Parallel builders each get `feature/<id>-t<n>-<m>` off `feature/<id>`, in a child
  worktree named `<id>--t<n>-<m>`.
- → DEC-5

## Q: How does a task branch get back into `feature/<id>`?
- Answer: the builder pushes and opens a PR into `feature/<id>` whose body names
  `openspec/changes/<id>`. The lead merges it with a merge commit after the stage's review, with
  `--delete-branch`, and removes the child worktree. Local gates run once, on `feature/<id>`,
  before the stage PR.
- → DEC-6

## Q: The bot's prompt carries the branch rule as text. What does this EPIC do?
- Answer: it delivers the text and the owner installs it. The standard moves into
  `meaningfy-git-workflow`, and `docs/environment/orca-bot.md` ships the shorter prompt and the
  `SOUL.md` lines. The owner pastes them in. `orca-binding` DEC-20 stands.
- → DEC-7

## Q: Do the scenarios cover what the EPIC must prove?
- Answer: all four groups signed off.
  1. **Census.** It flags a duplicate EPIC branch, an archived EPIC's branch or worktree, a task
     branch whose stage merged, a forbidden prefix, an unpushed commit and a dirty worktree. It is
     silent on a clean repository.
  2. **Close-out.** It removes and deletes everything, or refuses and names why.
  3. **Merge driver and setup.** Two roadmap-changing branches merge without a conflict. A failing
     driver leaves a normal conflict. `worktree-setup` makes a fresh worktree able to run the
     generator and installs the driver.
  4. **`@manual`, run as the acceptance demo.** The bot's session start shows the census line, and
     a parallel stage creates, merges and deletes task branches.

## Round 4

## Q: Orca has a per-project Worktree Location (stablyai/orca#27015, linked by the owner), which round 1 missed. Should P-0012 stay one place for all tools?
- Asked because: round 1 rested on the false premise that nothing changes Orca's path.
- Answer: spike first. Stage 1 sets skillery's Orca Worktree Location so that Orca creates
  `<repo>/.worktrees/<id>`, and checks it with one created worktree.
  - If it works: P-0012 stands unchanged.
  - If not: round 1's one place per tool.
- → DEC-1

## By recommendation, validated by the owner on 2026-12-16 ("DEC-12 is fine"; "fine with your recommendations of decisions, and also okay for dec12")
- **DEC-12** No typed branch field. A live EPIC's branch is derived: `feature/<id>` for each change
  folder not archived. The census reads that, not the roadmap's `branch` key. Rule 2 of the analysis
  wanted a roadmap Branch column as the registry, but a typed field is state that goes stale, which
  is the failure seen. `roadmap-spine` owns the roadmap.

## Amendment, 2026-12-16 (after the PLAN was gated at 9.2)

## Q: How was the planning triggered, and why the duplicates? Is it the bot?
- Asked by: the owner. Answered with the evidence in `seeds/planning-collision-2026-12-16.md`.
- Answer: yes. The bot's "Plan shaped EPICs" started a planner in the one EPIC worktree while the
  shaping session was still writing there.

## Q: Add a one-writer rule, as DEC-13?
- Recommendation:
  - A session claims a worktree before writing.
  - A shaping session hands over by releasing its claim and opening its PR last.
  - The bot waits on the claim.
  - The census reports claims.
  - The planner's filter narrows to shaping PRs.
  - The PLAN is revised and re-gated.
- Answer: "yes, add DEC-13 to branch-discipline".
- → DEC-13

## Invariant proposed with DEC-13, confirmed by the owner on 2026-12-16 ("Confirm I-5")
- **I-5** A worktree has at most one live claim. A dead claim over a dirty tree is taken only by its
  own holder resuming. Holds: the bot's planner is refused while the shaping session holds `x`.
  Breaks: the shaping session and the planner both write `x`, as happened on 2026-12-16.

## Taken while revising the PLAN, by recommendation; validated by the owner on 2026-12-16 ("Accept all", with RISK-8 to RISK-10)
- **D-11** The claim lives in the worktree's private git directory, not in a global state file, so
  it disappears with the worktree. "Live" means unreleased and the holder process still running.
  A claim with no known process, or from another host, stays live until released. The plan attack
  showed that a 2-hour fallback would free a long session's claim, which is the time lease DEC-13
  rejects. A resumed session re-takes its own claim by its holder string.
- **The shaping end.** Commit, push, release, then open the PR. After that the planner owns the
  worktree, and review fixes go through it.
- **RISK-10.** The claim is advisory and binds only the sessions that take it. A refused bot session
  is not retried, and a person restarts it.
- **The ownership split with `orca-binding`.** This EPIC owns the generic writer claim;
  `orca-binding` keeps its own start-once claim and takes this one as well, whichever EPIC lands
  second (RISK-8).
- **The filter.** The planner wakes on the title `docs: shape the`. The filter cannot see files, so
  it relies on the shaping PR's title convention.
