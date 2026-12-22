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

Stage 3 is built. What follows is held on the owner:

1. Stage 4, once task 0.2 lands (the Luxembourg SME package, with the location of document 1, price,
   what is included and terms; RISK-9; the repository is public, so the package stays an input):
   tasks 4.1 to 4.4 in order; then the docs.
2. Once OT-1 to OT-11 of `tasks.md` are done (or `make lint` fails, RISK-10): the archive
   (`spec-stewardship`), which applies the five spec deltas and closes issue #603.

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) with stage 4, task
4.1, once task 0.2 has landed, on `feature/commercial-portfolio`. Read `tasks.md`, this note and
`inputs/portfolio-review-2026-12-22.md` first. Run `make lint` and `make bundles` while editing and
`make validate` before every push. Commits: `type: summary`, Why, What, Trace, no AI attribution.
