# Q&A record: roadmap-status-label

Round 1, 2026-12-15, owner. Each answer took the recommendation.

## Q: How should the roadmap know an EPIC is deferred?
- Asked because: INV-1 forbids a typed status, so the source must already exist.
- Answer: membership of the `deferred-epics` group. No new yaml key.
- → DEC-1

## Q: Should blocked EPICs be fixed too?
- Asked because: `evaluate-catalogue` shows the same wrong label for a different reason.
- Answer: yes. A delivering EPIC whose `starts_after` predecessor is not archived shows `waiting for <id>`.
- → DEC-2

## Q: Keep the stage progress inside the new labels?
- Asked because: the page loses the work done if the label drops the count.
- Answer: keep it: `deferred, stage 1 of 5`; `waiting for scenario-runner, stage 3 of 5`.
  Precedence: archived, deferred, waiting, delivering. The two `startswith("delivering")` checks follow.
- → DEC-3, DEC-4

## Risk question (asked with round 1, answered by the owner's "as you recommend")
- RISK-1: a label that no longer starts with `delivering` breaks the chip state and the Gantt tag.
  Likely, medium. Mitigation: DEC-4 and a test per consumer.
- RISK-2: a deferred EPIC leaves its group and its label flips back to `delivering` unnoticed.
  Unlikely, low. Accepted: the move is the owner's visible edit of `roadmap.yaml`.

## Invariants asked
- A position never reads `delivering` for an EPIC in `deferred-epics`, or one with an unarchived
  `starts_after` predecessor. Holds: `commercial-portfolio` reads `deferred, stage 1 of 5`. Breaks:
  the same EPIC reading `delivering stage 1 of 5`.
