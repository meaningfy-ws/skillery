# Acceptance demo, epic-portfolio-review (task 3.9)

Date: 2026-12-17. Run by the lead in an unattended session. Verdict: partly shown; the owner's round is still to come.

## What was run

- **Facts report `P` on `develop` plus stage 3.** `python skills/epic-portfolio-review/scripts/portfolio_facts.py --repo .` on `460631df`: exit 0, nothing skipped, 857 of 2437 commits carry a trace line, three open changes listed with their position, 37 flags with evidence on every row (PF-2: 2, PF-3: 10, PF-4: 22, PF-8: 3). The report is kept as `evidence/portfolio-report.md`; the output is byte-equal on a second run by the stage 2 tests (D-1).
- **Seed-like rows.** The report shows, each with a `file:line` or commit: a task not ticked while commits touched its files (PF-2, `roadmap-dates`), archived siblings named as if open (PF-3, `commercial-portfolio` and this change), and changes that name each other's scope (PF-4). Those are the kinds the traced session of 2026-12-16 found by hand.

## What was not run

- **The scenarios of `epic-planner.feature` in a real review with the owner's round** (a decision round, notes, records, the advice of a fresh shaping session). It needs the owner in the loop, so it waits for the owner's answer at the close (open todo OQ-1).
- **The score of the traced session by hand on `S/expected.md`** (the *without* baseline) and **the *with* arm**: not run, no approval row (RISK-4, OQ-2).

Task 3.9 is ticked on this record, by recommendation (D-29): the lead's part is done, and the owner's round is the acceptance the close asks for.

## Owner's answer (2026-12-17)

`accept epic-portfolio-review`, the *with* arm not run (OQ-2 closed as "not run"; RISK-4). OQ-1 closed: DEC-1 to DEC-16, INV-1 to INV-5 and the scenarios stand as accepted. OQ-3: the roadmap entry exists. OQ-4: `scenario-runner` is archived and `commercial-portfolio` reads deferred and ungated, as its log says. Verdict: accepted, partly demonstrated (facts report only).
