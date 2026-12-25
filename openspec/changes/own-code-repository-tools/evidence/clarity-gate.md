# Clarity gate: own-code-repository-tools

run 1, 2026-12-25, 7.8/10, fail
run 2, 2026-12-25, gap check of 7.8/10: 10 of 10 gaps closed, pass

Run 1 was by the named agent `gate-runner` (LARGE), after the attack by `plan-attacker`; the gap
check was inline, by the planner. Run 1 scored actionability 7.5, specificity 8, consistency 7.5,
structure 9, disambiguation 7, reference clarity 8.5. Its gaps and how each was closed:

1. Done-when lines passed while the lists still hid the findings. `QA` now deletes the task's
   entries first and commits the deletion with the fix (D-5, the head of `tasks.md`); the last task
   of a stage confirms the lists.
2. The name test pinned every function's body for good. It now holds names only; the bodies are
   compared once, base against head, by a command in D-7, into `evidence/compare-5.md`.
3. The check modules of `checks/` were cleaned with no whole-message test. Task 4.1 covers every
   check function that 4.2 to 4.7 edit.
4. Lines changed only for a type error got no test. Tasks 2.1, 3.1 and 6.1 name type errors.
5. INV-1 named tests for the lint and the generators only. Its Test cell names the tests of every tool.
6. A-4 contradicted D-1 and A-1 could not be checked. A-4 is a plain stop; A-1 compares the number
   of files with a debt entry with 34 and 135, and task 1.1 counts them.
7. Constants and two checks had no home in the split. D-7 says which constants go to `reading.py`,
   assigns `groomed_spec_purpose` and `agent_skill_alignment`, and gives a rule for any other.
8. Tasks 7.4 and 8.4 were "any other finding". Each test task is now one rule family (7.4 and 7.5,
   8.4 and 8.5), and D-8 holds the counting command.
9. `inputs/closing-round.md` was cited and absent. It is written, and the design says the decisions
   stand as written unless the owner's answer changes one.
10. D-6 read as if no script run by path could import `tools`. It names the one file that cannot
    and the three tools that are routed; task 3.8 routes `outcome_upload.py`.

Not checked by the gap check: the two commands of D-7 and D-8 were run once on this branch and
print; no fix of a finding was tried.
