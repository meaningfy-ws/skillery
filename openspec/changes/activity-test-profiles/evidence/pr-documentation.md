## Why

The documentation family of `test-strategy` had four gap rows (`ADQ`, `ROB`, `CLR`, `RSK`). Stage 1
of `activity-test-profiles` fills or accepts each from recorded failures only: a survey found
twelve, among them pages left stale after a rule changed (#261, #383), a docs gate that passed a
broken link (#414), client names on a public page, and the three Vale rules the developer marked
against the house voice. Names #212 (Meaningfy's own Vale rules), which stays open.

## What

- `quality/vale/`: `vale.ini` enables `Google.EmDash`, `Google.Acronyms` and `Google.Passive`
  only, report-only; `external.json` pins the Google package at its release tag `v0.7.2` (MIT).
  No style file is committed. Rows and facts in `quality/README.md`.
- `technical-writing`: `references/docs-checks.md` holds three checks, each tied to its failures:
  the old-wording search (inventory), a planted bad page through the docs gate (verify), and the
  scrub of public pages (publish). The verify phase runs Vale, which never blocks.
- `test-strategy`: `CHK-154` to `CHK-157` close the four rows; `documentation.md` joins
  `CLOSED_FAMILIES`.
- ls-lint on docs: run on `docs/`, 0 findings and no recorded naming failure, so not adopted; its
  two requirements are deleted.
- `docs/development/quality.md`, `CONTRIBUTING.md`, `dependencies.yaml`: Vale named and pinned
  (3.29.0). `CHANGELOG.md`: an *Added* entry.
- Evidence: the survey and decision table, the two tool runs, the catch file, the sign-off.

## How it was tested

- C-TC-9 to C-TC-12 (Python only, run in CI) and C-IT-1 (Vale on `PATH`, skipped in CI): red first
  (7 failed), then green. C-IT-1 shows the bad page flagged once by each enabled rule and the good
  page silent. `documentation.md` in `CLOSED_FAMILIES`: red, then green after the rows.
- Full gates, first run on `13f8376`: `make validate`, exit 0; pytest 1736 passed, 26 skipped,
  7 deselected (153 s). `openspec validate activity-test-profiles --strict`: valid.
- Merge: `--admin` once the full gates are green on the head commit (rule P-0009; design D-64).

## Results

RESULTS_PLACEHOLDER

`tester: no`: the stage adds configuration, fixtures and textual tests; INV-3 and INV-6 are
proven by C-TC-11 and C-TC-12 (D-65).

## Trace

Refs: activity-test-profiles tasks 1.1 to 1.8, 1.10; D-64, D-65; #212
