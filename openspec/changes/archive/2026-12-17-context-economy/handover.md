# Hand-over: context-economy, after stage 4

## Done
Stage 4, PR to develop (merged by the merge command after this note): the four probes and the bot's figure (tasks 4.1, 4.2), in `evidence/start-up-probe-2026-12-17.md`; the 13 near-miss probes of delivery decision 7 (commit `f42c88d8`); the bot's row and medians in `docs/environment/token-setup.md`.
Measured: M-1 missed (S-before 30,335, S-after 28,552, −1,783 against −2,000); M-2 missed (B-before 36,206, B-after 36,206, 0 against −6,000; the key had no effect under the probe's flags, cause not found); M-3 n = 0 (provisional; no bot session after 2026-12-17). Five of eight calls spent.
Merged PRs of this EPIC: #676, #677, stage 3's PR; stage 4's is this one.

## Decided since the PLAN
Delivery decision 7: the owner answered the probes question: the 13 near-miss probes were approved and added (`f42c88d8`). Per the error matrix, the missed M-1 and M-2 are recorded as measured, with no extra edit.

The owner accepted the M-1 and M-2 misses as measured, with no further lever. The owner moved the floor-list question out of Open without restoring any cut trigger: none is restored (decisions-log.md, delivery decision 7, keeps the list).

## Open
none

## Next
The close PR carries the acceptance report, the archive and the regenerated pages; on its merge run the close-out (`scripts/closeout.py context-economy`). M-3 stays provisional (n = 0): after 2026-12-18 re-run `python3 -I token_anatomy.py 2026-12-17 rows.json` in the archived change's `evidence/` and record the median and n (follow-up line in `decisions-log.md`).

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Run the close of openspec/changes/context-economy from handover.md: the acceptance report, then on the developer's `accept` the docs, the archive and the close-out.
