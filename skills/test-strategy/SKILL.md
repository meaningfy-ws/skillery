---
name: test-strategy
description: "Use to decide which check answers which question, and how any work (code, docs, an offer, a contract) succeeds or fails: \"how do we know this succeeded or failed\", \"which checks does this need before I publish it\", \"verification versus validation\". Not how to write a test (test-driven-development)."
license: Apache 2.0
metadata:
  purpose: quality
  area: cross-cutting
  subject: generic
  type: practice
  stage: any
  maturity: experimental
---

# Test Strategy

**First rule: for each activity we execute, we know when and how we fail and how we succeed, before
we start.** A module, a LinkedIn post, an offer and a contract clause all begin with two lines: what
success looks like, what failure looks like. This skill owns that discipline; the techniques that
check the work stay with the skills that own them.

## Quick Start

Input: "write a LinkedIn post announcing our new SHACL service."

1. **State success and failure first.** Succeeds: a cold reader given only the post says in one
   sentence what the service does. Fails: the reader cannot, or the antipattern check flags an advert.
2. **Take the checks from the matrix.** Read `references/generic-writing.md` and
   `references/cross-cutting.md` when the work is a post, an offer, a contract, a sales run or a
   note: it gives the rows below, each with its check, owner and who decides.
   - `CLR`, can a stranger act on it: the cold reader, CHK-33 (`technical-writing`).
   - `CLR`, genre defects: the writing antipatterns, CHK-86 and CHK-103 (`writing-antipatterns`).
   - `VER`, house rules: `rulebook check`, CHK-112 (`rulebook`).
   - `VAL`, is it the right post: the owner approves the stated success before drafting, CHK-161
     (`meaningfy-voice`, its Review profile).
3. **Draft, run the checks.** A failed criterion goes back to the draft, never to the post as a
   patch. Repeat until every criterion passes, or the owner accepts the miss.

## Workflow: the loop

1. **State** how the work succeeds and how it fails, before doing it.
2. **Do** the work.
3. **Challenge** it against those criteria, with the checks the matrix names.
4. **Decide:** pass, fail, or accept the miss. A person decides every `VAL` result, and accepting a
   miss, on any question, is a person's decision.
5. **Revise** the work, not the criteria. Change a criterion only by going back to step 1.

## Rules

### What a test is

A test is a criterion agreed before the work, a pass or fail result, and its evidence. "The cold
reader finishes the how-to without asking a question" is a test. "This section feels weak" is not:
turn it into a criterion ("a reader cannot find the install step in under a minute") or record it as
an opinion. A finding without a criterion is never a failed test.

### When a check runs

Run a check when its result is uncertain. A test run whose result you already know is not run: the
next gate that runs it anyway is its evidence. A non-test check (lint, types, architecture, docs) is
cheap and may be re-run. `epic-delivery` applies this to the stage loop.
Read `references/software.md` when you need which gate each role runs, and which runs queue: it adds *The gate ladder*.

### What a pass covers

A pass holds only for the object that was checked: these inputs, this build, this step. Report it as
"checked X with Y on Z; not covered: W".

- Write "proven" or "verified" only with that object named.
- Count what did not run, was refused, fell back or timed out apart from the passes.
- A score on the cases the work was tuned on is not evidence; score on cases its author has not seen.

Read `references/check-scope.md` when a later decision rests on a check, when work is tuned to a score
or compared with a reference: it adds the questions to ask and, per activity, what a pass misses.

### Verification and validation

Verification asks "did we build it right?": each artefact against its own specification, mostly by
agents. Validation asks "did we build the right thing?": each artefact against the need one level up;
it always ends with a person, and an agent never marks it done. Green gates prove verification only.
Who runs each, and when, in an epic delivery is owned by `epic-delivery`.

### The six questions

| Id | Question | Example in a code change | Example in a post |
|---|---|---|---|
| `VAL` | Are we building the right thing? | the developer runs the use case | the owner approves the stated success |
| `VER` | Are we building it right? | the tests and gates pass | house rules pass |
| `ADQ` | Are the checks representative, and do they bite? | the test fails when the code is broken | none: `accepted`, the work is assessed and reviewed, not tested |
| `ROB` | Does it hold at the edges and under attack? | a property test on odd inputs | the adversarial reader attacks the draft, CHK-161 |
| `CLR` | Can its reader act on it? | the docs page works for a cold reader | a stranger understands the post |
| `RSK` | What outside the work can go wrong? | a dependency or secret is exposed | a claim a client could hold against us |

### The five stances

A stance is the point of view a reviewer or a brief takes; a review lens or a brief takes one. The
stance does not own the brief (`epic-delivery`) or the dispatch (`guardrails`).

