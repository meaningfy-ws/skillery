# Acceptance report: source-changes

## 1. In short

The project's architecture records (its decisions, components, contracts and model) are the one source
of truth, and until now nothing stopped a change from editing them without saying so. Now the
test-integrity guard names a changed source file or a rewritten record in one line, an archived change
makes its planned records present with one command (`make records-flip`), and a development change that
edits the source is reported by `make check-fit`. The model's home moves to `architecture/model/`.

## 2. What was done

- Stage 1, the guard: it watches `architecture/` and each file a present record names
  ([#858](https://github.com/meaningfy-ws/skillery/pull/858)).
- Stage 2, the archive step and the claimed row: `flip_records.py`, and a check that a planned record
  names a change still open ([#860](https://github.com/meaningfy-ws/skillery/pull/860)).
- Stage 3, the fit check and the wiring: `check_fit.py`, the Make targets, the assurance-tier row, the
  installed scripts ([#863](https://github.com/meaningfy-ws/skillery/pull/863)).
- Stage 4, the model's home: the scaffold, the conformance report and the skill text now use
  `architecture/model/` ([#864](https://github.com/meaningfy-ws/skillery/pull/864)).
- Stage 5, the skill text: the rule of change, the archive steps and the changelog
  ([#865](https://github.com/meaningfy-ws/skillery/pull/865)).
- After stage 5, two registry tasks (3.4, 4.9) moved to `artefact-governance` task 4.1
  ([#866](https://github.com/meaningfy-ws/skillery/pull/866)).

## 3. How it was done

Each task was written test first and seen failing. The guard compares each present record with its
version at the merge base and asks for a decision line that names it; the archive step rewrites only
the rows of the archived change. Every stage had a review, a checker, and full local gates on the head
commit.

## 4. Decisions to vet

- Tasks 3.4 and 4.9 (citing the checks and the model path in the artefact registry) are not built here:
  the registry does not exist until `artefact-governance` lands, and the owner's wave order puts this
  change first. They are now `artefact-governance` task 4.1. Consequence: until then the registry shows
  neither. Recommendation: accept.
- A file named only by a planned record is not watched, and the generated files under
  `architecture/model/generated/` are watched by the guard, not by `check-fit` (both assumed in
  planning, not the owner's words). Recommendation: accept.
- Delivery decisions D-1 to D-4 (the more specific text followed; two surface labels corrected; one
  missing clause added) changed no scope. Recommendation: accept.

## 5. Demo and assessment

Run on 2026-12-22 at commit `9cc4e28f` of `feature/source-changes` (develop merged in). The guard, the
archive step, the claimed-row check, the fit check and the skill-text tests were run together:
304 passed. Each of the seven invalid fixture states is a test case that fails the check with one line
naming the file, and passes once its lift, declaration or newer `read_on` is added; the archive step
test shows exactly the change's rows written and a second run changing nothing. Result against the
success measure: pass (7 of 7).

## 6. Measurements

Baseline 0 of 7 rejected; now 7 of 7, rejected by `check-integrity` (4 states), `check-records` (1) and
`check-fit` (2). The archive step is exact and idempotent (tested, including a property test).

## 7. Left open

- Seven findings under the floor, from stages 1, 2 and 5, are in issue #859 (for example a repeated
  header cell accepted by the archive step, and a write error that escapes as a traceback).
- The registry rows wait for `artefact-governance`. A repository still on a root `model/` is unwatched;
  `check-setup` shows it.

## 8. Your answer

Reply `accept source-changes` or `reject source-changes: <what is wrong>`.
