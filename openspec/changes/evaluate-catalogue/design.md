<!-- PLAN (design half). PLAN = this file + tasks.md. Derived 2026-12-05 from the parent design
     (D-1 to D-13) and the tree as it stands. -->

> Derives from: EPIC `evaluate-catalogue` ([`proposal.md`](proposal.md)). Parent:
> [`design.md`](../archive/2026-10-26-restructure-and-evaluate-catalogue/design.md) of the archived
> `restructure-and-evaluate-catalogue` (cited "parent D-n"). Acceptance:
> [`spec.md`](specs/catalogue-evaluation/spec.md). Owner's answers:
> [`inputs/2026-12-05-readiness-qa.md`](inputs/2026-12-05-readiness-qa.md) (DEC-1 to DEC-7).

## Context

The bet holds: no skill or agent has behavioural evidence; `lean-skills` ran no evals (its DEC-1).
Drift since 2026-10-26, checked on 2026-12-05:

| Was | Now |
|---|---|
| `evals/` | `tests/evals/` (f2f78fe): one suite case (`quotation-bind`), two trigger sets |
| D-13 converter | not in `tools/`; an unreviewed draft in `inputs/batch-c-worktree/` |
| `tests/evals/README.md` | the `run_eval.py` route, Sonnet as record model (stale) |
| `plugin-eval.yml` | model `claude-sonnet-5-5`; 6 of 9 bundles; ablation `auto` (not a CLI value) |
| 6 bundles | 9; `proposal-writing`, `estimation` moved to sales |
| Batch A: 21 skills | 26 descriptions over the 600-character advisory |
| Batch B | the size advisory is empty |
| Batch C | dropped by the owner |
| Claude Code 2.1.310 | 2.1.333; `claude plugin eval` adds `--judge-model`, `--concurrency`, `--json`, `--no-publish` |
| Haiku id | unchanged: `claude-haiku-5-5` |

D (`generic-task-test-profiles`) and R2 (`orchestrate-external-skills`) use the README route and
change descriptions; this change starts after both (DEC-1) and re-checks this table (task 0.1).

## Goals / Non-Goals

**Goals:** the spec's five requirements, in the stages of `tasks.md`.

**Non-Goals:** the no-gos; body restructures (DEC-4); devops and legal suites (DEC-5); the
skill-against-rules comparison, a later EPIC (DEC-6).

## Decisions

Carried by citation: parent D-1 (evidence file), D-2 (trigger set, pass rule), D-3 (suites, agent
cases), D-4 (Haiku, no cross-model comparison), D-6 (a batch is one PR), D-7 (revision by posture),
D-11 (one README), D-12 (cap by run count and ceiling), D-13 (trigger sets through
`claude plugin eval`). Done or out: parent D-9, D-10, D-14 to D-20. Replaced: parent D-5, D-8.

