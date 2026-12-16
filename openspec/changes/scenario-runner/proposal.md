# EPIC: scenario-runner — skill changes are measured, not judged

**Parents:** the handbook's "Test-driven skill development", SY-6, SK-11, C6 and LI-10 (`economy-rules` inputs); audit finding F-8; `evaluate-catalogue`'s first PLAN (D-1 to D-13, approvals log); the Langfuse route of `orchestrate-external-skills` (`tools/trigger_run.py`, `tools/trigger_upload.py`); cross-cutting X-4, X-6, X-7, X-8 of X-1 to X-10 (`economy-rules`).

**Starts after:** `economy-rules` archived. Coordinates with `lint-contract` (it edits
`tools/repo_lint/`; this EPIC adds `tools/scenarios/` and no lint check, DEC-11). Since 2026-12-16
it is the one EPIC of group A, measurement (DEC-21): the remaining work of `evidence-scope` is its
tasks 4.5 to 4.8 and stage 6; `context-economy`'s token anatomy is its reference (DEC-12);
`evaluate-catalogue` starts after it is archived (DEC-22). The shaping record is `inputs/qa.md`
(round 5 for the re-shape).

## Why

No skill or methodology has behavioural evidence: changes are judged by reading. The handbook's
decision of 2026-12-14 is that every skill and bundle change is backed by a mock scenario compared
across versions, with cost controlled by structure and checked after the fact against measured
baselines. Without the runner, none of the later EPICs can show it saved anything.

## Appetite

**VERY LARGE** (DEC-30). A new test kind with its layout, a runner, a baseline store and a compare
gate, two tiny scenarios, the spend rules of another change moved here, and the before-and-after
measurement of one rule already written (`evidence-scope`). Six stages; three of them run models and
wait for the owner's dated approval (X-7, X-12). No further change is absorbed (DEC-22, R-0022).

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

## Key decisions

