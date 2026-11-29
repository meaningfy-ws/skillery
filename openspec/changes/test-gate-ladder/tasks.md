# PLAN (tasks half): The gate ladder, and test sessions that do not collide

> Derived from EPIC "The gate ladder, and test sessions that do not collide" (`proposal.md`)

Branch: `feat/365-test-gate-ladder`, off `develop`. Before 1.2, rebase on `develop` if
`harden-checks-and-tests` has merged edits to `software.md` (design.md#risks--trade-offs RISK-3).

## 1. Stage 1: one PR

- [x] 1.1 The test first (DEC-6; design.md#d-5). Add the single-home test to
  `tests/test_test_strategy.py`, beside `one_home_errors`. Acceptance: it fails red on `develop`,
  because the three tokens appear in no skill file.
- [x] 1.2 `test-strategy` (DEC-1, DEC-3, DEC-7, DEC-8; design.md#d-1, design.md#d-2,
  design.md#algorithm--approach item 1). Depends on 1.1.
  - `references/software.md`: *The gate ladder* after the matrix, with the four-row table, the
    queue line and the seed facts.
  - `SKILL.md`: the D-2 pointer in *When a check runs*.

  Acceptance:
  - the tokens `--testmon-forceselect` and `TestmonException` pass 1.1's test;
  - the section says nothing of its own about when a check is re-run or skipped; its intro line
    cites *When a check runs* by name;
  - `tests/test_test_strategy.py` stays green.
- [x] 1.3 `project-setup/references/testing-setup.md` (DEC-4, DEC-5; design.md#algorithm--approach
  item 2, design.md#d-4). Independent of 1.2.
  - Rewrite the datastore bullet.
  - Add the container-plugin bullet and the three lane conventions.
  - Trim to fit.

  Acceptance:
  - `COMPOSE_PROJECT_NAME` passes 1.1's test;
  - `make lint` reports no `prose_budget` error for `project-setup` (total ≤ 24,576 bytes);
  - the PR body lists every cut sentence and where its rule still lives.
- [x] 1.4 `epic-delivery/references/stage-loop.md` step 2: the citation (DEC-2; design.md#d-3). Depends on 1.2.
  Acceptance: `git diff --stat` shows one line changed in `epic-delivery`.
- [x] 1.5 `evidence/replay.md` (DEC-6; design.md#algorithm--approach worked example). Depends on
  1.2 and 1.3. It covers rdf-persistence's `AGENTS.md:72-86` gate table and
  `fixtures.py:86-114` through the merged text. Acceptance: every row and the fixture map to a rung
  or bullet, with nothing missing or contradicting, or the gap is listed and fixed.
- [x] 1.6 Close-out. Depends on all.
  - A CHANGELOG `[Unreleased]` line for the installer: the ladder in `test-strategy`, and parallel
    test sessions in `project-setup`.
  - A comment on #363 that its method is in place, drafted in the PR body and posted only with the
    developer's OK.
  - `make skill-inventory`, `make bundles`, `make validate` and `make validate-spine`.

  Acceptance: all are green, and the PR body closes #365 and #364.

No test moves or is deleted. The new test runs in `make validate` (pytest over `tests/`) locally
and in CI.

## Roadmap

- [x] 1.1 → [x] 1.2 · [x] 1.3 → [x] 1.4 · [x] 1.5 → [x] 1.6

## Verification

`make validate` and `make validate-spine` green; `evidence/replay.md` per 1.5's acceptance.

## Close

Accept (SMALL: the demo may be skipped, recorded in `evidence/acceptance.md`), then archive per
`spec-stewardship`.