- <a id="d-1"></a>**D-1. Paths.** Parent `evals/` reads `tests/evals/`; the spec is updated.
- <a id="d-2"></a>**D-2. The run command.** `<plugin>` is the temporary plugin assembled as
  `tests/evals/README.md` *Outcome suites* says, with the skills of every bundle the tested one
  `requires:` (for a trigger set: D-3's output). Every record run: `claude plugin eval <plugin>
  --trust-plugin --no-publish --model claude-haiku-5-5 --judge-model claude-haiku-5-5 --runs 3
  --ablation none --concurrency 1 --max-cost-usd <remaining approval> --json <scratch>/<batch>-<side>.json`,
  plus `--scaffold` for vault cases (their `scaffold_script`) and `--allow-tools Write Edit Bash`
  for `implementer` cases (flags checked against `--help`, 2.1.333). The full id, so before and
  after cannot drift; `--no-publish`, or the report goes to claude.ai. A baseline uses
  `--ablation with-without`; there the `Skill` grader is only an indicator and the `llm` grader scores.
- <a id="d-3"></a>**D-3. The converter**: the draft adopted as `tools/trigger_cases.py` with
  `tests/test_trigger_cases.py`, test first. A plugin holding only the skill under test, one case per
  query (parent D-13); the `Skill` grader matches `(?:[\w-]+:)?<skill>`, as `quotation-bind` does.
- <a id="d-4"></a>**D-4. One route.** The README's trigger section becomes D-2; the `run_eval.py`
  text moves under a dated "Superseded" paragraph keeping "Isolate the run", so D's and R2's
  records resolve. `plugin-eval.yml` defaults to `claude-haiku-5-5`, offers the six bundles of D-8,
  and ablation `none` or `with-without`.
- <a id="d-5"></a>**D-5. Stages and spend** (DEC-3). Before each stage that runs a model, the lead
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

- <a id="d-6"></a>**D-6. Batch B is dropped** (DEC-4).
- <a id="d-7"></a>**D-7. Batch A's list is read, not kept**: at stage 3, the lint's description
  advisory, longest first, in sub-batches of ≤ 5. A set R2 wrote is reused unchanged.
- <a id="d-8"></a>**D-8. Suite bundles and key skills** (DEC-5), 20 skill cases: core
  `technical-writing`, `writing-antipatterns`, `meaningfy-git-workflow`, `guardrails`; consulting
  `executive-communication`, `semantic-consulting-coach`; sales `proposal-writing`, `estimation`;
  architecture `architecture`, `conceptual-modelling`, `linkml-engineering`,
  `modelling-conventions`; building `epic-planning`, `cosmic-python`, `meaningfy-code-review`,
  `project-setup`; vault `vault-conventions`, `vault-project`, `vault-resume`, `vault-capture`.
  Agent cases: `epic-planner`, `implementer`, `code-reviewer` in building; the `Agent` grader
  matches `meaningfy-building:<agent>`.
- <a id="d-9"></a>**D-9. Half of each trigger set is held out.** A description revised and scored on
  the same 20 queries can fit the queries instead of the need. In file order, every second query of
  each kind is held out (5 should-trigger, 5 near-misses); no schema or converter change, no extra
  run. The drafter gets the other ten and their results, and of the held-out ten only the count of
  misses. "After" still runs all 20. A change ships when the whole-set rule of parent D-2 holds and
  the held-out half is not worse than before; the evidence row's *before* and *after* give both
  halves. A held-out query shown to the drafter is replaced, and "before" is rerun for it, before
  the next score. Source: <https://arxiv.org/html/2612.07506v1> (591 of 592 inputs classified on
  the tuned sample, 97 of 189 on the first unseen set).

## Algorithm / approach

Per batch: the parent's
[*Evaluation batch*](../archive/2026-10-26-restructure-and-evaluate-catalogue/design.md#algorithm--approach)
steps 1 to 6, with D-2's command.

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
| Hand-run "without skill" sessions | `--ablation with-without` | Safeguards stopped hand runs ([test-strategy record](../archive/2026-11-14-test-strategy/design.md#delivery-decisions)) |
| Show the drafter a held-out query | Give the count of misses only ([D-9](#d-9)) | The score then measures the fit, not the description |
| Edit a description another change is rewriting | Wait until that change merges | Two before-values for one skill |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths | Test |
|---|---|---|---|---|
| INV-1 | Before and after share set, model id, CLI version, runs | both 2.1.333; after on a new CLI | evidence row (create, update); others none | stage check reads both `--json` headers |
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
  D-4); a spot-check on another model is a later approval.
- **RISK-3 Noise** (high, low): 3 runs → thresholds and "not worse".
- **RISK-4 Moving catalogue** (medium, medium): start after D and R2 (DEC-1); D-7; matrix row.
- **RISK-5 Breaking neighbours** (low, low): D-4 keeps the heading for D's and R2's records.
- **RISK-6 Credentials** (low, high): local runs use the owner's login; nothing enters the repo.
- **RISK-7 D or R2 slips** (medium, low): this change waits → accepted (DEC-1).

## Open Questions

None (DEC-1 to DEC-7). Follow-up outside this change: the comparison EPIC (DEC-6).

## Delivery decisions

- **DD-1 (owner, 2026-12-05). Stage 0 is split.** The start gate (task 0.1) did not hold: D had 25
  open tasks, in delivery, and R2 had 19. The owner chose to deliver now only the new files that
  collide with neither: the converter (0.2) and the empty approvals file (0.4), as stage 0a. Tasks
  0.1 and 0.3 (the README and `plugin-eval.yml` route, which D and R2 still use) and every stage that
  runs a model wait until D and R2 are delivered (DEC-1 unchanged).
- **DD-2 (lead).** The lead built stage 0a itself: two new files from a reviewed-in-PLAN draft, under
  the size where a builder brief costs more than the work; one review pass covers it (MEDIUM's two
  grouped runs scaled down for a stage with no behaviour change to the catalogue).
- **DD-3 (lead, stage 0a review).** No Critical finding. Fixed although rated Info: L3-2, the
  converter deleted any `out` folder; it now refuses a non-empty folder that is not its own output
  (test added). Under the floor: L2-1 (case sort breaks at 100+ queries; sets have 20), L2-2 (no
  CLI smoke test; stage 1's first run exercises it), L2-3 (whether `claude plugin eval` honours a
  grader's `max: 0`; task 1.2's calibration confirms it on one near-miss), L3-1 (no
  `tools/__init__.py`, as its siblings), L3-3 (skill name not `re.escape`d; names are `[a-z0-9-]`).
