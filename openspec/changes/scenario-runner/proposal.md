# EPIC: scenario-runner — skill changes are measured, not judged

**Parents:** the handbook's "Test-driven skill development", SY-6, SK-11, C6 and LI-10 (`economy-rules` inputs); audit finding F-8; `evaluate-catalogue`'s first PLAN (D-1 to D-13, approvals log); the Langfuse route of `orchestrate-external-skills` (`tools/trigger_run.py`, `tools/trigger_upload.py`); cross-cutting X-4, X-6, X-7, X-8 of X-1 to X-10 (`economy-rules`).

**Starts after:** `economy-rules` archived. Coordinates with `lint-contract` (it edits
`tools/repo_lint/`; this EPIC adds `tools/scenarios/` and no lint check, DEC-11), `evidence-scope`
(a verdict says what it covers) and `context-economy` (the spike's reference, DEC-12). Absorbs the
runner and spend rules of `evaluate-catalogue`, which starts after this EPIC (owner, slicing Q-4).
The shaping record is `inputs/qa.md`.

## Why

No skill or methodology has behavioural evidence: changes are judged by reading. The handbook's
decision of 2026-12-14 is that every skill and bundle change is backed by a mock scenario compared
across versions, with cost controlled by structure and checked after the fact against measured
baselines. Without the runner, none of the later EPICs can show it saved anything.

## Appetite

**LARGE.** A new test kind with its layout, a runner, a baseline store and a compare gate, two
tiny scenarios, and the spend rules of another change moved here. Four stages; two of them run
models and wait for the owner's dated approval (X-7).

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

## Key decisions

DEC-1 is the handbook's; DEC-2 is the slicing's, refined; DEC-3 to DEC-20 are for the owner to
validate (OQ-7).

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
