<!-- STATUS 2026-12-15: SHAPED; PLAN derived and revised after the plan attack (DEC-16 to DEC-20 in
     design.md); not yet gated.
     Shaped with the owner away: every decision below marked "(by recommendation)" is for the owner
     to validate (inputs/qa.md). Seeds: ../economy-rules/inputs/. -->

# EPIC: scenario-runner — skill changes are measured, not judged

**Starts after:** `economy-rules` archived

Coordinates with `lint-contract` (same wave; it edits `tools/repo_lint/`, this EPIC adds
`tools/scenarios/` and no lint check, DEC-11), with `evidence-scope` (gated; a verdict says what it
covers), and with `context-economy`, whose token anatomy is the spike's reference (DEC-12). Absorbs
the runner and spend rules of `evaluate-catalogue`, which starts after this EPIC (owner, slicing Q-4).

Golden-thread parents: the handbook's "Test-driven skill development", SY-6, SK-11, C6 and LI-10
(`../economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md`); audit finding F-8;
`evaluate-catalogue` design D-1 to D-13 and its approvals log; the Langfuse route of
`orchestrate-external-skills` (`tools/trigger_run.py`, `tools/trigger_upload.py`); the binding
cross-cutting decisions X-1 to X-10 (`../economy-rules/inputs/cross-cutting-decisions.md`), of which
X-4, X-6, X-7 and X-8 apply here. The shaping record is [`inputs/qa.md`](inputs/qa.md).

## Appetite

**LARGE.** A new test kind with its layout, a runner, a baseline store and a compare gate, two
tiny scenarios, and the spend rules of another change moved here. Four stages; two of them run
models and wait for the owner's dated approval (X-7).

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

## Rabbit-holes

- A scenario so large that the evals cost more than the savings they protect: keep them tiny (DEC-8).
- Making a headless methodology behave exactly as an interactive one: the prompt states the owner is
  away (R1) and the tools allowed; what still differs is the spike's finding, not a redesign.
- Judge rubrics that drift: none in this EPIC (DEC-9).
- A skill tuned on its one scenario: the verdict states what it covers (`evidence-scope`); held-out
  scenarios are a later EPIC's.

## No-gos

- No scenarios for every methodology; later EPICs add theirs with their changes.
- No token or money limit inside any skill, agent or `limits.yaml`.
- No model run without the owner's dated approval; no run in CI on push, PR or release (X-7).
- No lint check; no change to any skill, agent, mod or workflow file.
- No Langfuse hosting decision, no spend amount decided by the planner.

---

## What Changes

- `tests/scenarios/` (new): policy, README, two scenarios with baselines.
- `tools/scenarios/` (new) and `tools/scenario_run.py`; `tools/trigger_run.py` and
  `tools/trigger_upload.py` refactored without behaviour change; `tools/langfuse_route.py` (new).
- `docs/development/README.md` Definition of Done line; `tests/evals/README.md` spend pointer;
  `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `skill-scenarios`: mock scenarios, their runner, baselines, the compare gate and the spend rules.

### Modified Capabilities

None (DEC-10).

## Impact

Skillery tests and tooling; every later skill change; spend on model runs under dated approvals.
