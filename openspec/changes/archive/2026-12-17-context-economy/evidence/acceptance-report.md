# Acceptance report: context-economy

## In short

Every call of every session re-sends the text loaded at start-up, so each token there is paid again
and again. This change cut that text in three places: the bot's claude.ai connectors were switched
off, `AGENTS.md` was cut from 9,661 to 5,000 characters or fewer, and every listed skill and agent
description was cut to 250 characters. The cuts were measured with paid one-call probes. A session
that loads the catalogue starts about 1,800 tokens lighter; the bot's connector switch showed no
effect in the probe and is still to be judged on real bot sessions.

## What was done

1. Stage 1 (PR #676): the connectors switched off in the bot's settings (one key, backup kept), noted in `docs/environment/orca-bot.md`.
2. Stage 2 (PR #677): `AGENTS.md` cut to 5,000 characters or fewer; every mandate and link kept.
3. Stage 3 (PR #678): 62 descriptions (44 skills, 18 agents) cut to 250 characters, keeping triggers and the `Not for` clause; generated files regenerated.
4. Stage 4 (PR #681): the four probes, the bot's figure, 13 near-miss trigger probes, the bot's row and medians in `docs/environment/token-setup.md`.

## How it was done

Each lever was a settings line or a wording cut in existing files; no skill, agent or check was
added, removed or renamed. A script checked that names, the file set and the `Not for` clauses equal
the base commit `5d3bd8a1`. The probe ran `claude -p` on Haiku, one first call per variant, loading
the base commit's and the branch's `bundles/` from folders of equal length.

## Decisions to vet

- M-1 and M-2 misses recorded as measured, with no further lever and no cut trigger restored
  (D-8). Consequence: the saving is smaller than planned. The owner has accepted this; vetted.
- D-7: the cut triggers listed in `decisions-log.md` were left cut. Consequence: a cut description may
  fire less (RISK-1). Recommendation: restore any one that a `skillery-feedback` report names. The
  owner restored none.
- RISK-2 to RISK-5 were accepted by recommendation at planning; none occurred.

## Demo and assessment

No demo: the change moves no use case and no behaviour, only start-up text. The probe totals below are
the evidence; the owner accepted the misses as measured.

## Measurements

| Target | Measured | Result |
|---|---|---|
| M-1: S-after at least 2,000 tokens below S-before | 30,335 to 28,552, 1,783 below | Missed by 217; accepted by the owner |
| M-2: B-after at least 6,000 tokens below B-before | 36,206 to 36,206, 0 | Missed; accepted by the owner |
| M-3: median first call of bot sessions from 2026-12-18 | n = 0 (first counting day is 2026-12-18) | Provisional; recorded, not gated |

Source: `evidence/start-up-probe-2026-12-17.md`. M-2's cause is not found: the key had no effect under
the probe's flags, unlike the 2026-12-14 runs (−10,448 and about −6.4k). Five of eight paid calls spent.

## Left open

- M-3: after 2026-12-18 re-run `evidence/token_anatomy.py` and record the median and n (follow-up
  line in `decisions-log.md`). If bot sessions show no saving, the connectors key is not doing its job.
- Installed users see the shorter descriptions only after a release, which the owner approves.
- Not proven: a cut description still fires (no paid trigger eval); L-3's agent half (no Meaningfy
  agent reached the listing in the probe).

## Your answer

The owner's acceptance of the M-1 and M-2 misses is recorded (D-8). Reply `accept context-economy` or
`reject context-economy: <what is wrong>`.
