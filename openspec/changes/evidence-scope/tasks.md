> Derives from: EPIC `evidence-scope` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md).

One stage, one PR into `develop`, on `feature/check-scope-lessons`. A task that runs a model starts only
after its dated row in `inputs/approvals.md`.

## 1. Cases and calibration

- [x] 1.1 Start check ([D-1](design.md#d-1), [D-6](design.md#d-6)): rebase the branch on `develop`;
      read the state of PR #442 and of `evaluate-catalogue` task 2.5; update the table of D-1 if a
      sibling moved. **Accept:** the base commit and the two states are in `evidence/cases.md`.
- [x] 1.2 Write the five cases ([D-4](design.md#d-4), [D-5](design.md#d-5)). **Accept:** each folder has
      its prompt and two graders; no prompt holds a case name or the expected answer; a person has read
      each grader against one good and one bad answer written by hand.
- [x] 1.3 Test first: `tests/test_outcome_upload.py`, with the network stubbed as in
      `tests/test_scenario_upload.py` (red), then `tools/outcome_upload.py` ([D-9](design.md#d-9)).
      **Accept:** the test is green; no key or path outside the case reaches the stub; no keys, no upload.
- [x] 1.4 Create the dataset `evidence-scope` with the five items, after the owner's Langfuse keys
      ([D-9](design.md#d-9)). No model runs. **Accept:** five items listed in `evidence/cases.md`.
- [x] 1.5 Calibrate: 2 runs, after approval ([D-6](design.md#d-6)). **Accept:** unit cost and CLI version
      in `inputs/approvals.md`; `skill-fired` passes in both; the runs uploaded as the experiment
      `evidence-scope calibration` and its name in `evidence/cases.md`.

## 2. Before, text, after

- [ ] 2.1 Run *before*, 15 runs, after approval of the 30 ([D-5](design.md#d-5), [D-6](design.md#d-6)).
      **Accept:** five rows in `evidence/cases.md` with passes out of 3 and cost; the runs uploaded as
      the experiment `evidence-scope before`.
- [ ] 2.2 Test first: extend `tests/test_check_scope.py` with INV-1 and the two corrected lines (red),
      then apply the corrections of [D-3](design.md#d-3) and the lines of [D-8](design.md#d-8). Add one scenario each to
      `tests/features/agents/checker.feature` (evidence older than its file) and
      `implementer.feature` (a replaced method is reported). **Accept:** the test file is green;
      `make lint`, `make bundles` and `make skill-inventory` leave no difference.
- [ ] 2.3 Run *after*, 15 runs ([D-5](design.md#d-5)). **Accept:** the *after* column; the INV-2 row; a
      person's reading beside each grade; the runs uploaded as `evidence-scope after`.
- [ ] 2.4 Decide per [D-7](design.md#d-7); put each owner's case as one question round; remove what
      does not stay, with its assertion in the test and its requirement in `specs/`. **Accept:** a verdict per case, and "not measured"
      for the lines D-7 lists, in `evidence/cases.md`.

## 3. Close

- [ ] 3.1 CHANGELOG line matching what stayed ([D-7](design.md#d-7)); `make validate`;
      `openspec validate evidence-scope --strict`. **Accept:** all green.
- [ ] 3.2 Review (one L2 and L3 pass, one checker) and the PR, with the merge order of
      [D-6](design.md#d-6) checked. **Accept:** the developer's yes on the PR.

## Open todos (deferred 2026-12-16, R-0012)

- [ ] T-1 Tasks 2.1 to 3.2 are carried by `scenario-runner` (tasks 4.5 to 4.8, stage 6); none starts here.
- [ ] T-2 When `scenario-runner` archives, close this change without merging its `specs/` (archive with
      `--skip-specs`, or remove the deltas first): the same requirements arrive through the main EPIC.
- [ ] T-3 The owner says whether the merge of `6c68f77a` (PR #606) before *before* was intended
      (main OQ-10).
- [ ] T-4 The owner signs off what round 3 added to `specs/` (`inputs/qa.md`); now asked in the main EPIC's copies.

## Roadmap

- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [ ] 2.1 · [ ] 2.2 · [ ] 2.3 · [ ] 2.4 · [ ] 3.1 · [ ] 3.2

## Verification

`make validate` and `openspec validate evidence-scope --strict` green; `evidence/cases.md` complete;
the total cost at or under the approvals.
