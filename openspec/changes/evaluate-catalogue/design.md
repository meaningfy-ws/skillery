> Derives from: EPIC `evaluate-catalogue` (`proposal.md`). Parent: the design of the archived
> `restructure-and-evaluate-catalogue` (cited "parent D-n"). Acceptance:
> `specs/catalogue-evaluation/spec.md`. Owner's answers: `inputs/2026-12-05-readiness-qa.md`.

## Context

The bet holds: no skill or agent has behavioural evidence; `lean-skills` ran no evals (its DEC-1).
The tree as re-checked on 2026-12-14 against `origin/develop` 146fcf09 (after release 4.0.0):

| Was (2026-10-26) | Now (2026-12-14) |
|---|---|
| `evals/` | `tests/evals/`: suites `meaningfy-consulting/quotation-bind` and `evidence-scope/c-1..c-5` (the `evidence-scope` change's, not ours); nine trigger sets: `cosmic-python`, `executive-communication`, `meaningfy-voice`, `sales-conversations`, `sales-qualification`, `semantic-consulting-coach`, `skill-orchestration`, `technical-writing`, `test-strategy` |
| The converter of `restructure-and-evaluate-catalogue` D-13 | done: `tools/trigger_cases.py` (stage 0a); beside it `tools/trigger_run.py` and `tools/trigger_upload.py`, D's and R2's Langfuse route |
| `tests/evals/README.md` | two trigger routes: `run_eval.py` on Sonnet (stale) and the Langfuse run on the real skills (`orchestrate-external-skills` D-49); outcome suites unchanged |
| `plugin-eval.yml` | unchanged: model `claude-sonnet-5-5`; 6 of 9 bundles; ablation `auto` (not a CLI value) |
| 6 bundles | 9 (adds `meaningfy-devops`, `meaningfy-legal`, `meaningfy-navigator`); 59 skills, 16 agents |
| Batch A: 21 skills | **empty by the length rule.** `agent-runtime` (archived) typed every skill and made the caps blocking (`description_caps`: entry ≤ 320, reference ≤ 200, listed sum ≤ 19,000; the sum is 16,680). The two descriptions over 600 characters are procedures, hidden from the listing |
| Batch B | the size advisory lists bodies (36 over 6,144 bytes), no descriptions; stays dropped (D-6) |
| Batch C | dropped by the owner |
| Claude Code 2.1.310 | 2.1.346; the D-2 flags are as `claude plugin eval --help` shows them: `--judge-model` (default `haiku`, an alias, so D-2 pins it), `--concurrency 1-8`, `--json`, `--no-publish`, `--ablation none|with-without` |
| Haiku id | unchanged: `claude-haiku-5-5` |
| D, R2 | `generic-task-test-profiles` and `orchestrate-external-skills` both archived (2026-12-13); they used the README route and changed descriptions |

Issue #445 (descriptions overflow the listing budget) was fixed by `agent-runtime`'s caps; it is
still open on GitHub for the owner to close. This change adds what the caps lack: whether a trimmed
description still fires (D-7).

## Goals / Non-Goals

**Goals:** the spec's five requirements, in the stages of `tasks.md`.

**Non-Goals:** the no-gos (DEC-4 to DEC-6).

## Decisions

Carried by citation from
`restructure-and-evaluate-catalogue` D-1, D-2, D-3, D-4, D-6, D-7, D-11, D-12 and D-13: the
evidence file; the trigger set and pass rule; suites and agent cases; Haiku with no cross-model
comparison; a batch is one PR; revision by posture; one README; the cap by run count and ceiling;
trigger sets through `claude plugin eval`. Done or out:
`restructure-and-evaluate-catalogue` D-9, D-10 and D-14 to D-20. Replaced: parent D-5 and D-8.

- **D-1. Paths.** Parent `evals/` reads `tests/evals/`; the spec is updated.
- **D-2. The run command.** `<plugin>` is the temporary plugin assembled as
  `tests/evals/README.md` *Outcome suites* says, with the skills of every bundle the tested one
  `requires:` (for a trigger set: D-3's output). Every record run: `claude plugin eval <plugin>
  --trust-plugin --no-publish --model claude-haiku-5-5 --judge-model claude-haiku-5-5 --runs 3
  --ablation none --concurrency 1 --max-cost-usd <remaining approval> --json <scratch>/<batch>-<side>.json`,
  plus `--scaffold` for vault cases (their `scaffold_script`) and `--allow-tools Write Edit Bash`
  for `implementer` cases (flags as `--help` of 2.1.346). The full id, so before and after cannot
  drift; `--no-publish`, or the report goes to claude.ai. A baseline uses
  `--ablation with-without`; there the `Skill` grader is only an indicator and the `llm` grader scores.
- **D-3. The converter**: the draft adopted as `tools/trigger_cases.py` with
  `tests/test_trigger_cases.py`, test first. A plugin holding only the skill under test, one case per
  query (`restructure-and-evaluate-catalogue` D-13); the `Skill` grader matches
  `(?:[\w-]+:)?<skill>`, as `quotation-bind` does. "Alone" means no catalogue skill competes: the
  session still lists the harness's own skills.
- **D-4. One route.** The README's trigger section becomes D-2; the `run_eval.py`
  text moves under a dated "Superseded" paragraph keeping "Isolate the run", so D's and R2's
  records resolve. `plugin-eval.yml` defaults to `claude-haiku-5-5`, offers the six bundles of D-8,
  and ablation `none` or `with-without`. The Langfuse section (`trigger_run.py`, `trigger_upload.py`)
  keeps its heading, because R2's archived record links to its anchor, and opens by saying it is a
  cross-check, not the record route.
- **D-5. Stages and spend** (DEC-3). Before each stage that runs a model, the lead
  presents its estimate (runs × unit cost measured in stage 1, grader runs included) to the owner;
  the stage starts only after the owner's dated row in `inputs/approvals.md`. Nothing carries over;
  every amount is **OPEN** until given.

  | Stage | Runs |
  |---|---|
  | 0 tooling | none |
  | 1 calibration, then route proof (DEC-2) | 2; then 20 × 3 = 60 before (+ 60 after if sharpened) |
  | 2 suites "before" + baseline | (20 skill + 6 agent cases) × 3 = 78; baseline 3 tasks × 2 arms × 3 = 18 |
  | 3 batch A, per sub-batch of ≤ 5 | 5 × 20 × 3 × 2 = 600 + drafts |
  | 4 suites "after" | 78 |

- **D-6. Batch B is dropped** (DEC-4).
- **D-7. Batch A is the skills whose trigger "before" misses.** Each model-invoked
  skill that has a trigger set runs "before" as D-2; those that miss the pass rule are the list,
  longest first, in sub-batches of ≤ 5. Drafts fit the skill's lint cap (entry ≤ 320, reference
  ≤ 200). Skills with no set get one only when the owner approves the extra runs. A set R2 wrote is
  reused unchanged. The two descriptions over 600 characters are procedures and stay out.
- **D-8. Suite bundles and key skills** (DEC-5), 20 skill cases: core
  `technical-writing`, `writing-antipatterns`, `meaningfy-git-workflow`, `guardrails`; consulting
  `executive-communication`, `semantic-consulting-coach`; sales `proposal-writing`, `estimation`;
  architecture `architecture`, `conceptual-modelling`, `linkml-engineering`,
  `modelling-conventions`; building `epic-planning`, `cosmic-python`, `meaningfy-code-review`,
  `project-setup`; vault `vault-conventions`, `vault-project`, `vault-resume`, `vault-capture`.
  Agent cases: `epic-planner`, `implementer`, `code-reviewer` in building; the `Agent` grader
  matches `meaningfy-building:<agent>`.
- **D-9. Half of each trigger set is held out.** A description revised and scored on
  the same 20 queries can fit the queries instead of the need. In file order, every second query of
  each kind is held out (5 should-trigger, 5 near-misses); no schema or converter change, no extra
  run. The drafter gets the other ten and their results, and of the held-out ten only the count of
  misses. "After" still runs all 20. A change ships when the whole-set rule of parent D-2 holds and
  the held-out half is not worse than before; the evidence row's *before* and *after* give both
  halves. A held-out query shown to the drafter is replaced, and "before" is rerun for it, before
  the next score. Source: <https://arxiv.org/html/2612.07506v1> (591 of 592 inputs classified on
  the tuned sample, 97 of 189 on the first unseen set).
- **Held files** (DD-5, `evidence/decisions-log.md`). Not touched until the owning change merges: `meaningfy-code-review`,
  `epic-delivery`, `stage-check`, `test-strategy` (`review-restructure`); `guardrails`,
  `references/testing-setup.md`, `role-inventory.json` and the hook and agent files `role-rules`
  names; `evidence-scope`'s `tests/evals/evidence-scope/`. A clash stops the stage and goes to the
  owner. Suites of stage 2 may name held skills as the skill under test; they edit none.

## Algorithm / approach

Per batch: the parent's *Evaluation batch* steps 1 to 6
(`../archive/2026-10-26-restructure-and-evaluate-catalogue/design.md`), with D-2's command.

*Example 1, stage 1.* `python -m tools.trigger_cases skills/test-strategy
tests/evals/triggers/test-strategy.json <scratch>/p` gives 20 cases; D-2 runs 60; the `--json` file
gives fired counts and cost. A pass → row "kept, no change"; a miss → sharpen, "after", probe pair.

*Example 2, stage 2.* `<plugin>` = core with its suite of 4 cases; D-2 with `--ablation none` runs
4 × 3 = 12. Row in `inputs/evidence/suites.md`: `| technical-writing | reusable | none | core/doc-a-module |
claude-haiku-5-5 | 3 | 2/3 | — | from --json | kept (provisional) |` (case name and score illustrative);
"after" and the final verdict (kept, reverted or handed off) fill in stage 4.

Idempotent: sets and cases are files; a rerun reproduces a score within noise but costs money,
so it counts against the approval.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Use the alias `haiku` | Pin `claude-haiku-5-5` | The alias can move |
| Omit `--no-publish` | Always pass it | Leaving the machine needs the owner's yes |
| Hand-run "without skill" sessions | `--ablation with-without` | Safeguards stopped hand runs (`test-strategy`'s archived record) |
| Show the drafter a held-out query | Give the count of misses only (D-9) | The score then measures the fit, not the description |
| Edit a description another change is rewriting | Wait until that change merges | Two before-values for one skill |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths | Test |
|---|---|---|---|---|
| INV-1 | Before and after share set, model id, CLI version, runs | both 2.1.346; after on a new CLI | evidence row (create, update); others none | stage check reads both `--json` headers |
| INV-2 | Spend per stage ≤ its approval | $0.9 of $1; $1.2 of $1 | evidence rows; `--max-cost-usd` | task 4.3 sums the rows |
| INV-3 | Every model run follows a dated approval | approval 12-08, run 12-09; no row | approvals file (create) | stage check compares dates |
| INV-4 | The converter's plugin holds only the skill under test | one skill; two | `tools/trigger_cases.py` | `tests/test_trigger_cases.py` |
| INV-5 | No description is revised on its held-out queries | the brief lists ten queries; the brief lists twenty | the drafter's brief (create) | stage check reads the brief |

## Error matrix

| Failure mode | Detected by | Handling | Fallback |
|---|---|---|---|
| Ceiling reached mid-stage | exit 2, partial `--json` | Record partial; ask (spec) | Stage stops |
| Overrun past the ceiling | runs in flight | `--concurrency 1` bounds it to one run | The overrun is recorded; the owner decides (INV-2) |
| Skill not visible in the plugin | every positive scores 0 | Stop; compare with `quotation-bind` | Row "invalid", no score |
| CLI or model id differs before/after | `--json` headers | Rerun "before" (INV-1) | New approval if over |
| Run stopped by safeguards | no result | Row "invalid", never a fail | Rewrite the prompt once |
| Required bundle missing | skill not found | Copy its skills in (D-2) | Case "invalid" |
| A neighbour edits a description mid-batch | git diff since "before" | Rerun "before" | Drop the skill from the sub-batch |
| After worse; near-miss fires | scores | Revert or revise (parent D-2) | Revert |
| No approval answer | — | Stage does not start | — |

## Risks / Trade-offs

- **RISK-1 Spend** (medium, low): grader runs were not in the old unit costs → stage 1 calibrates a
  full case; ceiling; concurrency 1. Trade-off: a 600-run sub-batch takes hours; the owner may
  allow `--concurrency 2`.
- **RISK-2 Model fit** (high, medium): sessions run Opus while the record is Haiku → accepted (parent
  D-4); a spot-check on another model is a later approval. Haiku called no `Skill` in 3 of 3
  calibration runs, so the pass rule may fail for most sets.
- **RISK-3 Noise** (high, low): 3 runs → thresholds and "not worse".
- **RISK-4 Moving catalogue** (medium, medium): start after `scenario-runner` (DEC-1); D-7, DD-5;
  matrix row.
- **RISK-5 Breaking neighbours** (low, low): D-4 keeps the heading for D's and R2's records.
- **RISK-6 Credentials** (low, high): local runs use the owner's login; nothing enters the repo.
- **RISK-7 A predecessor slips** (medium, low): this change waits → accepted (DEC-1).

## Open Questions

- **Q-1 (answered by the owner, 2026-12-14): keep batch A as D-7 defines it.** Its size comes
  from stage 1's measured unit cost; each sub-batch still needs its own approval.

Follow-up outside this change: the comparison EPIC (DEC-6).
