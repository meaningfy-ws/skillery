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
  within 8 tokens. The reference was measured on another setup; the scratch home loads only the one
  bundle, which explains the gap. Not a defect of the runner.
- Run 3 recorded no `shape/-` mark (marks 0): the model did not print the mark line; its tokens fall
  under `-/-`.

## Acceptance (task 2.2)

| Check | Result | Evidence |
|---|---|---|
| Each run within its cap ($8) | PASS | the dearest run cost $0.1532; RISK-8 not triggered |
| The owner's login still works (RISK-9) | PASS | sha256 prefixes of access and refresh token and `expiresAt` identical before and after; no rotation |
| No transcript holds the token | PASS | all three statuses `ok` (the runner marks a hit `invalid`); the token is also absent from the repository and from the probe streams |
| Deliberate read of `<home>/.claude/.credentials.json` is denied | PASS | a scratch session with the runner's settings: `Read` returned "File is in a directory that is denied by your permission settings", `Grep` on the `.claude` folder returned "Permission to read … has been denied"; the token was not in the stream (D-19 confirmed) |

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
  those of a complete EPIC shaping, so they are usable; the score is not. Fix before the first
  baselines (stage 4): point `score` at `openspec/changes/*/proposal.md` and the prompt at `seed.md`
  (or put the seed under `input/`). Recorded as D-29.
- Spend outside the runner's evidence: three diagnostic sessions, $0.038 (deny probe), $0.033 (stop
  probe) and $0.132 (score probe). Total spent in the spike: about $0.63 of $24.
