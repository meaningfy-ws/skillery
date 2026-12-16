<!-- STATUS 2026-12-16: MAIN EPIC of group A (measurement). Stages 1 to 3 delivered (PRs #559, #568,
     #570, #590); stage 4 started (row A-2, one probe). Re-shaped 2026-12-16 as a logged event
     (DEC-21 to DEC-29): it absorbs what remains of evidence-scope (tasks 4.5 to 4.8, stage 6); evidence-scope,
     evaluate-catalogue and context-economy are DEFERRED. PLAN re-derived and re-gated the same day
     (evidence/clarity-gate.md). Decisions marked "by recommendation" are for the owner to validate
     (inputs/qa.md, OQ-7). Seeds: ../archive/2026-12-15-economy-rules/inputs/. -->

# EPIC: scenario-runner — skill changes are measured, not judged

**Starts after:** `economy-rules` archived (done 2026-12-15)

Coordinates with `lint-contract` (same wave; it edits `tools/repo_lint/`, this EPIC adds
`tools/scenarios/` and no lint check, DEC-11). Since 2026-12-16 it is the one EPIC of group A,
measurement (DEC-21): the remaining work of `evidence-scope` is its tasks 4.5 to 4.8 and stage 6; `context-economy`'s
token anatomy is its reference (DEC-12); `evaluate-catalogue` starts after it is archived (DEC-22).

> **Logged re-shape, 2026-12-16 (owner instruction; DEC-21 to DEC-29 by recommendation, to
> validate; R-0027).** The owner asked for one main EPIC for the four measurement changes, the others
> closed as deferred. This EPIC was chosen as the main one because it owns the runner, the spend
> requirement and the ledger format, and three of its four stages are merged. Its open work is
> re-cut into stages 4 to 6: no-spend fixes and the check-scope corrections; the baselines; the
> check-scope text of `evidence-scope` (already on `develop`) measured before and after and settled.
> It stays LARGE. What did not fit stays, stated, in each deferred folder. Record:
> [`inputs/qa.md`](inputs/qa.md), round 5.

Golden-thread parents: the handbook's "Test-driven skill development", SY-6, SK-11, C6 and LI-10
(`../economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md`); audit finding F-8;
`evaluate-catalogue` design D-1 to D-13 and its approvals log; the Langfuse route of
`orchestrate-external-skills` (`tools/trigger_run.py`, `tools/trigger_upload.py`); the binding
cross-cutting decisions X-1 to X-10 (`../economy-rules/inputs/cross-cutting-decisions.md`), of which
X-4, X-6, X-7 and X-8 apply here. The shaping record is [`inputs/qa.md`](inputs/qa.md).

## Appetite

**LARGE.** A new test kind with its layout, a runner, a baseline store and a compare gate, two
tiny scenarios, the spend rules of another change moved here, and, since 2026-12-16, the
before-and-after measurement of one rule already written (`evidence-scope`). Six stages; three of
them run models and wait for the owner's dated approval (X-7, X-12). Not VERY LARGE: no further
change is absorbed (DEC-22, R-0022).

## Why

No skill or methodology has behavioural evidence: changes are judged by reading. The handbook's
decision of 2026-12-14 is that every skill and bundle change is backed by a mock scenario compared
across versions, with cost controlled by structure and checked after the fact against measured
baselines. Without the runner, none of the later EPICs can show it saved anything.

## Solution outline

Outcome: a skill change runs its affected scenarios in fresh headless sessions, and its score,
decisions, sessions, tokens per phase and cost are compared with the previous version's baseline.

1. **A scenario is a folder** `tests/scenarios/<bundle>/<methodology>/<id>/`: `input/`,
   `expected.md`, `limits.yaml` (model per role, structural limits), `scenario.yaml` (prompt, the
   skills and agents it covers) and `score` (a deterministic script).
2. **A runner** starts the methodology headless in an isolated scratch home, reads the local
   transcripts for tokens per phase, sessions, workers and models (SY-6), and records each run.
3. **A compare gate**: no score drop, limits hold, cost within 15 % of the baseline unless the owner
   recorded the increase; `affected` lists the scenarios a change touches.
4. **Spend discipline**: no model run without a dated owner approval of its estimate; never in CI.
5. **Two tiny first scenarios**: shaping one seed with `epic-planning`, delivering a one-task SMALL
   PLAN with `epic-delivery`. A spike measures cost and stability before any baseline.
6. **One ledger, one record, two run kinds** (DEC-23 to DEC-25): multi-session scenarios run on the
   runner, single-prompt cases on `claude plugin eval`; both under rows of this change's seven-column
   `inputs/approvals.md`; the change's files are the record, Langfuse a copy.
7. **The check-scope text earns its place** (stages 4 and 6, from `evidence-scope`): its corrections, then
   its five cases before and after, then each line kept or removed by the cases' verdicts.

The PLAN is [`design.md`](design.md) and [`tasks.md`](tasks.md); the requirements are in
[`specs/skill-scenarios/spec.md`](specs/skill-scenarios/spec.md).

## Key decisions

- **DEC-1** Models yes, token budgets no (handbook, 2026-12-14; X-6): `limits.yaml` names models and
  structural limits; measured cost is a baseline, never a figure given to a session.
- **DEC-2** One tracing route (slicing; refined by recommendation): the runner reuses
  `trigger_run.py`'s scratch-home isolation and `trigger_upload.py`'s Langfuse OTel experiment route.
  The record is read from the local transcripts, because Langfuse duplicates or drops spans and holds
  no cost (`session_digest.py` header); rejected: Langfuse as the record source, a second route.
- **DEC-3** (by recommendation) Scenarios run locally, under a dated approval, never in CI (X-7);
  the handbook's "affected scenarios on each PR" stays the owner's later decision; rejected: a PR job.
- **DEC-4** (by recommendation) Langfuse upload is optional and goes to whatever `LANGFUSE_BASE_URL`
  names (today the installed plugin's endpoint); self-hosting on Meaningfy servers is the owner's
  later decision (it costs servers); rejected: choosing a host now.
- **DEC-5** (by recommendation) The cost margin is 15 % over the baseline's median, per scenario, as
  the handbook proposes; an accepted increase is a `DEC-` the owner records in the change that causes
  it, cited when the new baseline is accepted; rejected: the lead accepting (spend is the owner's).
- **DEC-6** (by recommendation) Each scenario runs on the models its roles name (X-6), pinned to full
  ids; rejected: Haiku for everything (it would measure another system, `evaluate-catalogue` RISK-2).
- **DEC-7** (by recommendation) A spike is the EPIC's first model run: the shaping scenario three
  times, read for cost, spread and failures; it sets the runs per comparison (1 or 3); rejected:
  baselines first.
- **DEC-8** (by recommendation) The first scenarios are tiny: the shape phase of the `epic-planning`
  Quick Start seed, and one stage of a one-task SMALL PLAN on a tiny repository with no remote, which
  stops at the gated commit and `handover.md` (no PR, no merge); rejected: a full delivery with a PR.
- **DEC-9** (by recommendation) Scores are deterministic scripts in this EPIC; a prose rubric and its
  judge arrive with the first scenario that needs one, versioned with it; rejected: a judge now.
- **DEC-10** (by recommendation) The spend rules land as a requirement of `skill-scenarios`;
  `catalogue-evaluation` gets no delta (it is not a living spec yet), and `evaluate-catalogue`'s
  re-derived PLAN cites this requirement; rejected: a delta on an unarchived change.
- **DEC-11** (by recommendation) A scenario folder is checked well formed by a pytest test, not a
  lint check; LI-10's lint check follows `lint-contract`'s contract in a later EPIC (X-4).
- **DEC-12** (by recommendation) `context-economy`'s token anatomy is the spike's reference (a
  scratch-home start-up above the measured 47,017-token main start-up is a finding), not a scenario
  baseline: its aggregates measure other work; rejected: aggregates as baselines.
- **DEC-13** (by recommendation) The rule "a Skillery skill change runs its affected scenarios, or
  records the skip and why" lives in the Definition of Done of `docs/development/README.md`; no
  stale-baseline check blocks `make validate`; rejected: blocking, which would force spend per PR.
- **DEC-14** (by recommendation) Each run gets a process spend cap no session reads; the amount is
  [`design.md#d-2`](design.md#d-2); rejected: no cap.
- **DEC-15** (by recommendation) Baselines and run records are committed, transcripts never; the
  form is [`design.md#d-5`](design.md#d-5); rejected: a database.

Re-shape of 2026-12-16 (owner instruction "one main EPIC, the others deferred"; each below by
recommendation, to validate):

- **DEC-21** This EPIC is the main one of group A; `evidence-scope`, `evaluate-catalogue` and
  `context-economy` are deferred with a logged note each. Reason: it owns the runner, the spend
  requirement and the ledger format, three stages are merged, the others consume them. Rejected:
  `evidence-scope` as main (a MEDIUM rule EPIC would absorb a LARGE runner); keeping
  `evidence-scope` open beside it (against the instruction, and its text is already on `develop`, so
  what remains is measurement).
- **DEC-22** Absorbed: `evidence-scope`'s tasks 2.1 to 3.2 as tasks 4.5 to 4.8 and stage 6, its six spec deltas (copied,
  DEC-16), its cases and grader reading as they stand; `context-economy`'s 47,017-token first call as
  the reference (DEC-12, read by the spike). Not absorbed, so the EPIC stays LARGE (R-0022):
  `evaluate-catalogue`'s suites, agent cases and batch A, which start after this EPIC is archived;
  `context-economy`'s re-measure, its lever choice and the `omitClaudeMd` verification that
  `agent-contract` skipped (its D-19). Rejected: a later stage for `evaluate-catalogue` (three more
  stages, VERY LARGE).
- **DEC-23** Two run kinds, one route each: a multi-session methodology scenario runs on
  `tools/scenario_run.py`; a single-prompt case with a model grader runs on `claude plugin eval`
  (`tests/evals/README.md`). `tools/trigger_run.py` is no route (superseded 2026-12-14); its functions
  serve the runner. The three uploaders share `tools/langfuse_route.py` and stay. Rejected: rebuilding
  the five cases as scenarios (they need a judge, DEC-9, and a new calibration; R-0021); one
  uploader (no failure recorded).
- **DEC-24** The record of every model run is a file in this change (`evidence/scenario-runs.jsonl`,
  `evidence/check-scope.md`); Langfuse holds a copy. `evidence-scope` DEC-9 (the owner's dataset and
  experiments) stands as a copy; DEC-4's upload stays optional; no verdict, spend sum or approval
  reads Langfuse. Resolves the conflict of `evidence-scope` DEC-9 with DEC-2. Rejected: Langfuse as
  the record (DEC-2's reasons); dropping the owner's dataset.
- **DEC-25** One ledger: this change's `inputs/approvals.md`, seven columns (design D-2), for both
  kinds; a case row lists case ids as its scope. The ledgers of `evidence-scope` and
  `evaluate-catalogue` stay in their folders as history. Rejected: a second table (the runner refuses
  any `|` line that is not a seven-column row).
- **DEC-26** No order between the runner and the check-scope cases: the `covers:` line that
  `evidence-scope` asked for is built (task 3.1) and the cases do not use the runner, so the roadmap
  note "scores rest on `evidence-scope`" no longer holds. One order is real: the corrections edit
  `epic-delivery`, which the delivery scenario covers, so they land (stage 4) before any baseline;
  stages 5 (baselines) and 6 (cases) are then independent.
- **DEC-27** The check-scope text reached `develop` on 2026-12-16 (`6c68f77a`, PR #606) before its
  *before* run and without `evidence-scope` design D-3's corrections or D-8's lines, against its
  DEC-4. Not reverted: *before* is built from `develop` with that commit's `skills/` hunks reversed,
  the corrections come first (stage 4), and a removal is a normal edit (stage 6). Rejected: a revert and
  re-merge (two PRs for the same measurement).
- **DEC-28** The no-go "no change to any skill" yields for tasks 4.5 to 4.8 and stage 6 only: the check-scope lines of
  the seven skills `evidence-scope` named (corrections, D-8's lines, removals). Its no-gos join
  this EPIC's.
- **DEC-29** The delivery scenario is diagnosed before any baseline: a `--keep` option keeps a run's
  work and transcript without the login (design D-33), one diagnostic run, one fix, one confirming
  run, else the scenario is cut (RISK-10). Rejected: baselining on a 0.0 score; reruns without the
  transcript.

## Rabbit-holes

- A scenario so large that the evals cost more than the savings they protect: keep them tiny (DEC-8).
- Making a headless methodology behave exactly as an interactive one: the prompt states the owner is
  away (R1) and the tools allowed; what still differs is the spike's finding, not a redesign.
- Judge rubrics that drift: none in this EPIC (DEC-9).
- A skill tuned on its one scenario: the verdict states what it covers (`check-scope.md`); held-out
  scenarios are a later EPIC's.
- Rewording a check-scope line after its *after* score: that is the tuning the rule warns about;
  the verdict keeps or removes it (design D-35).
- Absorbing more of the group: `evaluate-catalogue` and `context-economy`'s levers wait (DEC-22).

## No-gos

- No scenarios for every methodology; later EPICs add theirs with their changes.
- No token or money limit inside any skill, agent or `limits.yaml`.
- No model run without the owner's dated approval; no run in CI on push, PR or release (X-7).
- No lint check; no change to any skill, agent, mod or workflow file, except the check-scope
  lines of tasks 4.5 to 4.8 and stage 6 (DEC-28).
- No Langfuse hosting decision, no spend amount decided by the planner; no figure read from Langfuse.
- From `evidence-scope`: no formal proofs, release contracts or certificates; no new skill, agent,
  hook, gate or CHK id; no change to the review lenses.
- No suites, agent cases or description batches (`evaluate-catalogue`); no agent's `omitClaudeMd`.

---

## What Changes

- `tests/scenarios/` (new): policy, README, two scenarios with baselines.
- `tools/scenarios/` (new) and `tools/scenario_run.py`; `tools/trigger_run.py` and
  `tools/trigger_upload.py` refactored without behaviour change; `tools/langfuse_route.py` (new).
- `docs/development/README.md` Definition of Done line; `tests/evals/README.md` spend pointer;
  `CHANGELOG.md`.
- Tasks 4.5 to 4.8, stage 6: `stage-check`, `test-strategy` (`check-scope.md`), `epic-delivery` (builder brief),
  `formal-reasoning`; removals in any of the seven check-scope skills; `tests/test_check_scope.py`;
  two agent features.

## Capabilities

### New Capabilities

- `skill-scenarios`: mock scenarios, their runner, baselines, the compare gate, the spend rules, and
  the record kept in the change.

### Modified Capabilities

From `evidence-scope` (DEC-22), each an ADDED requirement: `test-strategy`, `subagent-dispatch`,
`epic-delivery`, `epic-shape`, `formal-reasoning`, `linkml-engineering`. None for
`catalogue-evaluation` (DEC-10).

## Impact

Skillery tests and tooling; every later skill change; seven skills' check-scope lines; spend on model
runs under dated approvals.
