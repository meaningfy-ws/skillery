# Docs owed: activity-test-profiles

- **Decided:** the developer chose to run a docs stage (2026-12-05).
- **Run:** one `technical-writing` docs-stage pass over `docs/`, `README.md`, `use-cases/` and
  `CONTRIBUTING.md`, with the stale, unproven and unsafe page checks.
- **Changed, in this change's last PR:**
  - `docs/practice/ai-coding/dod-quality-gates.md`: the clarity gate's pass condition names the
    invariants clause of checklist item 10, by link.
  - `docs/development/quality.md`: "design D-12" names its change, so the reference survives the
    archive.
  - `README.md`: Vale added to the executable-check examples.
- **Found current:** no page lists the test-strategy families or the PLAN's sections; every ls-lint
  mention is the project-layout configuration from `harden-checks-and-tests`, not the docs one.
- **Not run:** a cold read (no how-to or tutorial changed); the planted-bad-page run (the docs gate
  did not change).
- **Check:** `make lint` green; `make validate` on the PR's head commit.
