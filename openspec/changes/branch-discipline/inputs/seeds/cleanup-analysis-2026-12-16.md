# Seed: the cleanup and its analysis, 2026-12-16

Secondary, never groomed or deleted. This is the failure-first record of the EPIC. It was written by
the session that cleaned the repository, and the owner accepted it ("I accept your recommendations").

## What the cleanup took

- 15 worktrees went down to 2: the main checkout and `develop`.
- 42 merged branches were deleted, 22 local and 20 remote.
- PR #597 and PR #605 were resolved by hand, and so were the back-merges #535 (4.1.2) and #538
  (4.1.3). #538 conflicted a second time after #535 merged. #606 needed the roadmap regenerated
  twice.
- One `wip:` commit, which had no PR and was 86 commits behind `develop`, was reworded, rebased and
  merged as #606.
- Two commits that existed only locally, on `feat/hook-driven-sessions`, were kept as the tag
  `archive/hook-driven-7566a2eb`. The work had been rewritten on `develop`, and the branch's tests
  failed 8 of 48 against `develop` because the interfaces had drifted.
- Every conflict was in a generated file (`docs/development/roadmap.md`, `roadmap.html`), in
  `CHANGELOG.md`, or in a section duplicated by a rebase. None was in real code.

## How the mess arose

| Seen | Cause | Rule that should have stopped it |
|---|---|---|
| Two worktrees and two branches for one EPIC (`feature/` and `feat/hook-driven-sessions`); one held 2 commits that were never pushed. `evidence-scope` was spread over three worktrees. | Nothing records which branch and worktree belong to an EPIC; the roadmap's Branch column was `—` for every EPIC. | `epic-delivery` "One EPIC, one branch", with no check |
| Worktrees in four places: `~/orca/workspaces/…`, `~/work/workspace-charm/as-*`, `.worktrees/`, `.claude/worktrees/`. | Orca and Claude Code create worktrees at their own default paths; `orca worktree create` takes no path. | P-0012 (`.worktrees/<change-name>` only), which cannot hold for Orca |
| Branches named `feat/`, `docs/`, `fix/`, `chore/`, `costezki/…` and `worktree-…`. | The tools generate names; the prefix table in `meaningfy-git-workflow` has no home for docs, fix or chore work. | The naming rule, unenforced |
| About 20 merged branches left on the remote. | `epic-delivery` keeps the branch between stages; cleanup belongs to an occasional Assessment session (`initiative-flow` DEC-3); `meaningfy-git-workflow` says "delete after merge". | The two skills disagree and nobody owns the close |
| Work only on a laptop: a `wip:` commit with no PR; stage-2 commits that landed after #593 merged were stranded. | No push rule; no step resyncs the EPIC branch after a stage merge. | None |
| The roadmap pages conflicted in nearly every PR. | Every stage regenerates the same committed generated file. | "Regenerate, never hand-merge", applied by hand each time |
| The 4.1.2 and 4.1.3 back-merges sat conflicting for days. | A hotfix writes its release section next to `[Unreleased]`, where `develop` also adds lines. | `meaningfy-release` owns the back-merge, with no time limit |
| A new worktree could not run `make validate` or `make roadmap`. | No `.venv` or `node_modules` in a fresh worktree. | None |

## Other findings

- The bot `skillery-lead`'s automation "Next stage after merge" carries a whole branch rule as
  prompt text, "until initiative-flow lands". `initiative-flow` was archived on 2026-12-15, so the
  standard now lives in a bot prompt and not in a skill.
- Git refs cannot nest, so `feature/x` and `feature/x/y` cannot both exist.
- `git branch -d` can refuse a merged branch when the local `develop` lags `origin/develop`.
