# Acceptance report: time per EPIC, stage and role

An EPIC is one planned piece of work, delivered in numbered stages. This one is `delivery-telemetry`.

## 1. In short

You wanted to shorten EPICs, but nobody could say where a delivered EPIC's time had gone. The session
report counted only command time and question time, and split one EPIC over nine rows. The report now
also writes `time.tsv`, a table with one id per EPIC and a row for each stage and role. Each row gives
the hours the model worked, the hours tools ran, the hours spent waiting for an answer to a question,
and the idle hours before a prompt.

## 2. What was done

- **Plan** ([PR 994](https://github.com/meaningfy-ws/skillery/pull/994), merged): the EPIC, cut to one
  table at your request.
- **Stage 1, the only build stage** ([PR 995](https://github.com/meaningfy-ws/skillery/pull/995),
  merged): the table, four tests, and one line each in the `session-retrospective` skill and the
  changelog.

## 3. How it was done

The report script already read a local extract of this machine's sessions, the "digest", which holds
every duration. The change adds those durations up by EPIC, stage and role. The existing tables are
unchanged, and nothing is read from or sent to Langfuse, the online tracing service.

## 4. Decisions to vet

None. No decision was taken during delivery, and you accepted the plan's decisions and four risks on
2026-12-24.

## 5. Demo and assessment

Run on 2026-12-24 on this branch, whose code is identical to `develop`: a fresh 30-day digest of this
machine (3,964 sessions), then the report. The EPIC examined is `architecture-as-docs`, as planned.

| Success criterion | Seen | Verdict |
|---|---|---|
| The EPIC is under one id | One id, no second spelling; no dated id anywhere in the table | Pass |
| A row per stage and role | 36 rows, covering stages 1 to 7 with the lead, builder, reviewer and checker where each has time, plus shaping and planning | Pass |
| Made from this machine's digest, not edited by hand | Written by the script; a second run gave an identical file | Pass |
| `make validate` passes | Exit 0; 5,618 Python tests passed, none failed | Pass |
| The owner can name the stage and role that took the most time | The table answers it, as shown below; the reading itself is yours to confirm | Ready for you |

The largest rows for `architecture-as-docs`, in hours:

| Stage and role | Model | Tools | Waiting for an answer | Idle |
|---|---|---|---|---|
| Stage 7, lead | 0.65 | 0.07 | 3.82 | 0.00 |
| Stage 2, lead | 0.06 | 0.04 | 3.81 | 0.00 |
| Stage 1, builder | 0.96 | 0.60 | 0.00 | 0.00 |
| Stage 5, builder | 0.33 | 1.14 | 0.00 | 0.00 |
| Stage 4, builder | 0.40 | 0.74 | 0.00 | 0.00 |

So **the lead in stage 7 took the most time (4.54 hours), most of it waiting for an answer**.
Counting work only, it was the builder in stage 1 (1.56 hours). The two similar waits are separate
questions: one of 3.81 hours in stage 2, and several in stage 7, the longest 2.96 hours.

To see it yourself, from the repository root:

```bash
python3 skills/session-retrospective/scripts/session_digest.py --days 30 --out ~/retro/time-demo
python3 skills/session-retrospective/scripts/epic_report.py ~/retro/time-demo
grep architecture-as-docs ~/retro/time-demo/time.tsv
```

## 6. Measurements

| Measure for `architecture-as-docs` | Before | Now |
|---|---|---|
| Rows or ids the EPIC is split over | 9 rows | 1 id in `time.tsv` (`epics.tsv` keeps its 9 rows, as planned) |
| Model time | not reported | 4.10 h |
| Tool time | shell commands only | 4.35 h, all tools |
| Waiting for an answer | reported, split over the rows | 7.95 h |

Over all EPICs, the table was compared with the digest's own durations. The columns differ by 0.58 h
of 361.81 (model), 1.52 h of 443.72 (tools), 0.00 h of 391.58 (waiting) and 0.14 h of 74.31 (idle).
That is within the rounding of 3,732 rows to two decimals (at most 18.66 h per column).

## 7. Left open

- **Limits you accepted.** Calls that overlap are each counted, so hours can exceed the clock. A wait
  on a permission prompt counts as tool time. Only this machine's sessions are seen. Time between
  sessions is not counted.
- **Guessed rows.** Sessions without a stage marker appear as `guessed:` with no stage: 0.86 of the
  16.40 hours of `architecture-as-docs`.
- **Digest warning.** The digest script did not recognise 8.7% of transcript lines and warns above 1%.
  By the skill's own rule, the figures are therefore lower bounds. This EPIC did not change that script.
- **A failing check outside this EPIC.** `make validate-spine`, the check of all specifications, fails
  on one long requirement in the `product-discovery` specification, which is also on `develop`. This
  EPIC's own change passes it. It needs a separate fix.

## 8. Your answer

Reply `accept delivery-telemetry` or `reject delivery-telemetry: <what is wrong>`.