DEC-1 is the handbook's; DEC-2 is the slicing's, refined; DEC-3 to DEC-29 are for the owner to
validate (OQ-7); DEC-21 to DEC-29 are the re-shape of 2026-12-16 (owner instruction "one main EPIC,
the others deferred").

- **DEC-1** Models yes, token budgets no (handbook, 2026-12-14; X-6): `limits.yaml` names models and
  structural limits; measured cost is a baseline, never a figure given to a session.
- **DEC-2** One tracing route: the runner reuses `trigger_run.py`'s scratch-home isolation and
  `trigger_upload.py`'s Langfuse OTel experiment route. The record is read from the local
  transcripts, because Langfuse duplicates or drops spans and holds no cost (`session_digest.py`
  header). Not: Langfuse as the record source, a second route.
- **DEC-3** Scenarios run locally, under a dated approval, never in CI (X-7); the handbook's
  "affected scenarios on each PR" stays the owner's later decision. Not: a PR job.
- **DEC-4** Langfuse upload is optional and goes to whatever `LANGFUSE_BASE_URL` names (today the
  installed plugin's endpoint); self-hosting on Meaningfy servers is the owner's later decision (it
  costs servers). Not: choosing a host now.
- **DEC-5** The cost margin is 15 % over the baseline's median, per scenario, as the handbook
  proposes; an accepted increase is a `DEC-` the owner records in the change that causes it, cited
  when the new baseline is accepted. Not: the lead accepting (spend is the owner's).
- **DEC-6** Each scenario runs on the models its roles name (X-6), pinned to full ids. Not: Haiku
  for everything (it would measure another system, `evaluate-catalogue` RISK-2).
- **DEC-7** A spike is the EPIC's first model run: the shaping scenario three times, read for cost,
  spread and failures; it sets the runs per comparison (1 or 3). Not: baselines first.
- **DEC-8** The first scenarios are tiny: the shape phase of the `epic-planning` Quick Start seed,
  and one stage of a one-task SMALL PLAN on a tiny repository with no remote, which stops at the
  gated commit and `handover.md` (no PR, no merge). Not: a full delivery with a PR.
- **DEC-9** Scores are deterministic scripts in this EPIC; a prose rubric and its judge arrive with
  the first scenario that needs one, versioned with it. Not: a judge now.
- **DEC-10** The spend rules land as a requirement of `skill-scenarios`; `catalogue-evaluation` gets
  no delta (it is not a living spec yet), and `evaluate-catalogue`'s re-derived PLAN cites this
  requirement. Not: a delta on an unarchived change.
- **DEC-11** A scenario folder is checked well formed by a pytest test, not a lint check; LI-10's
  lint check follows `lint-contract`'s contract in a later EPIC (X-4).
- **DEC-12** `context-economy`'s token anatomy is the spike's reference (a scratch-home start-up
  above the measured 47,017-token main start-up is a finding), not a scenario baseline: its
  aggregates measure other work. Not: aggregates as baselines.
- **DEC-13** The rule "a Skillery skill change runs its affected scenarios, or records the skip and
  why" lives in the Definition of Done of `docs/development/README.md`; no stale-baseline check
  blocks `make validate`. Not: blocking, which would force spend per PR.
- **DEC-14** Each run gets a process spend cap no session reads; the amount is D-2's. Not: no cap.
- **DEC-15** Baselines and run records are committed, transcripts never; the form is D-5's. Not: a
  database.
- **DEC-16** Spec deltas written inline at LARGE (a P-0006 deviation): the lead runs the opponents
  separately, one planner context per EPIC.
- **DEC-17** Pessimistic spend (plan attack 1, 7): an intent line per run, the cap charged until a
  final record exists, one runner per evidence file (`flock`), fixed paths. Not: trusting
  "sequential" and `--approvals <path>`.
- **DEC-18** Each approval row names its models, scenarios and a per-run cap; no `*` (plan attack 2,
  8). Not: ceiling only.
- **DEC-19** The login is denied to the session's file tools, Bash is command-scoped, leftovers are
  swept, transcripts are scanned (plan attack 3). Not: trusting `finally`.
- **DEC-20** Only `ok` records of the current hash are compared; infrastructure failures are rerun,
  not scored (plan attack 5). Not: one bad run failing the gate.
- **DEC-21** This EPIC is the main one of group A; `evidence-scope`, `evaluate-catalogue` and
  `context-economy` are parked with a log line each. Reason: it owns the runner, the spend
  requirement and the ledger format, three stages are merged, the others consume them. Not:
  `evidence-scope` as main (a MEDIUM rule EPIC would absorb a LARGE runner); keeping
  `evidence-scope` open beside it (against the instruction, and its text is already on `develop`, so
  what remains is measurement).
- **DEC-22** Absorbed: `evidence-scope`'s tasks 2.1 to 3.2 as tasks 4.5 to 4.8 and stage 6, its six spec deltas (copied,
  DEC-16), its cases and grader reading as they stand; `context-economy`'s 47,017-token first call as
  the reference (DEC-12, read by the spike). Not absorbed, so the scope grows no further (R-0022):
  `evaluate-catalogue`'s suites, agent cases and batch A, which start after this EPIC is archived;
  `context-economy`'s re-measure, its lever choice and the `omitClaudeMd` verification that
  `agent-contract` skipped (`agent-contract` D-19). Not: a later stage for `evaluate-catalogue`
  (three more stages, VERY LARGE).
- **DEC-23** Two run kinds, one route each: a multi-session methodology scenario runs on
  `tools/scenario_run.py`; a single-prompt case with a model grader runs on `claude plugin eval`
  (`tests/evals/README.md`). `tools/trigger_run.py` is no route (superseded 2026-12-14); its functions
  serve the runner. The three uploaders share `tools/langfuse_route.py` and stay. Not: rebuilding
  the five cases as scenarios (they need a judge, DEC-9, and a new calibration; R-0021); one
  uploader (no failure recorded).
- **DEC-24** The record of every model run is a file in this change (`evidence/scenario-runs.jsonl`,
  `evidence/check-scope.md`); Langfuse holds a copy. `evidence-scope` DEC-9 (the owner's dataset and
  experiments) stands as a copy; DEC-4's upload stays optional; no verdict, spend sum or approval
  reads Langfuse. Resolves the conflict of `evidence-scope` DEC-9 with DEC-2. Not: Langfuse as
  the record (DEC-2's reasons); dropping the owner's dataset.
- **DEC-25** One ledger: this change's `inputs/approvals.md`, seven columns (D-2), for both
  kinds; a case row lists case ids as its scope. The ledgers of `evidence-scope` and
  `evaluate-catalogue` stay in their folders as history. Not: a second table (the runner refuses
  any `|` line that is not a seven-column row).
- **DEC-26** No order between the runner and the check-scope cases: the `covers:` line that
  `evidence-scope` asked for is built (task 3.1) and the cases do not use the runner, so the roadmap
  note "scores rest on `evidence-scope`" no longer holds. One order is real: the corrections edit
  `epic-delivery`, which the delivery scenario covers, so they land (stage 4) before any baseline;
  stages 5 (baselines) and 6 (cases) are then independent.
- **DEC-27** The check-scope text reached `develop` on 2026-12-16 (`6c68f77a`, PR #606) before its
  *before* run and without `evidence-scope` D-3's corrections or `evidence-scope` D-8's lines, against
  `evidence-scope` DEC-4. Not reverted: *before* is built from `develop` with that commit's `skills/`
  hunks reversed, the corrections come first (stage 4), and a removal is a normal edit (stage 6).
  Not: a revert and
  re-merge (two PRs for the same measurement).
- **DEC-28** The no-go "no change to any skill" yields for tasks 4.5 to 4.8 and stage 6 only: the check-scope lines of
  the seven skills `evidence-scope` named (corrections, `evidence-scope` D-8's lines, removals). Its no-gos join
  this EPIC's.
- **DEC-29** The delivery scenario is diagnosed before any baseline: a `--keep` option keeps a run's
  work and transcript without the login (D-33), one diagnostic run, one fix, one confirming
  run, else the scenario is cut (RISK-10). Not: baselining on a 0.0 score; reruns without the
  transcript.
- **DEC-30** (owner, 2026-12-16) Appetite VERY LARGE: the absorption (DEC-21 to DEC-29, D-32 to
  D-35, tasks 4.5 to 4.8, stage 6) takes the lean PLAN to about 43 KB, over the LARGE budget; the
  scope is unchanged. Not: a deferred lean pass and re-shape.

## Rabbit-holes

- A scenario so large that the evals cost more than the savings they protect: keep them tiny (DEC-8).
- Making a headless methodology behave exactly as an interactive one: the prompt states the owner is
  away (R1) and the tools allowed; what still differs is the spike's finding, not a redesign.
- Judge rubrics that drift: none in this EPIC (DEC-9).
- A skill tuned on its one scenario: the verdict states what it covers (`check-scope.md`); held-out
  scenarios are a later EPIC's.
- Rewording a check-scope line after its *after* score: that is the tuning the rule warns about;
  the verdict keeps or removes it (D-35).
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
