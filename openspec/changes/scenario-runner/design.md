> Derives from: EPIC `scenario-runner` ([`proposal.md#key-decisions`](proposal.md#key-decisions),
> DEC-1 to DEC-15; DEC-16 to DEC-20 below). Acceptance: [`spec.md`](specs/skill-scenarios/spec.md).
> Record: [`inputs/qa.md`](inputs/qa.md). X-n: [`cross-cutting-decisions.md`](../archive/2026-12-15-economy-rules/inputs/cross-cutting-decisions.md);
> SY-6: [handbook](../archive/2026-12-15-economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md#skillery-level-requirements);
> `evidence-scope`: [`proposal.md`](../evidence-scope/proposal.md). RISK-n: [below](#risks--trade-offs).

## Context

`tools/trigger_run.py` runs `claude -p` in a scratch home (`run_one` builds the environment, copies
no login) and reads stream-json (`parse`: cost, turns, error). `tools/trigger_upload.py` posts OTel
experiment spans but runs at import. `session_digest.py --root --out --days` (a rolling 24 h per
day) writes `sessions.jsonl` (`main.first_ctx`), `agents.jsonl` (`type`, `model`) and `events.jsonl`
(`mark` with `phase`, `stage`; `llm` with `tin`, `cw`, `cr`, `out`). Claude Code 2.1.347 has
`--max-budget-usd`. No scenario unit cost exists before the spike. GitNexus (64 commits behind,
indicative): `run_one`, `parse`, `post`, `attr` all LOW.

## Goals / Non-Goals

**Goals:** the spec's six requirements in four stages; stages 1 and 3 run no model.
**Non-Goals:** the EPIC's no-gos; rubric judges (DEC-9); held-out scenarios; a lint check (DEC-11).

## Decisions

- <a id="d-1"></a>**D-1 Layout (DEC-1, DEC-11, DEC-19).** `scenario.yaml`: `id`, `entry`, `covers`
  (skills; an agent as `agents/<name>`), `bundles`, `prompt`, `allowed_tools`, `max_turns`,
  `timeout_s` (default 1800). A `Bash` entry must be command-scoped (`Bash(git *)`); bare `Bash`
  fails. `limits.yaml`: `roles` (role → full model id; `lead` = main session, else an agent type),
  `max_sessions`, `max_workers`, `max_review_runs`; any other key fails. `score`: executable, run in
  the work folder, prints `score: <0..1>` and optionally `decisions: <n>`; no line or a non-zero exit
  makes the run `invalid`. `tests/scenarios/policy.yaml`: `margin: 0.15`, `runs: 3`,
  `score_tolerance: 0`, `max_reruns: 2`.
- <a id="d-2"></a>**D-2 Approvals (DEC-3, DEC-17, DEC-18).** `run --change <id>` reads only
  `openspec/changes/<id>/inputs/approvals.md` and writes only `.../evidence/scenario-runs.jsonl`; no
  path option. Row: `| Date | Id | Scope | Models | Runs | Cap USD | Ceiling USD |`; `Scope` lists
  scenario ids (`*` fails), `Models` the ids allowed. Refuse when `CI` is set (an accident guard; no
  workflow calls the runner, a test checks `.github/`), when the row is absent, future-dated, does not
  list the scenario or its models, its `Runs` would be exceeded, or spent + estimate > ceiling.
  Estimate = runs × (baseline median cost, else `Cap`). Spent: D-5. Per run cap =
  min(ceiling − spent, `Cap`), passed as `--max-budget-usd`.
- <a id="d-3"></a>**D-3 Scratch home (DEC-19).** `tools/scenarios/home.py`: first removes any
  `skillery-scenario-*` home left in the temp folder (a killed run); makes a new one with `mkdtemp`
  (refused inside the repository); copies the login, refusing when it is missing (expiry: OQ-6); writes `.claude/settings.json` denying `Read`, `Edit` and `Grep` under `<home>/.claude/`;
  installs `bundles` from the working tree; copies `input/` into `work/` and commits. Removal of the
  login and home runs in `finally` and at the next start.
- <a id="d-4"></a>**D-4 Session (DEC-2, DEC-14).** `trigger_run.py` gains `scratch_env(home)` (what
  `run_one` builds; `run_one` calls it). `tools/scenarios/session.py` runs `claude -p <prompt> --model
  <roles.lead> --output-format stream-json --verbose --strict-mcp-config --max-turns <n>
  --allowedTools <...> --max-budget-usd <cap>` under `timeout_s` and reads it with `parse`. Status:
  `ok`; `error` (result `is_error`); `infra` (no result event: kill, timeout, crash); `stopped`
  (budget reached; its signal is OQ-6, until then such a run is `error`); `invalid` (D-1, D-6). An
  `error` whose result names authentication stops the batch.
- <a id="d-5"></a>**D-5 Record and spend (DEC-15, DEC-17).** `run` holds an exclusive `flock` on the
  evidence file for the whole call (a second call refuses) and appends, append-only: a `started` line
  (`run_id`, scenario, approval, `cap`) before each session, then the final record (`run_id`,
  scenario, `covers_hash`, `bundle_version`, `cli`, `models`, `status`, `score`, `decisions`,
  `sessions`, `workers`, `review_runs`, `tokens`, `marks`, `start_tokens`, `cost_usd`, approval,
  `started`). Spent per approval = the final `cost_usd` of each run, plus the full `cap` of each
  `started` line with no final record (a killed run, charged pessimistically).
- <a id="d-6"></a>**D-6 Measure (SY-6).** `tools/scenarios/measure.py` reads the digest of
  `--root <home>/.claude/projects` (only this run's transcripts, `--days 1`): `sessions`, `workers`,
  `review_runs` (agent type `code-reviewer`, any prefix), `models` (`lead` = main session's most used,
  plus each agent type's), tokens per `<phase>/<stage>` from `llm` events under the latest main-session
  `mark` (`-/-` before any; `marks` = their count), `start_tokens`, cost = stream `total_cost_usd`.
  It scans every transcript for the copied token; a hit makes the run `invalid` and blocks upload.
- <a id="d-7"></a>**D-7 Hash (DEC-15).** `covers_hash`: name → sha256 over sorted relative paths and
  bytes of `skills/<name>/` or `agents/<name>.md`, plus `scenario` over the scenario's own folder.
  Never `bundles/`. Skills a scenario loads but does not list are not hashed (RISK-11).
- <a id="d-8"></a>**D-8 Compare (DEC-5, DEC-20).** Takes the latest `runs` records with status `ok`
  and the current `covers_hash` (D-7). In order: an `ok` record with an older hash among the latest →
  `STALE`; fewer than `runs` → `INSUFFICIENT` (`compare` only reports; `run --rerun` reruns `infra`
  runs up to `max_reruns`, under D-2; `error`, `stopped`, `invalid` are reported, never rerun); no baseline → `NO-BASELINE`; models or `cli` differ → `INCOMPARABLE`;
  median score < baseline − tolerance → `FAIL score`; a limit broken → `FAIL limit <name>`; median
  cost > baseline × (1 + margin) → `FAIL cost`, unless `--accept <change>:DEC-n` names a DEC in that
  change's `proposal.md` or `design.md` (archive included) whose line names the scenario id; else
  `PASS`. Each line ends `covers: <models>, CLI <v>; not other inputs` (`evidence-scope`); it also
  prints the non-`ok` count. Exit 1 unless `PASS` or `NO-BASELINE`.
- <a id="d-9"></a>**D-9 Accept (INV-3).** Writes `baseline.json` (medians, `covers_hash`, models,
  `cli`, `runs`, `accepted`) only for `PASS`, `NO-BASELINE`, or `FAIL cost` with a valid `--accept`.
- <a id="d-10"></a>**D-10 Affected (DEC-13, INV-4).** Lists a scenario whose D-7 hash differs from
  `baseline.json`, or has none. Advisory, exit 0.
- <a id="d-11"></a>**D-11 Upload (DEC-2, DEC-4).** `post` and `attr` move to `tools/langfuse_route.py`;
  `trigger_upload.py` keeps its command line under `main()`. `tools/scenarios/upload.py`: one trace per
  final record, experiment `<scenario> <bundle_version>`, tags `skill:`, `bundle:`, `scenario:`, one
  `phase:` per token key; scores `score`, `cost_usd`; ids from `run_id` (scenario, `started`, index).
  Refuses without keys or on an `invalid` record.
- <a id="d-12"></a>**D-12 Scenarios (DEC-8, DEC-9).** Contents are in `tasks.md` 1.9 to 1.11 and 3.7
  to 3.10, only there. Roles: shaping `lead` Opus; delivery `lead`, `implementer`, `code-reviewer` Sonnet (X-6),
  full ids read from the CLI at task time.
- <a id="d-13"></a>**D-13 Order, gates, spike (DEC-7, X-7).** Stage 2 starts only on row `A-1`, task
  4.2 only on `A-2`. `A-1` absent when stage 1 merges: stage 3 runs first; `A-1` arriving during stage
  3: stage 3 finishes, then stage 2. Stage 3 tests use stub records; task 2.3 adds the spike's real
  record as a fixture. `runs` drops to 1 only if (max − min) ÷ median cost is under half the margin in
  both the spike and the first baselines.
- <a id="d-14"></a>**D-14 The rule's home (DEC-13).** `docs/development/README.md` §9: a change that
  `affected` lists carries the verdicts in the PR body, or a recorded skip and its reason.
- <a id="dec-16"></a>**DEC-16 (deviation, P-0006).** Spec deltas written inline at LARGE: the lead
  runs the opponents separately, one planner context per EPIC.
- <a id="dec-17"></a>**DEC-17 (by recommendation, attack 1, 7).** Pessimistic spend: an intent line
  per run, the cap charged until a final record exists, one runner per evidence file (`flock`), fixed
  paths; rejected: trusting "sequential" and `--approvals <path>`.
- <a id="dec-18"></a>**DEC-18 (by recommendation, attack 2, 8).** Each approval row names its models,
  scenarios and a per-run cap; no `*`; rejected: ceiling only.
- <a id="dec-19"></a>**DEC-19 (by recommendation, attack 3).** The login is denied to the session's
  file tools, Bash is command-scoped, leftovers are swept, transcripts are scanned; rejected: trusting
  `finally`.
- <a id="dec-20"></a>**DEC-20 (by recommendation, attack 5).** Only `ok` records of the current hash
  are compared; infrastructure failures are rerun, not scored; rejected: one bad run failing the gate.

## Algorithm / approach

`run` → lock, sweep, approval (D-2) → per run: `started` line, home, session, score, digest, record →
`compare` → on merge, `accept`. A rerun spends again and counts against the approval.

**Example 1, spike.** `python -m tools.scenario_run run tests/scenarios/meaningfy-building/
epic-planning/shape-lint-size --change scenario-runner --approval A-1 --runs 3` appends three
`started` and three final lines (`status`, `score`, `tokens` {`shape/-`: ...}, `cost_usd` from the run).

**Example 2, cost.** Baseline $0.80, candidate median $0.98 (+22 %), score and limits hold: `FAIL
shape-lint-size score 1.00→1.00 cost $0.80→$0.98 (+22 %) limits ok non-ok 0 covers: lead=<opus id>,
CLI 2.1.347; not other inputs`, exit 1. `--accept skill-types:DEC-4` whose line names
`shape-lint-size`: `PASS`. (Figures illustrative.)

**Example 3, killed run.** Row A-1: cap $1, ceiling $3. Run 1 records $0.70; run 2 is killed with no
record. Spent = 0.70 + 1.00 = $1.70; a third run gets a cap of min(1.30, 1) = $1.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Put a cost or token figure in `limits.yaml` or a prompt | Models and structural limits only | DEC-1 |
| Read tokens from Langfuse | Read the scratch home's transcripts | Spans duplicate or drop (DEC-2) |
| Score an `infra` run as a regression | Rerun it within the approval | A flake is not a skill change (DEC-20) |
| Name `sonnet` in `limits.yaml` | Pin the full id | An alias moves |
| Give a scenario bare `Bash` or commit its home | Command-scoped Bash; commit only records and baselines | The login sits in the home (DEC-19) |
| Call a skill tuned on its one scenario proven | Report the `covers:` line | `evidence-scope` |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | No model run starts without a dated row listing its scenario and models with room for its estimate, nor with `CI` set | Holds: A-1 dated today. Breaks: a row dated tomorrow | create: `run`; update: row edited; replace: row swapped; delete: row removed; bulk: several scenarios; internal: an `infra` rerun | `test_scenario_approvals.py`: one property over tables, dates, scopes, models, `CI` and requests |
| INV-2 | Spend charged to an approval, killed runs at their cap, never exceeds its ceiling | Holds: Example 3. Breaks: a killed run charged $0 | create: `started` line and record; update and replace: none: the file opens append-only, checked by the open-mode test; delete: a line removed; bulk: multi-run call; internal: concurrent call, the cap per run | `test_scenario_record.py`: one example per path (killed: `started` with no record charges the cap; delete: append-only open mode; concurrent: second call refused by the lock); `test_scenario_session.py`: the stub receives min(ceiling − spent, cap) |
| INV-3 | `baseline.json` changes only through `accept` of an allowed verdict | Holds: PASS accepted. Breaks: accept after `FAIL score` | create: first accept; update: after `PASS`; replace: with a DEC naming the scenario; delete: removed (`NO-BASELINE`); bulk: none: `accept` takes one scenario, checked by a CLI test refusing two; internal: `run`, `compare` never write it | `test_scenario_baseline.py`: one example per path; internal: the file is unchanged after `run` and `compare` |
| INV-4 | Affected iff a D-7 hash differs from the baseline or none exists | Holds: edit in `skills/epic-planning/`. Breaks: an edit in `bundles/` counted | create, update, replace (rename), delete of a file; bulk: `make bundles`; internal: none: `affected` writes nothing, checked by the property asserting no file changed | `test_scenario_affected.py`: one property over trees and edits |

## Error matrix

| Failure mode | Detected by | Handling | Fallback |
|---|---|---|---|
| No covering row, `CI` set, evidence locked | D-2, D-5 | `REFUSED <reason>`, exit 2, nothing appended | Owner adds a row; wait for the other call |
| Login missing or expired; auth fails mid-run | D-3; `error` result | Refuse; or record and stop the batch | Owner logs in |
| Run killed, timed out, or crashed | no result event | `infra`; cap charged until recorded | Rerun within `max_reruns` |
| Budget stop overshoots the cap | `cost_usd` > cap | Record; stop the batch; task 2.2 reports it | Owner lowers `Cap` (RISK-8) |
| Session asks, or a tool is denied | denials in the stream, missing files | Score low or `invalid` | Prompt or `allowed_tools` fixed as a D-n |
| `score` crashes; no transcript; token in a transcript | exit, empty digest, D-6 scan | `invalid`; no upload | Fix; rerun under the approval |
| No `mark:` line | `marks` = 0 | Tokens under `-/-`; reported | None needed |
| CLI, model or scenario changed | D-8 | `INCOMPARABLE` or `STALE` | Rerun or re-baseline under a row |
| Langfuse keys missing or refused | env, HTTP | Refuse upload; record stands | Upload later |

## Risks / Trade-offs

- **RISK-1 Headless differs from interactive** (high) → the spike reads three transcripts; R1 prompt.
- **RISK-2 Noise above 15 %** (high) → three-run medians; D-13's twice rule.
- **RISK-3 Spend outgrows value** (medium) → tiny scenarios, caps, ceilings.
- **RISK-4 Login exposure** (low, high) → DEC-19; a test that no transcript or span holds the token.
- **RISK-5 Overfit to one scenario** (medium) → `covers:` line; OQ-4.
- **RISK-6 CLI or model updates void baselines** (high, low) → `INCOMPARABLE`, re-baseline.
- **RISK-7 No approval while the owner is away** (certain, delay) → stages 1 and 3 need none.
- **RISK-8 `--max-budget-usd` overshoots by a turn** (medium, money) → `Cap` well under the ceiling;
  2.2 checks it held.
- **RISK-9 OAuth refresh in the scratch home rotates the owner's login** (unknown, the owner logs in
  again) → the spike checks the owner's login after the runs; on rotation, stop and ask.
- **RISK-10 Stage 3 built on stub records** (medium, rework) → D-13 fixture; delivery cost unknown
  until its probe (4.2), which may cut the scenario.
- **RISK-11 Shared skills unhashed** (medium, a change missed by `affected`) → `covers` lists them
  where the scenario depends on them; accepted.

## Open Questions

- **OQ-1, OQ-2** Amounts, caps and models of rows `A-1`, `A-2` (owner; X-7).
- **OQ-3** Langfuse endpoint and keys, or no upload (owner; DEC-4).
- **OQ-4** Held-out scenarios and a rubric judge: a later EPIC.
- **OQ-5** `evaluate-catalogue`'s PLAN cites the spend requirement (its planner; DEC-10).
- **OQ-6** The stream field of a budget stop and the login's expiry signal: task 2.2 names both and
  records them as a D-n; tasks 1.6 and 1.7 then add the check.

## Delivery decisions

- **D-15** 1.6 built in the stage worktree; tester ran on its commit. Undo: none.
- **D-16** No AGENTS.md task gate: own tests + repo_lint; full: make validate{,-spine}.
- **D-17** 1.8 tests came after run.py (no red run); review checks coverage.
- **D-18** Tester's 9 home_adversarial tests stay red to the fix round.
