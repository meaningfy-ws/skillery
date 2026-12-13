## Why

Agents wrote more tests than a task needed: a case "for confidence", a negative case per rule
where several rules fail through one branch, a property beside the examples it replaces, and a
tester property for an invariant a builder's test already proved (#389). Stage 2 of
`harden-checks-and-tests` gives the adversarial tester stated methods and gives every test writer
a rule for where to stop.

## What

- `epic-delivery`:
  - the tester brief of D-53 (947 bytes): a *Method* part (one property per invariant or
    error-matrix row; name the test that already proves it, else write one; rules 10 and 22) and
    a report row per property; a report on a Python stage without them is returned;
  - step 4's sort keeps a property only where no kept test proves it (D-56).
- `cosmic-python` `testing-checklist.md`:
  - rule 22 (the minimal necessary and sufficient set);
  - rule 8 (a negative case per failure branch);
  - rule 10 (stateful tests, Schemathesis, a property instead of its examples);
  - rule 9's *Checked by* reason corrected (a copy slip of stage 1, D-66).
- `cosmic-python` `BP-COVERAGE-PER-LAYER`: no test only to raise coverage; the 80% floor stays.
- The budget: the addition (952 bytes) is paid by an equal cut inside `cosmic-python` (D-47).
  The cut drops illustrative examples and tightens wording in the catalogue; the skill is now
  24,573 of 24,576. The hand-over table and the log rule are untouched.
- `bdd-gherkin`: one `Examples:` row per equivalence class or boundary.
- `test-suite-care` `waste.md`: cites rule 8 instead of restating it.
- `project-setup`: `hypothesis==6.170.15` and `schemathesis==4.34.4` in the template's `test`
  group; `uv lock` on a fresh scaffold resolves.
- `test-strategy`: `CHK-2` "rules 1-22"; `CHK-5` and `CHK-17` rewritten; the `ROB` gap closed as
  `CHK-153`.
- `docs/practice/ai-coding/working-with-agents.md`: the tester joins a stage on its condition.
- `CHANGELOG.md`: an *Added* entry.
- No file of `meaningfy-code-review` (DEC-17).

## How it was tested

- `tests/features/epic-delivery.feature`: six `@manual` scenarios, read by the checker.
- TC-15 in `tests/test_quality.py` (five scenarios), T-11 and T-15: red first (6 failed), then
  green.
- Full gates, first run on `4accedd`: `make validate`, exit 0; pytest 1719 passed, 25 skipped,
  7 deselected (121 s). `openspec validate harden-checks-and-tests --strict`: valid. GitNexus
  `detect_changes` against `develop`: risk low, no affected process.
- Merge: by the developer's grant for this stage, with `--admin` without waiting for CI (D-66).

## Results

```text
result: stage=2 role=reviewer lens=L1+L2 findings=13 accepted=5
result: stage=2 role=reviewer lens=L3+L4+L5 findings=10 accepted=3
result: stage=2 role=checker verdict=pass findings=0 accepted=0
```

- Accepted (design D-67), each re-labelled Critical with its reason:
  - F-1: the cut changed four rules' meaning and dropped two checker-shape examples (both
    runs). Fixed by a fixer, paid by another cut; the lead restored one clause and one word the
    fixer's own cut dropped.
  - F-2: the Schemathesis pin disagreed with `dependencies.yaml`. Lead-fixed.
  - F-3: the sort lacked the spec's "already proven by" reason. Lead-fixed.
  - F-4: the brief did not ask for the edge cases tried on a stage without Python. Fixer.
  - F-5: `CHK-153`'s owner order in `inventory.md`. Lead-fixed.
  - The gates on the head, met by T3.
- Under the floor: nine, one line each in D-67.
- Fix pass, T3 on `af943b6`: `make validate`, exit 0; pytest 1719 passed, 25 skipped,
  7 deselected (67 s); `openspec validate --strict`: valid. `cosmic-python`: 24,576 of 24,576.

`tester: no`: the PLAN has no `## Invariants` row for this stage, and its only code is textual
tests (D-66).

## Trace

Refs: harden-checks-and-tests tasks 2.1, 2.2, 2.4, 2.5, 2.6, 2.7; D-53 to D-56, D-66
