# Hand-over: commercial-portfolio, revised 2026-12-22

## Done

- Tasks 1.1 to 3.5 are ticked and on `develop`: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4
  in PR 605, 3.5 in PR 780.
- The remaining PLAN was revised on 2026-12-22 (`inputs/portfolio-review-2026-12-22.md`).

## Open

- **The gate.** Run 1 on the revised PLAN failed (8.2, independent reader); run 2 passed (9.1,
  scored by the planner after 7 more gaps were fixed): `evidence/clarity-gate.md`.
- **Stage 3, tasks 3.6 to 3.12.** Next to build; they need nothing from the owner's package. 3.7 to
  3.10 and 3.12 are new and assumed: drop them if the owner says no.
- **Stage 4, tasks 4.1 to 4.4.** Blocked by 0.2, the Luxembourg SME package, from the owner. It also
  needs the location of document 1; both documents need price, what is included and terms (RISK-9).
  The repository is public: follow the record rule of D-9.
- **Archive.** Only after OT-1 to OT-11 of `tasks.md` are done, or `make lint` fails (RISK-10). The
  owner deferred them on 2026-12-22 and keeps them in this EPIC.
- The scenarios need no sign-off (R-0033): the owner reads them at the acceptance demo. The header
  comment of `tests/features/commercial-portfolio.feature` already allows for this.

## Next

1. The owner's answers to the assumed questions (`inputs/portfolio-review-2026-12-22.md`).
2. One pull request with 3.6 to 3.12; the first run of 3.11 comes before any edit.
3. Stage 4, once 0.2 lands: 4.1 to 4.4 in order; then the docs.
4. Once OT-1 to OT-11 are done: the archive (`spec-stewardship`), which applies the five spec deltas
   and closes issue #603.

## Prompt

Continue the `commercial-portfolio` EPIC with the first run of task 3.11, then 3.6, on a new branch
off `develop`. Read `tasks.md`, this note and `inputs/portfolio-review-2026-12-22.md`
first. Run `make lint` and `make bundles` while editing and `make validate` before every push.
Commits: `type: summary`, Why, What, Trace, no AI attribution.