| Stance | Asks | Note |
|---|---|---|
| verifier | `VER` | against the specification |
| validator | `VAL` | prepares the evidence; a person decides |
| adversary | `ROB`, `RSK` | tries to break the work |
| cold reader | `CLR` | has only the page |
| checker | `ADQ` | a fresh agent that did not build or test the work |

### Reading the matrix

One file per activity family, each a table with the columns question, check, technique owner, tool,
moment, decided by, status. Start from the family of the work, then the question; the cross-cutting
file always applies besides it. A check that answers two questions has two rows. A family file names
the owner of each technique and never restates its steps.

- Read `references/software.md` when the work is code, tests, a project or its delivery: it adds
  the test-first, checklist, gate, review-lens and brief rows.
- Read `references/documentation.md` when the work is project or user documentation: it adds the
  cold reader and lightweight gate rows.
- Read `references/devops.md` when the work touches an environment, CI/CD, a stack or operations:
  it adds the repository-check, deploy, backup, release and migration rows.
- Read `references/ui.md` when the work is a user interface: it adds the few UI rows and their gaps.
- Read `references/shaping.md` when the work is an EPIC, a PLAN or its scenarios: it adds the gate,
  interview, attack, sign-off and validation-review rows.
- Read `references/modelling.md` when the work is a domain model, a schema or a rule set: it adds
  the model-validation, schema-gate and engine-checked rule rows.
- Read `references/architecture.md` when the work is system design, an ADR or a diagram: it adds
  the walkthrough, diagram and conformance rows.
- Read `references/generic-writing.md` when the work is a post, an offer, a contract, a sales run
  or a note: it adds the writing, voice, estimate, contract, sales and vault rows.
- Read `references/cross-cutting.md` whenever a family file is read: it adds the checks every
  family shares (agent reports, house rules, archive, the repository's gates), with no six-question
  rule.
- Read `references/inventory.md` when a `CHK-<n>` needs its definition or a check is added: it holds
  each check once with its owner path and moment; ids are stable, a new one takes the next number.

*Decided by* names who judges pass or fail on that row: a stance or a person. Accepting a miss, on
any question, is a person's decision. "The developer" and "the owner" are the person the work is for:
the developer in a delivery, the owner for the owner's own writing, sales and vault. A *technique
owner* in the cross-cutting file may be a repository tool or doc, not a skill.
Status is `exists`, `gap` (no check yet; it names the EPIC expected to fill it, or "none yet") or
`accepted` (a gap the developer chose to leave open, with the reason). Gap targets: `C` is
`activity-test-profiles`, `D` is `generic-task-test-profiles`;
`none yet` means no EPIC claims it.

On a gap, say so, state the criterion anyway, and let a person judge it. Never invent a technique to
fill a row.

### Common mistakes

| Mistake | Why it fails | Do instead |
|---|---|---|
| Criteria written after the work | they describe what was built, not what was needed | state them at step 1 |
| A passing check taken as a pass on the question | CHK-112 passing says `VER` holds, not `VAL` | answer each question on its own row |
| A `VAL` row marked done by an agent | validation ends with a person | prepare the evidence; a person decides |
| Copying a technique's steps into a brief or a family file | two homes drift apart | cite the owning skill |
| Revising the criterion to fit the draft | the test no longer tests | revise the draft |
| Taking a disagreement with a reference as our defect | the reference or the harness can be wrong | reduce it, then settle it by the specification |

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Were success and failure stated before the work? | the criteria are hindsight | restate them, then re-run the checks whose result is now uncertain |
| Has each question of the family a check or a named gap? | a question goes unanswered | add the gap, state the criterion, let a person judge |
| Did every failed criterion go back to the work? | a patch hides the miss | revise the work and re-run the checks whose result is now uncertain |
| Is each `VAL` result and each accepted miss a person's decision? | an agent closed it | hand it to the developer or the owner |

## Boundary & Related Skills

**Owns:** the loop; the definition of a test; the definition of verification and validation; the six
questions; the five stances; the matrix and its inventory (which check answers which question, for
which activity).

**Does NOT own / Delegates:** each technique stays with the skill the matrix names (the cold reader
and `technical-writing`, the clarity gate and `clarity-gate`, Gherkin and `bdd-gherkin`, the Python
testing checklist and `cosmic-python`, the test-first loop and `test-driven-development`,
evidence before a claim and `verification-before-completion`). When and who run a check
stay with the workflow files and `epic-delivery`; the four-eyes rule and subagent dispatch stay with
`guardrails`.

**Related:** `epic-delivery`, `guardrails`, `clarity-gate`, `bdd-gherkin`, `technical-writing`,
`writing-antipatterns`, `rulebook`, `cosmic-python`, `meaningfy-code-review`.
