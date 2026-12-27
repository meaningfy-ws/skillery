# EPIC: Count the feature scenarios by kind for the BDD decision

**Parents:** seeds `inputs/seeds/owner-seed.md`, `inputs/seeds/split-decision.md`; `own-code-gate` DEC-7; `own-code-repository-tools` at commit `076e2187`, its decisions on the sorting table and on the BDD decision (`inputs/qa.md`, Q4 and Q5)
**Starts after:** none
**Extends:** the feature files under `tests/` with their `@manual` tag and `Proved by` comments, read as they are; new, because no count exists: one table in this change's `evidence/`

## Why

The owner's seed asks for BDD in skillery's own code. The repository holds 607 scenarios in 61
feature files under `tests/`, and no test executes one. A test runner can execute a scenario about
code and cannot execute how an agent behaves, and nobody has counted how many scenarios are of each
kind. Without that number the decision on executable scenarios is a guess, and its cost (one step
definition per step of every chosen scenario) cannot be judged. `own-code-gate` DEC-7 defers the
decision until the scenarios are sorted. The sorting sat in `own-code-repository-tools` as its last
stage, behind 50 tasks it shares no file with; the owner split it off on 2026-12-25, so it can run
now.

## Appetite

**SMALL**, lower edge: one table in one evidence folder, no code and no new concept. It is not TINY
because the table rests on about 420 judgements under one rule (the 185 manual scenarios are read
from their tag), checked by a second reading, and ends in an owner decision. A script, a tag or a step definition would outgrow it and is a no-go.

## Kind

general

## Solution outline

1. Every scenario of the feature files under `tests/` is listed once with one class: `code`, `agent`
   or `manual` (DEC-1).
2. One table per feature file is tallied from the list, with the rule that tells the classes apart
   (DEC-1).
3. The owner gets the table, one question and a recommendation: do the code scenarios become
   executable (DEC-2).

## Success measure

Measured by the commands of `design.md` on the commit the list names as its base.

| Measure | Baseline (2026-12-25, `c0b43434`) | At the close |
|---|---|---|
| Scenarios with a class | 0 of 607 | every scenario the count finds, each once |
| Sum of the table | no table | equal to the count in the files |
| Second reading of a sample | none | at least nine in ten classes agree |
| Files changed under `tests/` | not applicable | 0 |

Must not be used to reach it: a count adjusted to make a sum fit; a scenario left out or listed
twice; a feature file edited so that it sorts more easily; a sample chosen by hand.

## Demo

The owner opens `evidence/feature-sorting.md`, reads the three totals and the rule, then answers the
question in `evidence/bdd-question.md`: executable code scenarios in a new EPIC, or not.

## Key decisions

- **DEC-1** `own-code-gate` DEC-7 asks that the scenarios be sorted into those about code and those
  about agents, and does not say what the sort leaves behind. It leaves one table in this change's
  evidence: per feature file, the scenarios a test could run, those about an agent's behaviour and
  the manual ones, with the rule that tells them apart. Because:
  - the decision needs a count, not a new structure;
  - the lint and 17 test modules name these files by path;
  - a tag is useful only once scenarios are executed.

  So: no feature file is edited, tagged or moved. Not: a tag per scenario with a lint check, which
  edits 61 files before anyone has decided to execute one.
- **DEC-2** Whether the code scenarios become executable depends on the count, and the decision is
  the owner's. The EPIC closes by putting the table, one question and a recommendation to the owner;
  executable scenarios, if chosen, are a new EPIC on the roadmap. Because:
  - the size of this EPIC must not depend on a number nobody has yet;
  - a runner is a new dependency of the test suite;
  - the seed asks for BDD and does not say for which scenarios.

  So: no step definition and no BDD runner is added here; the answer is logged in
  `evidence/decisions-log.md`.
- **DEC-3** A count by hand over 607 scenarios can be wrong with nobody noticing. The sorter writes
  one line per scenario, the table is tallied from those lines by a command, and a second reader
  sorts a sample without seeing the first classes. Because:
  - a list can be compared with the files line by line, a bare count cannot;
  - the second reading measures whether the rule is clear;
  - both cost less than a decision taken on a wrong number.

  So: the list stays in the evidence beside the table. Not: a counting script in `tools/`, which
  would be new code for one use.

## No-gos

- No feature file edited, tagged, moved or deleted; no file under `tests/` changed.
- No executable scenario, step definition or BDD runner, and no new dependency.
- No script, tool or lint check; the commands are run from the PLAN.
- No judgement of a scenario's quality or worth, and no scenario rewritten.
- No EPIC shaped for executable scenarios here; it follows the owner's answer.
- Nothing about Ruff, the formatter, types or the gate's lists.

---

## Reconciliation

As delivered, 2026-12-26.

| Part | Delivered | PR |
|---|---|---|
| EPIC and PLAN | shaped, gated, closing round answered | [#1073](https://github.com/meaningfy-ws/skillery/pull/1073) |
| Stage 1, the only build stage | 63 feature files and 623 scenarios on base `8eaaa586`, each sorted once: `code` 126 (92 proved), `agent` 308, `manual` 189; the table tallied from the list; second reading 28 of 28; the BDD question with recommendation B | [#1080](https://github.com/meaningfy-ws/skillery/pull/1080) |
| Close | acceptance report and acceptance; the BDD question answered B by recommendation | [#1081](https://github.com/meaningfy-ws/skillery/pull/1081) |

Against the success measure: 623 of 623 scenarios have a class; the sum of the table equals the count
in the files; the second reading agrees on 28 of 28; 0 files changed under `tests/`. The count is 623
in 63 files, not the 607 in 61 of planning, because `develop` was merged in before delivery
(`evidence/decisions-log.md`, base).

Shaped and not delivered: the owner's own answer to the BDD question (Demo, DEC-2). It was answered B
by recommendation under the standing acceptance, and the owner can overturn it
(`evidence/acceptance.md`). No EPIC for executable scenarios follows, since the answer is B.

## What Changes

- `openspec/changes/own-code-scenario-count/evidence/`: the list of scenarios (`scenarios.tsv`), the
  second reading (`second-reading.tsv`), the sorting table (`feature-sorting.md`), the question to
  the owner (`bdd-question.md`), and the records of delivery and the close.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes; no spec delta.

## Impact

- No code, test, feature file or document outside this change is affected.
- A feature file added on `develop` after the base commit `8eaaa586` is not in the table; the table
  names its commit (RISK-2 of `design.md`).
