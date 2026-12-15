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
- **D-25** APPROVAL-DUP-ID-1: the PLAN is silent on two approval rows sharing an id; `decide` refuses it (ambiguous, fail closed) instead of using the first row, and the INV-1 oracle says the same; two `@example`s pin it. Security surface: approval refusal logic. Undo: revert the fix commit.
