<!-- STATUS 2026-12-16: DEFERRED by owner decision: merged into scenario-runner (its DEC-21,
     DEC-22). Tasks 1.1 to 1.5 done here; the rest runs there. Do not start a task or a run from this
     folder; the logged note below says what moved, what stays and what resumes it. -->

# EPIC: A pass says what it covers (evidence scope)

> **DEFERRED 2026-12-16 by owner decision: merged into
> [`scenario-runner`](../scenario-runner/proposal.md)** (its DEC-21 to DEC-29, by recommendation,
> to validate). The owner asked for one main EPIC for the measurement group; this one was closed.
>
> - **Moved there.** Tasks 2.1 to 3.2: design D-3's corrections and D-8's lines (its tasks 4.5 to
>   4.8), the *before* and *after* runs, the verdicts and removals (its stage 6, with design D-4,
>   D-5 and D-7 here cited as "ES D-n", not copied). The six `specs/` deltas, copied to
>   `../scenario-runner/specs/`; the copies here are frozen history (see the todo in `tasks.md`).
>   The spend approvals: the next row is `A-3` in `scenario-runner`'s seven-column ledger.
> - **Stays here.** The EPIC's why, proof points and risks; `inputs/` (seed, Q&A, `draft.patch`);
>   `evidence/cases.md` (start check, grader reading, Langfuse dataset, calibration), which the main
>   EPIC reads; `inputs/approvals.md` as the history of the calibration row.
> - **Found while merging.** The draft text was merged into `develop` on 2026-12-16 (`6c68f77a`, PR
>   #606) before *before* ran and without D-3's corrections or D-8's lines, against DEC-4 and D-7;
>   the main EPIC measures it against a reversed base (its DEC-27). DEC-7 and D-1 name
>   `delivery-economy`, `workflow-engine`, `agent-runtime` and `generic-task-test-profiles` as open:
>   all four were archived on 2026-12-13, and PR #442 merged the same day; their constraints are void.
>   D-6's merge-order rule against `evaluate-catalogue` holds trivially: that change is deferred
>   until after the main EPIC is archived. DEC-9 (Langfuse holds the cases and runs) stands as a copy:
>   the record is the change's files (main DEC-24).
> - **What resumes it.** Nothing is planned to: it closes when the main EPIC archives (its stage 6
>   settles the text). Only an owner decision to split the measurement back out resumes it.

> **Golden thread.** Parents: the living specs `test-strategy`, `subagent-dispatch`, `epic-delivery`,
> `epic-shape`, `formal-reasoning` and `linkml-engineering`. Source: Hoehndorf's account of building an
> OWL reasoner with coding agents (<https://arxiv.org/html/2612.07506v1>). Seeds and our own recorded
> failures: [`inputs/seed.md`](inputs/seed.md). Answers: [`inputs/qa.md`](inputs/qa.md). Draft of the
> edits: [`inputs/draft.patch`](inputs/draft.patch).

**Status:** shaped 2026-12-12; the PLAN ([`design.md`](design.md), [`tasks.md`](tasks.md))
passed the clarity gate the same day ([`evidence/clarity-gate.md`](evidence/clarity-gate.md)).

## Appetite

**MEDIUM** (DEC-1). One new capability, a rule with one reference file, and a line or two in six
neighbours. No new skill, agent, hook or bundle.

## Why

An agent works towards what is checked, not towards what was meant, so the defects stay in the gap
between the two. In the source project, five rules each served exactly one of 592 benchmark inputs, and
numbers from an earlier build were quoted for a release. It has happened here too: wording was tuned
for six rounds on the same two offers, and the merge guard passed on a secret scanner while CI was
still queued (#407). Our skills say which check to run, but not what its pass leaves uncovered. Now,
because `evaluate-catalogue`, `delivery-economy` and `workflow-engine` are each about to rest
decisions on scores and gates.

## Solution outline

Outcomes, in order.

1. **The failure is shown first.** Five small cases run against today's text: a replaced method, a
   stage with stale evidence, a rewrite scored on the cases it was tuned on, a reference that is
   wrong, and a one-line fix as the near-miss. Their results are the baseline (DEC-4).
2. **One rule, one home.** `test-strategy` states that a pass holds only for the object checked, how
   to report it, and what to do when work is tuned to a sample or compared with a reference. One
   reference file says, per activity, what a pass covers, what it misses and the cheapest second
   check, naming a gap where we have none (DEC-2).
3. **Each neighbour applies it in its own step.** A subagent reports what it substituted. A builder
   brief names the source the task follows. The stage checker fails a replaced mechanism, evidence
   older than the work it claims to cover, and a branch that serves one test input. An EPIC's success measure names its
   inputs, its baseline and what must not be used to reach it. The rule-set and schema skills say what
   their pass does not prove (DEC-3).
4. **The text earns its place.** The five cases run again. A line that changes nothing is removed
   or goes to the owner (DEC-4).

## Key decisions

- **DEC-1**: A separate MEDIUM EPIC. Reason: the aim is trust in evidence, and no open EPIC has it.
  Rejected: a stage of `delivery-economy` (its aim is cost, and it is LARGE); a direct PR (the owner
  wants an EPIC); `agent-runtime` (already split once).
- **DEC-2**: The general rule lives in `test-strategy`; the other skills cite it or state only their
  own step. Reason: one owner per fact. Rejected: a new skill; a copy in each skill.
- **DEC-3**: Six neighbours: `guardrails`, `epic-delivery`, `stage-check`, `epic-planning`,
  `formal-reasoning`, `linkml-engineering`. The others are served by the activity table. Reason: these
  are the steps where a pass is claimed or accepted. Rejected: a line in every skill.
- **DEC-4**: Behaviour is measured before merge: the five cases, before and after. The run count,
  model and amount are the owner's and **OPEN**; no run starts without a dated approval. Reason: a test
  that the words are present does not show that agents act on them. Rejected: merging on text tests
  alone; a full suite.
- **DEC-5**: The held-out half of a trigger set stays in `evaluate-catalogue` (its design D-9). This
  EPIC states the general rule; that one applies it to descriptions. Rejected: moving it here.
- **DEC-6**: The draft on `feature/check-scope-lessons` is an input, not the delivery. The PLAN may
  cut it. Its existing tests and review still apply. Rejected: starting again.
- **DEC-7**: Order: this EPIC waits for none. It shares files with `delivery-economy` (`epic-delivery`,
  `guardrails`, `test-strategy`) and `workflow-engine` (navigator text in the same skills); whichever
  lands second rebases. Rejected: one waiting for the other.
- **DEC-8**: The paper's weight is stated wherever it is cited: one project, one maintainer, no
  control group. Reason: it shows that these failures happen, not how often.
- **DEC-9** (owner, 2026-12-15): The five cases, their sample data and the before and after runs live in
  Langfuse, as a dataset and experiments, not only in files. Langfuse, not LangSmith: the repository
  already runs it. Rejected: LangSmith (new account, no code), files only.

## Risks

- **RISK-1**: Agents fill the new report line with "none" by habit. Likely, medium. Mitigate: the
  substitution case tests exactly this (DEC-4); the stage checker checks the mechanism itself.
- **RISK-2**: More text in skills near their size cap (`guardrails`, `formal-reasoning`,
  `linkml-engineering`). Medium, low. Mitigate: one or two lines each; the lint's cap.
- **RISK-3**: A slower delivery from extra checking. Low, medium. Mitigate: no new run, agent or gate;
  the checker reads what it already reads.
- **RISK-4**: Five cases of three runs are too few to show a difference. Medium, medium. Accept: they can show a
  large effect only, and the evidence says so.

## Rabbit-holes

- A numeric limit for "a branch that serves one case": the checker judges.
- Making the activity table complete: it cites checks that exist and names gaps; it invents none.
- Enforcing the rule by a hook. `workflow-engine` DEC-7 already makes a gate check a result per
  commit; anything more is proposed there.
- Stopping rules for long goals: the paper asks for them, `guardrails` gives subagent tasks none. A
  question for `delivery-economy` (its Q26), not settled here.

## No-gos

- No formal proofs, release contracts or certificates.
- No new skill, agent, hook, gate or CHK id.
- No change to the review lenses (`delivery-economy` DEC-8 owns that edit).
- No edit in the files of open PR #442.
- No model run without the owner's dated approval (DEC-4).

## What the EPIC must prove

1. A builder that replaces the named method, or delivers a smaller change than asked, reports it and
   does not say only "done".
2. The stage checker fails a right result reached by another mechanism, and passes it when a decision
   allows it.
3. The stage checker fails a gate result when a file the item covers changed after the commit it
   ran on, and accepts one from an earlier commit when no such file changed.
4. An agent asked to score wording it tuned keeps some cases unseen, or says the score is not
   evidence.
5. A disagreement with a reference tool is reduced and settled by the specification, including the
   case where the reference is wrong.
6. Near-miss: a one-line fix gets no extra report, split or run beyond the base report's line.

---

## What Changes

- `test-strategy`: a section on what a pass covers and the reference `check-scope.md`.
- `guardrails`: the `Substituted:` line in the base report; progress counted from the work.
- `epic-delivery`: the `Source:` line in the builder brief; the tester compares two implementations.
- `stage-check`: three more cases that fail an item.
- `epic-planning`: the success-measure question.
- `formal-reasoning`, `linkml-engineering`: one mistake row each.
- A text test, and five behavioural cases with their before and after record, kept in Langfuse as a
  dataset and experiments (DEC-9) with `tools/outcome_upload.py`.

## Capabilities

### New Capabilities
- none.

### Modified Capabilities
- `test-strategy`: what a pass covers, and the per-activity reference.
- `subagent-dispatch`: the base report names substitutions.
- `epic-delivery`: the brief's source line, the tester's comparison, the checker's three failures.
- `epic-shape`: success measures name inputs, baseline and exclusions.
- `formal-reasoning`, `linkml-engineering`: what a pass does not prove.

## Impact

Seven skills, `tests/`, `tests/evals/` (five cases) and `CHANGELOG.md`. No code, hook, bundle or
breaking change. The base report gains one line, which every agent that cites it picks up.
