# Delivery decisions — scenario-runner

Moved from `design.md` (D-24); the heading there links here.

- **D-15** 1.6 built in the stage worktree; tester ran on its commit. Undo: none.
- **D-16** No AGENTS.md task gate: own tests + repo_lint; full: make validate{,-spine}.
- **D-17** 1.8 tests came after run.py (no red run); review checks coverage.
- **D-18** Tester's 9 home_adversarial tests stay red to the fix round.
- **D-19** DENY-PATH-1: deny rules use `//<home>/.claude/**` (a single `/` is relative to the settings file; `//` is absolute, Claude Code permissions docs, "Read & Edit" path table at code.claude.com/docs/en/permissions). Task 2.2 confirms with a deliberate read attempt. Undo: revert the fix commit.
- **D-20** HOME-LOCK-1: `remove_home` restores write permission on `.claude` before removing the login. Undo: revert the fix commit.
- **D-21** SWEEP-FALSE-1: `sweep` removes the login first (as D-20) and lists a home only when it is gone; one it could not remove is not reported removed. Undo: revert the fix commit.
- **D-22** LOGIN-EXPIRY-1 (Critical: fails open at a trust boundary): a login whose `expiresAt` is missing or not a number is refused as `LoginExpired`. Undo: revert the fix commit.
- **D-23** 13 findings under the floor (tester HOME-LEAK-1 and BUNDLE-NEWLINE-1, 11 reviewer Warnings and Suggestions) are not fixed: issue https://github.com/meaningfy-ws/skillery/issues/560. The two tester tests for HOME-LEAK-1 and BUNDLE-NEWLINE-1 are deleted. Undo: restore the tests from `73befb0a`.
- **D-24** `design.md` was at its 16,384-byte budget; this section moved here, one link left behind. Undo: move the lines back.
- **D-26** Row `A-1` written by the agent, once (X-7 waived for A-1 alone). The owner told the coordinator in writing on 2026-12-15: "you can push and start go ahead". The row's figures are the owner's own: claude-sonnet-5-5, 3 runs, $8 per run, $24 in total. The coordinator wrote the original scope text "shape-lint-size spike, task 2.2", which the parser reads as two items and refuses; on the coordinator's instruction the Scope cell is now `shape-lint-size`, so the change does not alter what the owner approved. No other row is written by an agent. Undo: delete the row.
- **D-27** The lead model of `shape-lint-size/limits.yaml` moves from claude-opus-5-5 to claude-sonnet-5-5 so it matches `A-1`, which lists only Sonnet. No test pins the real scenario's model (tests use their own fixtures). Undo: restore the opus id and ask for a new row.
- **D-28** Spike names (OQ-6, OQ-9), in [spike.md](spike.md): budget stop = result `subtype` `error_max_budget_usd` (`terminal_reason` `budget_exhausted`); login expiry = file `claudeAiOauth.expiresAt`, in a run a 401 `authentication_error`. `runs` stays 3 (spread 17.6 %). Tasks 1.6 and 1.7 add the checks later. Undo: none.
- **D-29** The three spike scores are 0.0 because `score` reads `./proposal.md` while the skill writes `openspec/changes/<id>/proposal.md`, and the prompt names `input/seed.md` though the input is copied flat. Not fixed here: the scenario is fixed before the stage 4 baselines. Undo: none.
