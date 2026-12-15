# Acceptance report: EPIC economy-rules (skillery)

Written from `develop` as of 2026-12-15 (the working branch was fast-forwarded to it). Nothing was committed.

## 1 In short
Skillery's token-economy handbook set out rules that no skill owned, and two things in the catalogue contradicted them: the "adversarial reader" (a fresh subagent that critiques a draft before it leaves the company) waited for the owner to approve its criteria before drafting, and was skipped in unattended (scheduled) runs. The EPIC (a large planned change) gives the rules one home, a machine-checkable catalogue of 51 requirements. It also fixes the reader. For a user of skillery, the agents that draft offers, contracts, LinkedIn posts and scheduled sales follow-ups now draft at once, using the criteria in the owning skill's Review profile. The criteria travel with the draft. Scheduled runs start the reader and never send, or mark the draft *unread* if no reader can start. A new doc explains the whole scheme.

## 2 What was done
- **Stage 1, the catalogue and rules** ([PR 540](https://github.com/meaningfy-ws/skillery/pull/540)). Added `skills/guardrails/assets/requirements.yaml`: 51 entries (ids such as `R1`, `SK-5`) and four skill types, with a data test. In the `guardrails` skill, R1 says a model spend is always escalated and the owner accepts it first. R2 says each stage is checked by an independent verifier. The meta principle (MP-1..MP-4) is stated once. Old "compaction at a stage merge" wording was removed from `guardrails`, `rule-learner` and a feature file.
- **Stage 2, the reader** ([PR 543](https://github.com/meaningfy-ws/skillery/pull/543)). Reworked the reader's reference page and the proposal, contract, sales and LinkedIn homes. Added scenarios for two reader roles in one profile and for "no reader can start". A text test forbids the old "owner confirms first" phrases.
- **Stage 3, the doc and the method** ([PR 548](https://github.com/meaningfy-ws/skillery/pull/548)). Added `docs/development/token-economy.md`, which cites ids and restates no rule. Added development principle 13, "One session, one goal" (six fields), plus two Definition of Done lines, a governance pointer and the roadmap state.

## 3 How it was done
Test-first, in three independent stages, each merged only after `make validate` and `make validate-spine` were green. Stages 1 and 2 had a verifier pass, which found one and two gaps, all fixed (D-14, D-15). Stage 3 had an end-of-epic review (correctness and design): no Critical findings, seven minor ones recorded in [issue 549](https://github.com/meaningfy-ws/skillery/issues/549).

## 4 Decisions to vet
The owner was away during planning, so DEC-3 to DEC-17 in `proposal.md` were taken by recommendation and are not yet validated. The ones that matter:
- **DEC-11, readers in unattended runs.** Each scheduled sales draft now costs one reader run (two at most). Consequence: more tokens. Recommendation: accept; revert only if the cost shows.
- **DEC-10, no criteria confirmation before drafting.** The owner corrects at hand-over instead. Recommendation: accept; it removes a stall.
- **DEC-9, `idle_reset_minutes` stays at 60.** This assumes a subscription cache lifetime, and the assumption is unconfirmed. Recommendation: confirm the subscription.
- **Proposed requirements** (SK-5..SK-8, BU-1..BU-5, marked `proposed`). Later EPICs will cite them. Recommendation: accept the set, and confirm that "recruitment rule set" meant "requirement set".
- **Remaining DEC-3..8, 12..17** (scope, file placement, budget handling, doc form, inline spec deltas). Recommendation: accept as a block; none is hard to undo.
- **`guardrails` is over its size budget.** It is 25,408 bytes against a limit of 24,576, under one recorded exception that cites this EPIC and the `core-lean` follow-up. Recommendation: accept, and shrink it in `core-lean`.
- **Already answered:** a reader subagent is not a model spend (owner, 2026-12-15).

## 5 Demo and assessment
The EPIC changes how drafting agents behave, and it is LARGE, so a demo is mandatory. No `@manual` scenarios exist for the touched features (`tests/manual/` does not exist and none of the touched feature files carry the tag). I did not run a live agent, because that spends model tokens and R1 requires your acceptance first.
- **Run:** the three new test files (catalogue, reader-criteria text, flow-delivery text): 35 passed. I also checked that the catalogue holds 51 entries, of which 9 are `proposed`.
- **Against "Succeeds when":** every id resolves to one entry, R1, R2 and the meta principle have one home, and no profile home asks for confirmation before drafting. These are covered by the passing data and text tests. Green `make validate` and `make validate-spine` on every stage are recorded in the PRs; I did not re-run them. Result: **pass on the automated checks**. The live behaviour is **not demonstrated**.
- **Recommendation:** run one live demo yourself. Ask `proposal-writer` for an offer and check that it drafts without asking about criteria and returns the criteria and reader report. Or waive the demo with a recorded reason.

## 6 Measurements
No measure defined, apart from the `guardrails` size budget (25,408 bytes against 24,576, an excess of 832, under the recorded exception, see section 4).

## 7 Left open
- [Issue 549](https://github.com/meaningfy-ws/skillery/issues/549): seven minor review findings, mostly doc wording. One is a wrong claim that the ownership tripwire guards the new doc. Another is a README line citing an EPIC-internal id instead of R1. It is not yet linked from `design.md`; that happens at close.
- Open owner todos: the proposed requirement set, the subscription assumption, the DEC validation, and the review-cost record.
- Comments in two feature files still cite a retired spec name (a separate direct PR).
- `evidence-scope`, a sibling EPIC, also edits `guardrails`. Whichever lands second must rebase and re-check the budget.
- Still to do at close: docs decision, review-cost record, archive. Wave 2 EPICs (`lint-contract`, `scenario-runner`) start after archive.

## 8 Your answer
Reply **accept economy-rules** or **reject economy-rules: <what is wrong>**.
