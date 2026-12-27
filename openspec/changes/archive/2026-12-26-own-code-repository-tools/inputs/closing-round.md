# Closing decision round: own-code-repository-tools

> Secondary input, not groomed. For the owner. The PLAN (`design.md`, `tasks.md`) passed the gate:
> run 1 at 7.8 of 10 with ten gaps, gap check ten of ten closed (`evidence/clarity-gate.md`). No gap
> is open. The repository names its merge policy (P-0009), and the PLAN adds no library, so neither
> is asked. After this round, delivery asks only on a scope change or a breaking public interface.

Answer with the option letter per question; "all as recommended" accepts every recommendation.

**Answered 2026-12-25, by the owner through the roadmap lead: accept as recommended. Q1 A, Q2 A,
Q3 A, Q4 A, Q5 A, Q6 A; the size is accepted and nothing is cut.** The sentence on the two draft
component rows in Q1 (D-10) was added after the lead's cross-check and is not covered by the answer.

## Q1 A new module for environment reads (D-6, RISK-8)

The gate's rule forbids `os.environ` outside one module. `tools/` has 9 such reads and the tests 83.
The EPIC did not name a new module.

- **A (recommended)** Add `tools/config_resolver.py` with three small functions; every read goes
  through it. The 92 findings leave the lists. The file, and `tools/exceptions.py`, each get a
  draft component row that you read back at the close (D-10).
- **B** No new module; the 38 files stay listed for that rule for good. "0 on the list" is missed.
- **C** Ask `own-code-gate` to drop the rule for this repository. It changes a sibling EPIC.

## Q2 Tasks larger than three files (D-8, D-5)

Two departures from the task limit: a test task covers one rule over all the stage's test files
(54 and 81 files), and each cleaning task also edits the two list files.

- **A (recommended)** Accept both. The edits are one command or one rule each, checked by counts.
- **B** Keep three files per task: about 45 more tasks of the same edit, and a longer PLAN.

## Q3 Files that stay listed (D-9, RISK-7)

Some findings cannot be removed inside the no-gos: a finding whose fix changes output, the 25 data
files under `tests/`, a script run by path, a line that needs a paid model to test. Each is named
with its reason in the close.

- **A (recommended)** Accept; the success measure "0" is read as "0 but the named files".
- **B** Hold to 0: re-shape the EPIC to allow exemptions or behaviour changes.

## Q4 Whole-message tests before the lint is cleaned (D-4, RISK-1)

The lint's tests mostly check a part of a message. Before stage 4 edits a check function, task 4.1
writes a test of its whole message list. This adds tests (their number is known only at delivery).

- **A (recommended)** Accept: it is the only proof that no message changed.
- **B** Rely on the existing tests; a reworded message could pass unseen.

## Q5 The risks to accept

RISK-1 a check stops firing after the split (mitigated: bodies compared, name test).
RISK-2 the split conflicts with open work (mitigated: alone, merged when no other PR edits the file).
RISK-3 a fault in `tools/roadmap` stops the unattended lead (mitigated: last area, its tests unchanged).
RISK-4 the work outgrows LARGE (cut: a stage not reached stays listed).
RISK-5 the automatic split of assertions changes a test (mitigated: counts per file).
RISK-6 the PLAN is stale when delivery starts (mitigated: task 1.1 checks A-1 to A-8 and stops).
RISK-9 no impact analysis at planning, the code index is stale (mitigated: task 1.1 runs it).

- **A (recommended)** Accept all seven as mitigated.
- **B** Name the risk you do not accept, and what you want instead.

## Q6 Three things the planner did that depart from the method

(1) The PLAN was derived before the earlier EPICs are archived, on your words "Start shaping them in
parallel". (2) The spec delta was written by the planner, not a subagent. (3) The three files hold
60 KB against the 32.8 KB recommended at LARGE, because of 57 tasks. Also: the proposal's "Modified
Capabilities" now names `lint-contract` (one added requirement), where it said "None".

- **A (recommended)** Accept as logged in `evidence/decisions-log.md`.
- **B** Ask for a shorter PLAN: the tasks of a stage are then merged and name fewer files.

# Round 2, after the re-shape of 2026-12-25

