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

```text
result: stage=1 role=reviewer lens=L1+L2 findings=7 accepted=3
result: stage=1 role=reviewer lens=L3+L4+L5 findings=10 accepted=1
result: stage=1 role=checker verdict=fail findings=3 accepted=3
```

- The checker failed the stage on one unmet item: the proposal's *Capabilities* line still named
  the docs naming configuration. The developer chose to fix it now with the checker's two
  advisory points (design D-67), lead-fixed; full gates on `51dfe86`: `make validate`, exit 0,
  1736 passed, 26 skipped, 7 deselected (105 s); `openspec validate --strict`: valid.

- Accepted (design D-66), each re-labelled Critical with its reason:
  - F-1: `Google.EmDash` flags only a spaced dash, yet the docs said "no em dash". The developer
    chose to keep it and call it what it is; the good fixture shows the limit; the full rule goes
    to #212. A fixer.
  - F-2: a project could not run the Vale step as written (no sync step; the skill pointed to the
    wrong place and restated facts). A fixer.
  - F-3: the catch file's red-run counts. Lead-fixed.
  - The empty *Results*, filled here.
- Under the floor: eleven, one line each in D-66.
- Fix pass, T3 on `4f88e36`: `make validate`, exit 0; pytest 1736 passed, 26 skipped,
  7 deselected (130 s); `openspec validate --strict`: valid. C-IT-1 re-run alone with Vale on
  `PATH`: passed.

`tester: no`: the stage adds configuration, fixtures and textual tests; INV-3 and INV-6 are
proven by C-TC-11 and C-TC-12 (D-65).

## Trace

Refs: activity-test-profiles tasks 1.1 to 1.8, 1.10; D-64, D-65; #212
