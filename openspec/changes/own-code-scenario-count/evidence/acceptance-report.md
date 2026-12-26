# Acceptance report: own-code-scenario-count

## 1. In short

Skillery's feature files under `tests/` hold 623 scenarios, and nobody knew how many of them a test
runner could ever execute. That number decides whether skillery adopts executable BDD (behaviour
scenarios run as tests). This EPIC counted them: every scenario is now sorted once as `code` (a
runner could execute it), `agent` (it describes what an agent or model does) or `manual` (a person
checks it). Result: 126 `code` (92 of them already tied to a test by a `Proved by` comment), 308
`agent`, 189 `manual`. No feature file and no code changed. One question goes to you, with a
recommendation.

## 2. What was done

- Planning: PLAN gated and the closing round answered, [PR 1073](https://github.com/meaningfy-ws/skillery/pull/1073).
- Stage 1, the only build stage: list, sort, tally, second reading and the question,
  [PR 1080](https://github.com/meaningfy-ws/skillery/pull/1080).

## 3. How it was done

A command listed every scenario (one line each) in `evidence/scenarios.tsv`; the rule in
`evidence/feature-sorting.md` was applied scenario by scenario; a second reader who did not see the
classes sorted a sample of 28; the table was tallied by command, so a miscount cannot hide.

## 4. Decisions to vet

- **Scenarios where an agent runs a command and a hook answers count as `agent`** (about 57, a hand
  count). A rule looking only at the outcome would move them to `code`. Recommendation: keep it; a
  runner would have to simulate the agent.
- **The answer to the question below is taken as option B by recommendation**, under your standing
  instruction of 2026-12-25 to trust my recommendations. It is logged as a delivery decision; you can
  overturn it with `reject`.

## 5. Demo and assessment

Run: the commands of `design.md` on base commit `8eaaa586`; the totals were read from
`feature-sorting.md`.

| Criterion | Seen | Verdict |
|---|---|---|
| Every scenario has one class | 623 of 623, none left as `?` | pass |
| Sum of the table equals the count in the files | 126 + 308 + 189 = 623 | pass |
| Second reading at least nine in ten agree | 28 of 28 | pass |
| Files changed under `tests/` | 0 | pass |
| Full local gate on the head | `make validate` green | pass |

## 6. Measurements

63 files, 623 scenarios (the planning figure of 607 is from before `develop` moved; not a failure,
by D-1). `code` 126 (92 proved, 34 not), `agent` 308, `manual` 189. Every target of the success
measure is met.

## 7. Left open

- 34 `code` scenarios have no `Proved by` comment; how many a test covers anyway is not counted.
- If you choose option A, executable scenarios are a new EPIC; none is shaped here.

## 8. Your answer

The question: do the 126 `code` scenarios become executable (`evidence/bdd-question.md`)? A: yes,
shape a new EPIC. B: no, feature files stay specifications. Recommendation: **B** (126 of 623, 92
already proved; a runner would execute at most 34 more).

Reply `accept own-code-scenario-count` or `reject own-code-scenario-count: <what is wrong>`, and say
A if you want the runner EPIC.
