# Acceptance: lead-economy

**Offered, not run; the developer's verdict is open.** SMALL, so the demo may be skipped
(`epic-delivery` `references/verification-validation.md`, below LARGE). Under P-0010 the delivery
session asked no question; it offers the demo in its closing report on 2026-12-14. The change is
text and data. What a demo would show:

1. `claude --agent team-lead` starts on Sonnet (the agent declares `model: sonnet`).
2. The navigator offers a compaction past 100 000 tokens at a safe point (it reads
   `compact_offer_tokens` from `session-thresholds.json`).
3. A hand-over note's Prompt begins `Start on sonnet (guardrails §5).`

Verified by agents (not validation): `tests/test_lead_economy_text.py` (4 passed) and `make
validate` on 66423194 (pytest 1937 passed / 0 failed; node 1547 and 745 passed / 0 failed; lint OK).
The effect on cost is measured later (DEC-6, `tasks.md` Close).
