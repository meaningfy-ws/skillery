> Derives from: EPIC `scenario-runner` ([`proposal.md#key-decisions`](proposal.md#key-decisions),
> DEC-1 to DEC-15 and DEC-21 to DEC-29; DEC-16 to DEC-20 below). Acceptance: [`specs/`](specs/).
> Record: [`inputs/qa.md`](inputs/qa.md). X-n: [`cross-cutting-decisions.md`](../archive/2026-12-15-economy-rules/inputs/cross-cutting-decisions.md);
> SY-6: [handbook](../archive/2026-12-15-economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md#skillery-level-requirements).
> ES D-n = `../evidence-scope/design.md#d-n` (deferred, frozen 2026-12-16). RISK-n: [below](#risks--trade-offs).
> Index: D-1 to D-14 the built runner; D-15 to D-31 [delivery decisions](evidence/delivery-decisions.md)
> (`#d-n`); D-32 to D-35 the re-shape of 2026-12-16 (DEC-21); DEC-16 to DEC-20 deviations, below.

## Context

Built (PRs #559, #568, #570, #590): `tools/scenarios/`, `tools/scenario_run.py`, two scenarios.
Spike: `start_tokens` 21,054 against 47,017 (DEC-12). Probe `3994c5f23bb0`: `ok`, $0.27, score 0.0,
one `general-purpose` worker, cause unread. `stopped` is never set (OQ-9). On `develop` since
2026-12-16: `evidence-scope`'s check-scope text (`6c68f77a`), without [ES D-3](../evidence-scope/design.md#d-3)
or [ES D-8](../evidence-scope/design.md#d-8), before any *before* run; its cases calibrated (2 runs,
$0.0061 a run, Haiku, CLI 2.1.348).

## Goals / Non-Goals

**Goals:** stage 4, the no-spend fixes and corrections; stage 5, the first baselines and the rule;
stage 6, the check-scope text measured before and after and settled. **Non-Goals:** the EPIC's no-gos; judges (DEC-9); held-out
scenarios; a lint check (DEC-11); `evaluate-catalogue`'s suites and batches (DEC-22).

## Decisions

- <a id="d-1"></a>**D-1 Layout (DEC-1, 11, 19).** `scenario.yaml`: `id`, `entry`, `covers`, `bundles`,
  `prompt`, `allowed_tools` (`Bash` command-scoped only), `max_turns`, `timeout_s` (1800). `limits.yaml`:
  `roles` (role → full id), `max_sessions`, `max_workers`, `max_review_runs`, nothing else. `score`
  prints `score: <0..1>`, optionally `decisions: <n>`; else `invalid`. `policy.yaml`: `margin: 0.15`,
  `runs: 3`, `score_tolerance: 0`, `max_reruns: 2`.
- <a id="d-2"></a>**D-2 Approvals (DEC-3, 17, 18, 25).** `run --change <id>` reads only
  `openspec/changes/<id>/inputs/approvals.md`, writes only `.../evidence/scenario-runs.jsonl`. Row:
  `| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |`; every `|` line must be one (else
  refused). Refuse on `CI`, no row, a future date, scope or models not listed (`*` fails), runs
  exceeded, spent + estimate > ceiling. Estimate = runs × (baseline median, else `Cap`). Per-run cap
  = min(ceiling − spent, `Cap`), as `--max-budget-usd`.
- <a id="d-3"></a>**D-3 Scratch home (DEC-19).** Sweep leftover `skillery-scenario-*` homes; `mkdtemp`
  outside the repository; copy the login (refused missing or expired, [D-22](evidence/delivery-decisions.md#d-22));
  deny `Read`, `Edit`, `Grep`, `Glob`, `Write` under `//<home>/.claude/**` ([D-19](evidence/delivery-decisions.md#d-19)); install `bundles`; copy `input/` to
  `work/`, commit. Login and home removed in `finally` and at the next start.
- <a id="d-4"></a>**D-4 Session (DEC-2, 14).** `claude -p` with `--model <roles.lead>`, stream-json,
  `--strict-mcp-config`, `--max-turns`, `--allowedTools`, `--max-budget-usd`, under `timeout_s`; read
  by `trigger_run.parse`. Status: `ok`; `error`; `infra` (no result event); `stopped` (D-32);
  `invalid`. An authentication error stops the batch.
- <a id="d-5"></a>**D-5 Record and spend (DEC-15, 17).** One `flock` per evidence file; append-only: a
  `started` line per run, then the final record (scenario, `covers_hash`, versions, models, status,
  score, counts, tokens per mark, `start_tokens`, `cost_usd`, approval, `scanned`). Spent = final costs
  plus the full cap of each `started` line with no final record.
- <a id="d-6"></a>**D-6 Measure (SY-6).** From the digest of `<home>/.claude/projects`: sessions,
  workers, review runs, models per role, tokens per `<phase>/<stage>` mark, `start_tokens`; the token
  scan fails closed; a hit is `invalid`, never uploaded.
- <a id="d-7"></a>**D-7 Hash.** `covers_hash`: sha256 per covered skill or agent folder, plus the
  scenario folder; never `bundles/` (RISK-11).
- <a id="d-8"></a>**D-8 Compare (DEC-5, 20).** Latest `runs` `ok` records of the current hash, in order:
  `STALE`, `INSUFFICIENT`, `NO-BASELINE`, `INCOMPARABLE` (models or CLI), `FAIL score`, `FAIL limit`,
  `FAIL cost` (median > baseline × 1.15, unless `--accept <change>:DEC-n` names the scenario), `PASS`.
  Each line ends `covers: <models>, CLI <v>; not other inputs`. Exit 1 unless `PASS` or `NO-BASELINE`.
- <a id="d-9"></a>**D-9 Accept (INV-3).** `baseline.json` only for `PASS`, `NO-BASELINE`, or `FAIL
  cost` with a valid `--accept`.
- <a id="d-10"></a>**D-10 Affected (DEC-13, INV-4).** A scenario whose D-7 hash differs or has no
  baseline. Advisory, exit 0.
- <a id="d-11"></a>**D-11 Upload (DEC-2, 4, 24).** `tools/scenarios/upload.py` on `tools/langfuse_route.py`:
  one trace per final record; refused without keys or on `invalid`. A copy, never read back.
- <a id="d-12"></a>**D-12 Scenarios (DEC-8, 9).** Contents in `tasks.md` 1.9 to 1.11, 3.7 to 3.10.
- <a id="d-13"></a>**D-13 Gates and runs (DEC-7, X-7, X-12).** A model task starts only on its dated
  row, written by the owner or on the owner's written yes ([D-26](evidence/delivery-decisions.md#d-26)). `runs` drops to 1 only if the spread
  is under half the margin in the spike and the first baselines (spike: 17.6 %, so 3).
- <a id="d-14"></a>**D-14 The rule's home (DEC-13).** `docs/development/README.md` §9: a change that
  `affected` lists carries its verdicts in the PR body, or a recorded skip and why.
- <a id="d-32"></a>**D-32 `stopped` (OQ-9, [D-28](evidence/delivery-decisions.md#d-28)).** A result with `subtype` `error_max_budget_usd`
  is `stopped`: recorded, not scored, not rerun, the batch stops.
- <a id="d-33"></a>**D-33 Diagnosis (stage 5).** `home.py` gains a keep step that runs after the
  login is removed and before the home is: it copies `work/` without `.git` (plus `git log --stat`
  as text) and the transcript folder to `<dir>/<run_id>/`, scans the whole copy for the token, and
  deletes it on a hit. `run --keep <dir>` passes it (outside the repository, else refused); the
  record gains `kept`. Read first: H1 bundle agents not found (worker `general-purpose`); H2 `git
  commit` with no identity; H3 `python -m pytest` denied by `Bash(pytest *)`; H4 an early stop
  (turns, prompt); H5 the `Agent` type not resolved from the scratch bundle. At most two kept runs;
  then fix or cut (RISK-10). A fix is a D-n with a score or home test first.
- <a id="d-34"></a>**D-34 Check-scope cases (DEC-23, 27).** The five cases of [ES D-4](../evidence-scope/design.md#d-4)
  run as [ES D-5](../evidence-scope/design.md#d-5) says (`claude plugin eval`, Haiku for run and judge,
  3 runs, no ablation, empty `CLAUDE_CONFIG_DIR`). Both plugins are built once, in one task, before
  any spend, from one commit X of `develop` after stage 4: *after* = X; *before* = X with
  `git diff 6c68f77a^ X -- <F>` applied in reverse, F the ten `skills/` files `6c68f77a` changed
  (listed in `tasks.md` 6.2). Allowed only when `git log 6c68f77a^..X -- <F>` lists this change's
  commits alone; else no spend, and a D-n names each other commit and closes 6.3 and 6.4 "skipped".
  The CLI version is pinned in `A-3`'s evidence line; a different `claude --version` refuses the
  run. Spent = the sum of `costUsd` + `judgeCostUsd` in `evidence/check-scope.md`, read by the lead
  before each call; one call is one side (15 runs), with `--max-cost-usd` = min(15 × `Cap`, ceiling −
  spent). ES's start check and calibration stay in `../evidence-scope/evidence/cases.md`; upload
  with `tools/outcome_upload.py`, as a copy.
- <a id="d-35"></a>**D-35 Verdicts ([ES D-7](../evidence-scope/design.md#d-7), P-0010).** ES D-7's
  table decides; a row that gives the owner the choice takes its recommended verdict as a D-n whose
  undo is the revert of the removal commit (or "none" for a keep), listed in `handover.md` Open. The
  text is never reworded after an *after* score. Case → file → spec: `tasks.md` 6.6 to 6.9.
- <a id="dec-16"></a>**DEC-16 (deviation, P-0006).** Spec deltas written inline at LARGE, also on
  the 2026-12-16 re-shape (copies of ES's six deltas plus one requirement).
- <a id="dec-17"></a>**DEC-17 (attack 1, 7).** Pessimistic spend, `flock`, fixed paths.
- <a id="dec-18"></a>**DEC-18 (attack 2, 8).** Each row names models, scenarios, a per-run cap.
- <a id="dec-19"></a>**DEC-19 (attack 3).** Login denied to file tools, scoped Bash, sweep, scan.
- <a id="dec-20"></a>**DEC-20 (attack 5).** Only `ok` records of the current hash compared.

## Algorithm / approach

Stage 4, no spend: `stopped`, `--keep`, the check-scope corrections (they edit `epic-delivery`,
which `small-plan-one-task` covers, so they land before any baseline). Stage 5 (`A-2`, `A-4`): one
diagnostic run → fix → one confirming run → `policy.runs` per scenario → `compare` → `accept`.
Stage 6 (`A-3`): two plugins and INV-5's row → *before* → *after* → verdicts → removals (none in a
covered skill). Stages 5 and 6 share only `CHANGELOG.md` (DEC-26); either may go first.

**Example 1, run budget of A-2** (12 runs, $30; the one place these figures live): run 1 the probe
(done); run 2 the diagnosis (run 3 only if run 2 is `infra` or names no cause); next run the
confirmation; then 3 baselines per kept scenario (the spike's 0.0 runs do not count): 9 or 10 runs;
the rest is one pool for `--rerun` of either scenario.

**Example 2, cost.** Baseline $0.80, candidate median $0.98 (+22 %): `FAIL shape-lint-size ... cost
$0.80→$0.98 (+22 %) ... covers: lead=<id>, CLI 2.1.347; not other inputs`, exit 1; with
`--accept skill-types:DEC-4` naming the scenario: `PASS`. (Figures illustrative.)

**Example 3, a check-scope verdict.** C-1 0/3 before, 3/3 after: the `Substituted:` line stays. C-3
3/3 both: D-35 records "remove from the body, keep the reference" as a D-n.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| A cost or token figure in `limits.yaml` or a prompt | Models and structural limits only | DEC-1 |
| Read a figure back from Langfuse | Read the change's files | DEC-2, DEC-24 |
| Score an `infra` or `stopped` run | Rerun `infra` within the row | DEC-20, D-32 |
| Baseline on a 0.0 score | Diagnose with `--keep` first | D-33 |
| Rebuild the five cases as scenarios | Keep them on `claude plugin eval` | DEC-23 |
| A second table in `approvals.md` | Seven-column rows only | D-2, DEC-25 |
| Reword a line after its *after* score | Apply ES D-7 | D-35 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | No model run without a dated row listing its scope and models with room, nor with `CI` set | A-1 dated; a row dated tomorrow | create: `run`; update, replace, delete: a row edited, swapped, removed; bulk: several scenarios; internal: `infra` rerun | `test_scenario_approvals.py`, one property |
| INV-2 | Spend charged to a row, killed runs at their cap, stays under its ceiling | Example 1; a killed run charged $0 | create: `started` and final lines; update, replace: none, the file opens append-only (open-mode test); delete: a line removed; bulk: multi-run call; internal: concurrent call, cap per run | `test_scenario_record.py`, one example per path; `test_scenario_session.py` |
| INV-3 | `baseline.json` changes only by `accept` of an allowed verdict | PASS accepted; accept after `FAIL score` | create, update, replace (DEC naming it), delete (`NO-BASELINE`); bulk: none, `accept` takes one scenario (CLI test); internal: `run`, `compare` never write it | `test_scenario_baseline.py` |
| INV-4 | Affected iff a D-7 hash differs or no baseline | edit in `skills/epic-planning/`; an edit in `bundles/` counted | create, update, replace, delete of a file; bulk: `make bundles`; internal: none, `affected` writes nothing | `test_scenario_affected.py`, one property |
| INV-5 | *Before* and *after* differ only in this change's check-scope files under `skills/` (ES INV-2) | same base, model, CLI; `develop` merged between | create: the two plugins; update: a rebase or CLI update; replace, delete, bulk, internal: none, the plugins are built once | `evidence/check-scope.md` row: base commit, CLI, `diff -rq` |
| INV-6 | A kept folder never holds the login | kept after removal; kept before it, or a `.git` object holding it | create: the keep step; update, replace, delete, bulk: none, one copy per run; internal: a scan hit deletes the copy | `test_scenario_home.py`: one example per path, a planted token in `work/` and in `.git`; `test_scenario_cli.py`: the flag refused inside the repository |

ES INV-1 (`CHK-` ids) is held by `tests/test_check_scope.py` on `develop`.

## Error matrix

| Failure mode | Detected by | Handling | Fallback |
|---|---|---|---|
| No covering row, `CI`, evidence locked | D-2, D-5 | `REFUSED`, exit 2, nothing appended | Owner adds a row |
| Login missing, expired, or auth fails | D-3; `error` | Refuse, or record and stop | Owner logs in |
| Run killed or timed out | no result event | `infra`; cap charged | Rerun within `max_reruns` |
| Budget stop | D-32 | `stopped`; batch stops | Owner raises `Cap` (RISK-8) |
| Score 0.0 on an `ok` run | the record | No baseline; D-33 | Cut the scenario as a D-n (RISK-10) |
| Token in a transcript | D-6 scan | `invalid`; nothing kept or uploaded | Fix; rerun |
| CLI, model or scenario changed | D-8 | `INCOMPARABLE` or `STALE` | Re-baseline under a row |
| A case skill did not load | `skill-fired` fails | Invalid run; each one rerun once from `A-3`'s reserve while it lasts | Reserve spent: the case is "invalid"; D-35 |
| *Before* and *after* differ beyond the change | INV-5 row, before any spend | Rebuild; no run spent | A D-n naming the extra lines |
| CLI changed during stage 6 | `claude --version` against `A-3`'s line | Refuse the run | Rebuild both, rerun *before* from the reserve, or a new row |
| A task waits on an owner answer at stage end | its row or OQ missing | A D-n "skipped, OQ-n open"; the stage closes | The todo carries it |
| Langfuse keys missing or refused | env, HTTP | No upload; the record stands | Upload later |

## Risks / Trade-offs

- **RISK-1 Headless differs from interactive** (high) → spike and D-33 read transcripts.
- **RISK-2 Noise above 15 %** (high) → three-run medians; D-13.
- **RISK-3 Spend outgrows value** (medium) → tiny scenarios, caps, ceilings.
- **RISK-4 Login exposure** (low, high) → DEC-19, INV-6.
- **RISK-5 Overfit to one scenario** (medium) → `covers:` line; OQ-4.
- **RISK-6 CLI or model updates void baselines** (high, low) → `INCOMPARABLE`, re-baseline.
- **RISK-7 No row while the owner is away** (certain, delay) → stage 4 needs none.
- **RISK-8 `--max-budget-usd` overshoots by a turn** (medium) → `Cap` under the ceiling.
- **RISK-9 OAuth refresh rotates the owner's login** (unknown) → checked after each batch.
- **RISK-10 The delivery scenario stays at 0.0** (medium, rework) → one diagnosis, one fix, then cut.
- **RISK-11 Shared skills unhashed** (medium) → accepted.
- **RISK-12 Five cases of three runs show only large effects** (ES RISK-4; medium) → accepted.
- **RISK-13 Haiku is not the checker's model** (ES RISK-5; likely) → accepted, the evidence says so.
- **RISK-14 `--max-cost-usd` may leave out the judge** (likely, cents) → spent counts both; the
  ceiling is over twice the estimate (OQ-11).
- **RISK-15 `Bash(git *)` can copy the login into `work/.git`** (low, high) → the keep step drops
  `.git` and scans the copy; an unkept `work/` is removed with the home.

## Open Questions

- **OQ-3** Langfuse for scenario uploads (DEC-4): keys exist for `evidence-scope` (task 1.4).
- **OQ-4** Held-out scenarios and a judge: a later EPIC.
- **OQ-10** Was the merge of `6c68f77a` intended (DEC-27)? Not blocking: D-34 measures either way.

## Delivery decisions

D-15 to D-31: [evidence/delivery-decisions.md](evidence/delivery-decisions.md).
