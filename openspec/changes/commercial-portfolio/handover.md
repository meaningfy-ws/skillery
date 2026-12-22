# Hand-over: commercial-portfolio, revised 2026-12-22

## Done

- Tasks 1.1 to 3.12 are ticked: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4 in PR 605, 3.5 in
  PR 780, 3.6 to 3.12 in PR 861 (the price comes from the package document; D-14 fixed the citation of
  3.11).
- Review of PR 861: no Critical finding; one Major and five Minor rejected under the floor, listed on
  issue 862. Checker: pass.

## Decided since the PLAN

- D-14: the proposal writer cites the package document's source and review date on every draft price
  line, not only in the status note (3.11). The review's Major and Minor findings are under the floor,
  on issue 862.

## Open

none

## Next

Stage 3 is built. The owner, 2026-12-22 (DEC-16): the actual portfolio is not part of the skills; it
is configured on each installation, and no real package is awaited.

1. Stage 4, task 4.5 first (the place of the packages comes from the installation, D-12), then 4.1 to
   4.4 on placeholder packages (D-9). Read first: tasks.md §4, design.md D-9 and D-12.
2. Held on the owner: once OT-1 to OT-11 of `tasks.md` are done (or `make lint` fails, RISK-10): the
   archive (`spec-stewardship`), which applies the five spec deltas and closes issue #603.

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) with stage 4, task
4.5, on `feature/commercial-portfolio`. Read `tasks.md`, this note and
`inputs/portfolio-review-2026-12-22.md` first. Run `make lint` and `make bundles` while editing and
`make validate` before every push. Commits: `type: summary`, Why, What, Trace, no AI attribution.
