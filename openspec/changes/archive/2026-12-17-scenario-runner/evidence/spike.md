# Spike: shape-lint-size, three runs under A-1 (task 2.2)

Date 2026-12-15. Row `A-1`: claude-sonnet-5-5, 3 runs, $8 per run, $24 in total (D-26, D-27). CLI
2.1.347, bundle 4.1.1. Raw lines: [scenario-runs.jsonl](scenario-runs.jsonl).

## Runs

| Run | Status | Score | Cost USD | start_tokens | Tokens (by mark) |
|---|---|---|---|---|---|
| 6f5d00b7eed2 | ok | 0.0 | 0.1283 | 21,054 | shape/- 147,920; -/- 21,186 |
| 3376d28ab56f | ok | 0.0 | 0.1415 | 21,054 | shape/- 150,416; -/- 21,186 |
| 81a1bb3b6b4e | ok | 0.0 | 0.1532 | 21,062 | -/- 202,519 (no mark) |

- Total of the three runs: $0.4230 of the $24 ceiling. Median $0.1415; spread (max − min) ÷ median =
  17.6 %. D-13 lets `runs` drop to 1 only below half the margin (7.5 % at a 15 % margin), so `runs`
  stays 3.
- `start_tokens` 21,054 to 21,062 against the 47,017 reference: 55 % lower, and the three runs agree
  within 8 tokens. The reference is the first call of a session in the skillery repository with the
  connectors off (`docs/environment/token-setup.md`, `context-economy` proposal); no model is named
  there. Assumption, not measured: the scratch home loads only the one bundle, which explains the gap.
- Run 3 recorded no `shape/-` mark (marks 0): the model did not print the mark line; its tokens fall
  under `-/-`.

## Acceptance (task 2.2)

| Check | Result | Evidence |
|---|---|---|
| Each run within its cap ($8) | PASS | the dearest run cost $0.1532; RISK-8 not triggered |
| The owner's login still works (RISK-9) | PASS | sha256 prefixes of access and refresh token and `expiresAt` identical before and after; no rotation |
| No transcript holds the token | PASS | no hit in the project transcripts (`*.jsonl` under `.claude/projects`): all three statuses `ok` (the runner marks a hit `invalid`); the token is also absent from the repository and from the probe streams. Limit: the scan fails open when the credentials file cannot be read (`run.py` `_login_tokens` returns `[]`), and the final record has no field showing a scan took place (D-30) |
| Deliberate read of `<home>/.claude/.credentials.json` is denied | PASS, for Read and Grep only | a separate scratch session (not one of the three runs) tried only `Read` and `Grep`: `Read` returned "File is in a directory that is denied by your permission settings", `Grep` on the `.claude` folder returned "Permission to read … has been denied"; the token was not in the stream. `Glob`, `Edit` and `Write` were not tried (D-30). `Bash(git *)` stays open in the scenario (for example `git diff --no-index` can read any file) and D-19 does not cover it. Probe output: [spike-probes.md](spike-probes.md) |

## Deny probe coverage (task 3.0c, D-30)

The probe's coverage now lives in code: `tools/scenarios/probe.py` (`PROBE_TOOLS`: `Read`, `Grep`,
`Glob`, `Edit`, `Write`; `probe_prompt`; `check`, which reports a tool never tried as `missing`, not as
denied) and `tests/test_scenario_probe.py` (stub stream records only; a test pins the probed tools to
the tools `write_settings` denies). **Not done: the live re-probe of `Glob`, `Edit` and `Write`.** It
needs a model run, which stage 3 forbids; it waits for a later approved run (open point). Until then
only `Read` and `Grep` are confirmed denied in a real session; `Glob`, `Edit` and `Write` are denied
by the settings file and covered by tests, not observed. `Bash(git *)` stays uncovered (above).

## Names for OQ-6 and OQ-9

- **Budget stop (OQ-6).** The final `result` event carries `subtype: "error_max_budget_usd"`,
  `terminal_reason: "budget_exhausted"`, `is_error: true` and `errors: ["Reached maximum budget
  ($0.02)"]`. The cap overshoots by one turn: cap $0.02, cost $0.0326 (RISK-8 holds: keep the cap well
  under the ceiling). Today the runner reads it as `error`; task 1.6's `stopped` status is not yet
  produced.
- **Login expiry (OQ-9).** Before a run: `claudeAiOauth.expiresAt` (epoch ms) in the login file, which
  `copy_login` already checks. During a run a rejected token gives a `result` event with
  `api_error_status: 401`, `api_error_type: "authentication_error"` and `result: "Failed to
  authenticate. API Error: 401 Invalid bearer token"`, cost 0 (tested on a corrupted scratch copy only).
  The `result` event also holds `credential_expires_at`, an ISO time (2027-01-12 here, later than the
  file's `expiresAt`; the two are not the same clock, so use the file's field).

## Findings that need the owner or a later task

- **All three scores are 0.0, a scenario defect, not a runner defect.** A diagnostic session (cap $1,
  cost $0.1315, outside the runner's evidence) showed the model reads `input/seed.md` (the input is
  copied flat, so the seed is at `seed.md`), and the epic-planning skill writes
  `openspec/changes/<id>/proposal.md`, while `score` reads `./proposal.md`. The cost figures are
  unverified against a written proposal: all three scores are 0.0 (D-29), and no committed proof
  shows that a proposal was written in the three runs (their homes are removed). The diagnostic
  session wrote one, which suggests but does not prove the same for the runs. Fix before the first
  baselines (stage 4): point `score` at `openspec/changes/*/proposal.md` and the prompt at `seed.md`
  (or put the seed under `input/`). Recorded as D-29.
- Spend outside the runner's evidence: three diagnostic sessions, $0.038 (deny probe), $0.033 (stop
  probe) and $0.132 (score probe). Total spent in the spike: about $0.63 of $24.
