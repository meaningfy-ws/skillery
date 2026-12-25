# Clarity gate: own-code-repository-tools

run 1, 2026-12-25, 7.8/10, fail
run 2, 2026-12-25, gap check of 7.8/10: 10 of 10 gaps closed, pass
run 3, 2026-12-25, change check of 7.8/10: 3 of 3 parts sound, pass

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

Run 3, inline, read the three parts changed after the lead's cross-check of the four PLANs: (1) A-4
and `QA` say that a test file leaves the Ruff list only and keeps its mypy section; (2) D-10, A-5,
the error matrix and tasks 1.3 and 3.8 give a new file directly under `tools/` a draft row beside
C-26 or C-19, with the owner's read-back and the flip in 9.2; (3) task 3.8 is cut into 3.8 and 3.9,
each within three files. Each names its files, its check and its trap. Not checked: that the records
test of `own-code-architecture` accepts a draft row beside a present one (A-5 holds it).

Not checked by the gap check: the two commands of D-7 and D-8 were run once on this branch and
print; no fix of a finding was tried.

run 4, 2026-12-25, change check after the re-shape of DEC-1: 4 of 4 parts sound, pass

Run 4, inline, read the parts the owner's re-shape changed (`inputs/qa.md`, Q9). (1) DEC-1 names one
structural change and says what is not done and why. (2) No task creates an `exceptions` module or
moves a class: 3.2, 3.3, 3.8, 4.5 and 6.2 are plain cleaning tasks within three files, and `N818`
is a rename in place with an alias (D-5). (3) D-10, task 9.2 and the manual scenario name one draft
row, for `tools/config_resolver.py`. (4) No file of the PLAN still names `exceptions.py` as a file to
create. Nothing was added, so no new input, state or order of events arises. Not checked: whether a
class whose `N818` rename is blocked by a printed name exists; D-5 already keeps such a file listed.
