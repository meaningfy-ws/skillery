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

## The PLAN derived again after the re-shape of 2026-12-25

run 5, 2026-12-25, 8.0/10, fail
run 6, 2026-12-25, gap check of 8.0/10: 8 of 8 gaps closed, pass

Runs 1 to 4 scored the PLAN of three outcomes. The owner's re-shape (the type check built here,
the tests and the scenario count split off) made a new PLAN, so it was attacked again by
`plan-attacker` and scored again: run 5 by the named agent `gate-runner`, as an independent reader,
not inline. It scored actionability 7.5, specificity 8.5, consistency 7.0, structure 9.0,
disambiguation 7.5, reference clarity 9.0. The gap check, run 6, was inline, by the planner. The
gaps and how each was closed:

1. Task 1.7 compared the type settings with the stage's base, where the file does not exist. In
   stage 1 it compares with the commit of task 1.2.
2. D-7 had two rules for a shared helper, and four helpers and one constant had no task. D-7 has
   one rule (shared by two new modules: to `reading.py`), task 5.2 names the five and searches for
   others, and a new check module imports from `reading.py` only.
3. `optional` was defined with two arguments and called with one. Its default is `None`, and task
   4.5 holds the present expression.
4. Task 1.1 forbade an edit it ordered. It writes the baseline, and the log only when it stops; a
   line that lifts the guard is a failed A-2; the lead searches and rewords before each pull request.
5. Acceptance lines passed with no work. The move tasks check the module of each moved function
   (`MOVED`); the page tasks name what the page must hold or list each line read.
6. The test files did not follow D-4's naming, task 1.6 left one module out, and tasks wrote a
   report they did not list. D-4 names the file the task names; 1.6's file covers both tools; what
   stays unchanged is reported to the lead, who writes the comparison report.
7. The five confirm tasks had four files. The two list files come beside every task that removes
   an entry, the stage's last task included; put to the owner in the closing round, Q12.
8. The accepted invariant "no new runtime dependency" had no row, and the logged reason was wrong.
   INV-6 holds it for this EPIC's changes by the lead's reading of the added imports per stage; the
   log line is corrected. No lasting test, as the no-go allows one new check.

Also changed on the reader's remarks: INV-5's home is the service; a task stops when more than
three callers' files would join it (D-5).

Not checked by the gap check: no command of the PLAN was run but mypy with D-11's settings and a
trial list (32 sections, no error on the 50 files); the guard was read, not run; the shared helpers
of gap 2 were confirmed by a search for their definitions, not for every user; the gap check is
the planner's own reading, not a second independent run.

run 7, 2026-12-25, change check of 8.0/10: 5 of 5 parts sound, pass

After the owner's answer to Q9 (`Starts after:` is now `own-code-gate` archived). No key decision
of `proposal.md` changed, so the revision is not large and gets no new run 1. The parts read
against the checklist, inline:

1. A-5: it names the sign of delivery (`tests/test_code_records.py` on the task's branch), and the
   verdict "not delivered", which stops nothing.
2. D-10: it says which EPIC writes the row in each order of delivery.
3. The error-matrix row for the architecture test: it covers the test arriving during delivery.
4. Tasks 1.1, 1.5 and 6.6 and the head of `tasks.md`: each names the condition, the file written
   and the start condition as D-10 and the proposal do.
5. Open Questions: none; both rounds are answered.

Not checked: that the builder of `own-code-architecture` writes the row when that EPIC is
delivered second; its PLAN says its test fails on a file no row names, and it was not edited.
