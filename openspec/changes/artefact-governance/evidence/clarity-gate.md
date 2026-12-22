# Clarity gate: artefact-governance

## Runs

- run 1, 2026-12-22, 8.2/10, fail (independent reader; Actionability 9.0, Specificity 8.0, Consistency
  7.0, Structure 9.5, Disambiguation 7.0, Reference clarity 8.5; 12 gaps). Plan attack, same day,
  independent: 16 findings and two surplus items.
- run 2, 2026-12-22, 9.1/10, pass (self-scored by the planner that wrote the revision, so not an
  independent score; it read the 12 gaps of run 1 only; Actionability 9.3, Specificity 9.1, Consistency
  9.0, Structure 9.2, Disambiguation 9.0, Reference clarity 8.8; weighted 9.1). Item 10, the invariants,
  first failed the run; it passes since the owner confirmed INV-1 to INV-6 the same day
  (`inputs/qa.md#round-2-answered-2026-12-22-brought-by-the-lead`). The scores were not raised for his
  answers. What costs points: the revised forms were not probed
  (`evidence/spike.md#changed-after-the-spikes-not-run`), and D-3 and D-6 are dense.

| Gap | Answer |
|---|---|
| G1 | fixed: INV-4 has its internal path and `test_flip_without_file`; the owner confirmed all six |
| G2 | fixed: a missing page fails (D-6, INV-5, a spec scenario, `test_removed_page`) |
| G3 | fixed: the confirmer follows from `read_back` (D-1); owner, OQ-5 |
| G4 | fixed: `PYDANTIC_FLAGS` and `model-extra` (D-3); owner, OQ-6 |
| G5 | fixed: schema, commands, flags and four states (D-3) |
| G6 | fixed: pull requests only, `BASE` from `github.base_ref`, `setup-uv` (D-7, task 5.3) |
| G7 | fixed: the feature's header and Verification in `tasks.md` name the pin and the moment |
| G8 | fixed: five `read_back` words, `line` and `pull-request` among them; required for a source |
| G9 | fixed: `OTHER_CHECKS`, `test_uncited_check`, a row `readers`; success measure (c) no longer claims every derived artefact, RISK-7 |
| G10 | fixed: `FORM_ID` beside `SCENARIO_ID` (D-5) |
| G11 | fixed: tasks 5.2 to 5.4 name the statements |
| G12 | fixed: anchors in D-1 and the Parents line, a path in Records touched |

| Finding | Answer |
|---|---|
| 1 | fixed in D-4; owner, OQ-3 |
| 2 | fixed: a file outside `architecture/`, and an unattended lead stops (D-6); owner, OQ-4 |
| 3, 4 | G3, G4 |
| 5 | G9 |
| 6 | six amendments in `evidence/amendments.md`; `architecture-coverage` AM-4 in D-10 and task 4.1 |
| 7 | fixed: Impact, RISK-5, the error matrix and task 6.4; in part rejected: `check-setup` does report the pin and a changed `assurance-tiers.tsv` |
| 8 | fixed: `integrity-guard` off `decision-pages`, paths resolved, `tables`; kept: `model` cites `model`, now defined as the check that reads the artefact |
| 9 and Surplus | both cuts taken |
| 10 | fixed: the failure names the tables that differ; a missing page fails |
| 11 | G6 |
| 12 | fixed: `MODEL_SCHEMA` and the four states; rejected: a deleted `generated/` passes (DEC-5); determinism is RISK-6 |
| 13 | fixed in D-4; owner, OQ-7; a git-ignored file is an error-matrix row |
| 14 | fixed: D-8, task 6.1 in any case, task 6.4 for old pages; the ADR template has no status word; owner, OQ-8 |
| 15 | gone with line 1: `test_malformed_record` |
| 16 | fixed: the project's page says when a check runs (task 4.3) |

## Open gaps

None that blocks. Assumed, since the owner was never asked: `inputs/qa.md#never-asked-still-assumed`.