**Answered 2026-12-25, by the owner through the coordinator: all six as recommended. Q7 A, Q8 A,
Q9 A, Q10 A, Q11 A, Q12 A; the EPIC stays one LARGE.** For Q9 the line now reads "`own-code-gate`
archived", in the proposal and the roadmap row, and D-10 says which of the two EPICs writes the
component row.

The owner decided on 2026-12-25 that the type check is built here for `tools/` only, that the test
files and the scenario count are two other EPICs, and that an independent reader gates the PLAN.
The answers of round 1 stand where the PLAN did not change. What no longer applies in round 1: in
Q1 the 83 reads of the tests and `tools/exceptions.py`; in Q2 the test tasks (the list files beside
a task stand); in Q3 the data files under `tests/`; in Q5 RISK-5. The import-set test (old task
1.2) is cut, as the decision allowed. Below are only the new or changed questions.

## Q7 The form of the type list (D-11)

32 of the 50 files fail strict mypy today (404 errors). The list must let them pass until cleaned.

- **A (recommended)** One section per failing module that names the error codes it fails. A listed
  module cannot gain an error of another code. Tried: 32 sections, mypy then reports nothing.
- **B** One section per failing module with `ignore_errors`. Shorter; a listed module can gain any
  error until it is cleaned.
- **C** The scaffold's form, sections that relax flags. It cannot silence some codes found here
  (`union-attr`, `arg-type`), so those files could not be listed at all.

## Q8 A stub package for `yaml` (D-11; an external library)

mypy needs type stubs for `yaml`, which 13 files import. The stubs are a tool of the check, pinned
in `requirements-quality.txt` beside mypy; `tools/` does not import them and CI installs them only
for the advisory step.

- **A (recommended)** Pin `mypy==1.20.2` (the scaffold's pin) and `types-PyYAML==6.0.12.20261223`.
- **B** No stub package: `yaml` is ignored, and every value read from YAML is untyped. One pin less;
  the check sees less.

## Q9 `Starts after:` (the owner's field; `own-code-gate` DEC-6 sets the order)

The line reads "`own-code-architecture` archived". The review of the four EPICs found that the
files of this EPIC need only `own-code-gate` (the target, the Ruff list, the guard) and one
component row of the architecture records. The PLAN is written on the present value.

- **A (recommended)** Change it to "`own-code-gate` archived". This EPIC can then run beside
  `own-code-architecture`. Changes: the line, the roadmap row, and D-10 (the row for
  `tools/config_resolver.py` is added by whichever of the two EPICs is delivered second).
- **B** Keep it. Nothing changes; this EPIC waits for the architecture records.

## Q10 The size (appetite)

After the split the EPIC is one outcome: `tools/` on the standard, with the type check that keeps
it there. It is 45 tasks in 6 stages (it was 56 in 9), LARGE at its upper edge, and the three
files hold 67 KB against the 32.8 KB recommended (60 KB before: fewer tasks, a longer design).

- **A (recommended)** Keep it as one LARGE. The split of `lint.py` (stage 5, 10 tasks) is the one
  structural change DEC-1 names, and it needs stage 4 done first.
- **B** Make the split of `lint.py` its own EPIC after this one: 35 tasks here, 10 there, a fifth
  own-code EPIC on the roadmap.

## Q11 The new risks to accept

RISK-10 the type check slows `make validate` or breaks on a new release (mitigated: exact pins,
the seconds are measured in task 1.3).
RISK-11 another pull request that edits a listed module of `tools/` meets the type check from
stage 1 on (accepted as the purpose of the check).
RISK-12 a line in another open change that holds a decision id and a settings file's name makes
the guard pass every list change (this EPIC keeps its own files clean; it cannot hold others).

- **A (recommended)** Accept all three.
- **B** Name the risk you do not accept, and what you want instead.

## Q12 A caller's file may join a task (D-5)

Typing a function can make mypy fail in a file that calls it. D-5 lets the task fix a clean
caller in the same commit, or add the new error code to a caller that is still listed. A task can
so touch more than its three files; with more than three such callers it stops and is split. The
two list files also come beside the last task of each stage, which removes the entries left.

- **A (recommended)** Accept: the alternative is a red gate between two tasks.
- **B** Forbid it: the callee then keeps its old signature and stays listed until its callers are
  cleaned, and the order of the areas has to change.
