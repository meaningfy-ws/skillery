# Hand-over: commercial-portfolio, revised 2026-12-22

## Done

- Tasks 1.1 to 3.5 are ticked and on `develop`: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4
  in PR 605, 3.5 in PR 780.
- The remaining PLAN was revised on 2026-12-22 (`inputs/portfolio-review-2026-12-22.md`).

## Decided since the PLAN

- The owner answered on 2026-12-22 ("Approved as planned; package later"): tasks 3.6 to 3.12 stand as
  planned, the assumed ones included.

## Open

none

## Next

1. One pull request with task 3.11 first, then task 3.6 and the rest to 3.12; the first run of 3.11
   comes before any edit.
2. Stage 4, once task 0.2 lands (the Luxembourg SME package, with the location of document 1, price,
   what is included and terms; RISK-9; the repository is public, so the package stays an input):
   task 4.1 to 4.4 in order; then the docs.
3. Once OT-1 to OT-11 of `tasks.md` are done (or `make lint` fails, RISK-10): the archive
   (`spec-stewardship`), which applies the five spec deltas and closes issue #603.

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) with the first run
of task 3.11, then 3.6, on a new branch off `develop`. Read `tasks.md`, this note and
`inputs/portfolio-review-2026-12-22.md` first. Run `make lint` and `make bundles` while editing and
`make validate` before every push. Commits: `type: summary`, Why, What, Trace, no AI attribution.
