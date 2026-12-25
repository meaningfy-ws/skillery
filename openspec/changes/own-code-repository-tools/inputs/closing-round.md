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
