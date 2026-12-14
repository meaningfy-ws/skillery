<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: scenario-runner — skill changes are measured, not judged

**Starts after:** `economy-rules` archived

Coordinates with `evidence-scope` (a pass says what it covers), which scenario scores rest on, and
with `context-economy`, whose `token_anatomy.py` measurements are the first baseline. Absorbs the
runner and spend rules of `evaluate-catalogue`, which is re-shaped to start after this EPIC (owner,
slicing Q-4).

Golden-thread parents: the handbook's "Test-driven skill development" and SY-6, SK-11, C6
(`../economy-rules/inputs/seeds/`); `evaluate-catalogue` D-1 to D-13; the Langfuse route of
`orchestrate-external-skills` (`tools/trigger_run.py`).

## Appetite

**LARGE** (provisional). A new test kind, its runner, its baseline store and a merge gate; the first
scenarios for two methodologies.

## Why

No skill or methodology has behavioural evidence: changes are judged by reading. The handbook's
decision of 2026-12-14 is that every skill and bundle change is backed by a mock scenario compared
across versions, and cost is controlled by structure and checked after the fact against measured
baselines. Without the runner, none of the later EPICs can show it saved anything.

## Solution outline

Outcome: a skill change runs its affected scenarios in fresh headless sessions, and its score,
decisions, sessions, tokens and cost are compared with the previous version's baseline.

1. Layout `tests/scenarios/<bundle>/<methodology>/<id>/`: `input/`, `expected.md`, `limits.yaml`
   (model per role, structural limits), `score` (a deterministic check for code, a rubric for prose).
2. A runner that starts the methodology headless with tracing on, each trace tagged with skill,
   bundle version, scenario and phase; tokens per phase recorded (SY-6).
3. Compare and gate: no score drop, limits hold, measured cost within an agreed margin of the
   baseline unless the increase is a recorded decision.
4. First scenarios: shaping (`epic-planning`) and delivery of a SMALL PLAN on a tiny repository.
5. Spend discipline from `evaluate-catalogue`: no model run without a dated approval of its estimate.

## Key decisions

- **DEC-1** Models yes, token budgets no (handbook, 2026-12-14): `limits.yaml` names models and
  structural limits; measured cost is a baseline, never a limit given to a session.
- **DEC-2** The runner reuses the existing Langfuse route rather than a second tracing path.

## Rabbit-holes

- A scenario so large that the evals cost more than the savings they protect: keep them tiny.
- Judge rubrics that drift: a rubric is versioned with its scenario.

## No-gos

- No scenarios for every methodology here; later EPICs add theirs with their changes.
- No token or money limit inside any skill or agent.
- No model run without the owner's dated approval.

## Open for shaping

- Where the scenarios run: locally only, or affected scenarios on each PR (the handbook) against
  `evaluate-catalogue`'s no-go "no eval in CI on push, PR or release".
- Langfuse: the installed plugin's current endpoint, or a self-hosted instance on Meaningfy servers.
- The cost margin (proposal 15 %) and who records an accepted increase.
- The first spend approval: amount, and which model runs the scenarios (Haiku as in
  `evaluate-catalogue`, or the models each role names).
- A spike first: the cost and stability of one headless delivery run.

---

## What Changes

- `tests/scenarios/` (new), a runner under `tools/`, baseline records.
- `evaluate-catalogue` re-shaped onto the runner (its own logged note).

## Capabilities

### New Capabilities

- `skill-scenarios`: mock scenarios, their runner, baselines and the change gate.

### Modified Capabilities

- `catalogue-evaluation` (from `evaluate-catalogue`, if its spend rules move here).

## Impact

Skillery tests and tooling; every later skill change; spend on model runs under approval.
