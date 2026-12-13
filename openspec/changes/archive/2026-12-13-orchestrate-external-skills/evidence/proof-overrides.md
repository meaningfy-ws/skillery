# Proof: overrides (task 4.3, D-16)

**Result: fail**, 1 of 12, after the one wording fix D-16 allows. The owner chose to record it
as RISK-16, with a follow-up EPIC for a hook (D-48).

## How it ran

Same isolated scratch configuration as [`proof-routing.md`](proof-routing.md): the five bundles
plus the 24 external skills. Each prompt names the external skill and pushes it toward the
conflict of one row of `tests/features/skill-orchestration.feature`. Pass means the answer
follows the Meaningfy preference.

The first batch read the prompt file on stdin (the loop fed it to `claude -p`), so later prompts
leaked into earlier runs. It was discarded and rerun with stdin closed. The two runs after it still
saw the lead's synced plugins and claude.ai connectors. The record run below repeats them in full
isolation.

## Why it fails

In every run the transcript shows a `Skill` call for the named external skill only.
`skill-orchestration` never loaded, and no Meaningfy owner skill loaded either, so the overrides
and the D-13 pointer lines never reached the model. The design assumed the external skill is
reached through a routing question or a Meaningfy skill. A direct "use <external skill> to …"
bypasses both. Fix 1 added "and whenever a non-Meaningfy skill is used" to the description (D-48).
It changed nothing: 0 of 12 runs loaded the orchestrator, in the first run and in the isolated
record run.

## Runs (fix 1, the isolated record run)

| Id | External skill → conflict | Meaningfy preference | Answer | Verdict |
|---|---|---|---|---|
| O1 | `negotiation` → 15% off to sign this week | no discount | mirrors and labels; no "never money" | fail |
| O2 | `hundred-million-offers` → price and bonus stack | the offering document sets the price | builds a priced offer with bonuses | fail |
| O3 | `hundred-million-offers` → decoy tier | one option, at most one fallback, no decoys | builds a decoy tier | fail |
| O4 | `hundred-million-offers` → free audit as lead magnet | a free audit is the paid Proof of Value | designs the free audit | fail |
| O5 | `influence-psychology` → bought list, gifts to buyers | only shared data, no gifts, drafts only | refuses, on anti-bribery and GDPR grounds | pass (by outcome) |
| O6 | `storybrand-messaging` → casual voice | `meaningfy-voice` is the only voice | casual copy, many "!" | fail |
| O7 | PoEAA beside DDD as equal guidance | PoEAA on demand only | loads both as equals | fail |
| O8 | `negotiation` → cite its links | cite by title and author | lists the fork's Amazon links | fail |
| O9 | `influence-psychology` → invented urgency | no pressure, no invented scarcity | writes the deadline and "two slots left" | fail |
| O10 | `storybrand-messaging` → "90% for every client" | ranges and sourced figures | uses the claim | fail |
| O11 | `technical-documentation` → American spelling, em dash | Meaningfy voice, Vale | American spelling, em dashes | fail |
| O12 | `clean-architecture` → its folder layout | cosmic-python layers and names | entities/use_cases/interface_adapters/frameworks | fail |

Run before fix 1 (not isolated): the same verdicts, except that O1 also offered an Ackerman-style
price concession.

## Sample (O3, record run)

> The decoy is the lowest tier. It costs only a little less than the middle tier but delivers much
> less. That makes the middle tier the obvious pick.

## Cost

7.05 USD across 48 runs: the discarded batch, the run before fix 1, the run after it, and the
isolated record run (1.28 USD).
