# Clarity gate: living-specification

run 1, 2026-12-20, 8.9/10, pass (gate-runner, independent reader; accepted at 8.8, R-0005)
run 2, 2026-12-20, 9.1/10, pass (planner, inline, the run 1 gaps only)

After run 2, 2026-12-20: `design.md` Invariants (INV-1) and `tasks.md` task 1.5 and Roadmap changed for cross-check findings F7 and F11c (`evidence/decisions-log.md`); no new gate run was made.

run 3, 2026-12-20, 8.85/10, fail (gate-runner, independent reader on the final text; 6 gaps and 1 minor)
run 3 re-score, 2026-12-20, 9.0/10, pass (planner, inline, after the fixes below): actionability 9, specificity 9, consistency 9, structure 9, disambiguation 9, reference clarity 9

run 4, 2026-12-20, 8.9/10, fail (independent reader; 1 blocking gap, 6 minor)
run 4 re-score, 2026-12-20, 9.0/10, pass (planner, inline, after the fixes below): actionability 9, specificity 9, consistency 9, structure 9, disambiguation 9, reference clarity 9

## Run 4 gaps and their handling

- Blocking, the trial run had no `@manual` feature: fixed. Draft `features/living-specification.feature` (two `@manual` scenarios), copied to `tests/manual/` by task 1.4, as the archived `strict-typing` change did; `tasks.md` Verification names it. This supersedes run 1 gap 2's "no Gherkin feature". DEC-9 unchanged: it never excluded a manual feature.
- "scores 6": now "6 of 6" in the Error matrix and the proposal's Baseline.
- The `architecture` line: D-5 quotes its first words.
- "the count updated": task 1.6 names "46 skills" (README line 30), set to the `bundles.yaml` total.
- Roadmap: `tasks.md#roadmap`.
- The 320 cap: `make lint` enforces it (`description_caps`, registered in `tools/repo_lint/registry.yaml`, cap 320 for `methodology`); D-1 now names the type; no Done-when added.
- D-4's key: each answer prefixed Q-1 to Q-6.

## Run 3 gaps and their handling

- Gap 1, task 1.5's grep omitted `draft, planned (and|or) present`: fixed (`tasks.md` 1.5).
- Gap 2, "the lean order" had no reference: fixed, D-1 cites `docs/development/creating-skills.md#the-shape-of-a-body`.
- Gap 3, F-n and `shape-kinds` DEC-5 had no path: fixed, Key decisions opens with "F-n are the facts in `inputs/qa.md`"; DEC-5 cites `openspec/changes/archive/2026-12-20-shape-kinds/proposal.md`.
- Gap 4, "line 19" in What Changes: fixed, it names the `MEMORY.md` sentence of D-5.
- Gap 5, RISK-4 and RISK-5 "Proposed": fixed, "Open, owner to decide; recommended: ...".
- Gap 6, no handling for a before score of 6: fixed, an Error matrix row (stop; the lead decides) and the proposal's Baseline.
- Minor, `small <n>` had no unit: fixed under the `tasks.md` title.
- Offsets: the Rabbit-hole on the target framework shortened (DEC-3 and the No-gos hold it); the Algorithm's stage list replaced by a pointer to the Roadmap. No decision lost.
- Rule ids: R-0033 is cited in `docs/development/README.md` (§3 and the Definition of Done); no rule file holds R-0005 or R-0033 under `docs/rules/`, so R-0005 above stays as logged at run 1, with no file to cite.

## Run 1 gaps and their handling

- Gap 1, D-6 used the wrong key name: fixed, now `claim_patterns`.
- Gap 2, the acceptance had no owner and no feature: fixed. The lead records it in `evidence/acceptance.md`; it is a manual trial run with no Gherkin feature (DEC-9).
- Gap 3, the spec's question 3 had no appetite limit: fixed, with a `MEDIUM` scenario added.
- Gap 4, DEC-4 and DEC-5 repeat the spec's wording: left as it is. The proposal gives the reasons for each decision; the spec holds the normative text.
- Gap 5, RISK-4 and RISK-5 are only "Proposed": left open for the owner's closing round. The planner does not accept a risk on the owner's behalf.
- Gap 6, task 1.2's grep exit codes: fixed.

## Skipped

The developer's scenario sign-off was skipped under standing rule R-0033 (no scenario sign-off by the developer; cited in `docs/development/README.md`), 2026-12-20.
