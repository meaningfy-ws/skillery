# Closing decision round: own-code-scenario-count

> Secondary input, not groomed. For the owner. The PLAN (`design.md`, `tasks.md`)
> passed the gate: run 1 at 8.9 of 10 with three gaps, gap check three of three closed
> (`evidence/clarity-gate.md`), scored inline by the planner. No gap is open. The repository names
> its merge policy (P-0009) and the PLAN adds no library, so neither is asked. After this round,
> delivery asks only on a scope change; its one planned question is the BDD decision itself.

Answer with the option letter per question; "all as recommended" accepts every recommendation.

**Answered 2026-12-25, by the owner through the coordinator: every question takes its recommended
option. Q1 A, Q2 A, Q3 A, Q4 A, Q5 A.** The PLAN already holds these options; nothing in it changes.

## Q1 The kind of the EPIC

The old EPIC was of kind `development`, which ends with every scenario traced to a test. This part
writes no code and no test: it reads 61 feature files and writes three evidence files.

- **A (recommended)** `general`: done when the checks of the PLAN print nothing and you have
  answered the BDD question. The main session delivers it, with one read-only subagent as second
  reader. Reason: there is no code for a builder or a tester.
- **B** `development`: the same work, run by the delivery team with its stage check and acceptance
  demo. It adds roles and no check.

## Q2 A fourth figure in the table: scenarios that already name their test

107 of the 607 scenarios have a comment above them such as `# Proved by: tests/test_x.py::test_y`.
The answered decision asked for three counts per file: code, agent, manual.

- **A (recommended)** Add "of which proved" beside the code count. Reason: it is read by a command,
  costs nothing, and tells you how many code scenarios are already tied to a pytest test, which is
  what you weigh against a BDD runner.
- **B** Three counts only, as answered. The question to you then says nothing about existing tests.

## Q3 How sure the count must be (RISK-1)

About 420 scenarios are sorted by reading; the 185 manual ones are read from their tag. A second
reader, who does not see the first result, sorts every 15th of them (28 scenarios).

- **A (recommended)** The sort stands when nine in ten agree (26 of 28). Below that, the rule gets
  an example, the files in doubt are sorted again and a new sample is read; a second failure stops
  the work and comes back to planning. Reason: the decision turns on the order of magnitude.
- **B** No second reading; the count is as good as one reader.
- **C** A second reader sorts all 420. About fifteen times the reading for a few scenarios' gain.

## Q4 The table is of one commit (RISK-2)

Feature files are added most weeks. The table names the commit it counted and is not updated.

- **A (recommended)** Accept. Reason: a few new scenarios do not change the decision.
- **B** The count is repeated on the day you decide. One more pass over the new files.

## Q5 Unclear scenarios are counted as agent scenarios and left alone (RISK-3)

A scenario that fits neither class clearly is counted as `agent`, so the code count is never
overstated. It is not repaired, tagged or reported one by one.

- **A (recommended)** Accept. Reason: repairing scenarios is other work, and a list of unclear ones
  was not asked.
- **B** Also list the unclear scenarios in the evidence, for a later clean-up. One more column.
