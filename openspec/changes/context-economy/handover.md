# Hand-over: context-economy, after stage 4

## Done
Stage 4, PR to develop (merged by the merge command after this note): the four probes and the bot's figure (tasks 4.1, 4.2), in `evidence/start-up-probe-2026-12-17.md`; the 13 near-miss probes of delivery decision 7 (commit `f42c88d8`); the bot's row and medians in `docs/environment/token-setup.md`.
Measured: M-1 missed (S-before 30,335, S-after 28,552, −1,783 against −2,000); M-2 missed (B-before 36,206, B-after 36,206, 0 against −6,000; the key had no effect under the probe's flags, cause not found); M-3 n = 0 (provisional; no bot session after 2026-12-17). Five of eight calls spent.
Merged PRs of this EPIC: #676, #677, stage 3's PR; stage 4's is this one.

## Decided since the PLAN
Delivery decision 7: the owner answered the probes question: the 13 near-miss probes were approved and added (`f42c88d8`). Per the error matrix, the missed M-1 and M-2 are recorded as measured, with no extra edit.

## Open
- Owner, floor list (non-blocking): restore any cut trigger the floor list names (delivery decision 7 in `evidence/decisions-log.md`: `epic-delivery`, `vault-capture`, `rule-learner`, `sales-conversations`, `cosmic-python`, and the agent and secondary notes)? Restoring is a direct PR (RISK-1).
- Owner, at the acceptance demo: M-1 and M-2 missed as measured; accept, or decide a further lever.
- M-3: re-run `python3 -I evidence/token_anatomy.py 2026-12-17 rows.json` after 2026-12-18 and record the median and n.

## Next
The close: the acceptance report on M-1 to M-3, then on the owner's `accept` the docs, the archive (`spec-stewardship`) and the close-out.

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Run the close of openspec/changes/context-economy from handover.md: the acceptance report, then on the developer's `accept` the docs, the archive and the close-out.
