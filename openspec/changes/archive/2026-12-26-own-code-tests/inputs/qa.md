# Q&A record: own-code-tests

Secondary input, kept as evidence; `proposal.md` is the primary truth.

need: not implemented: 131 test files have 1,146 Ruff findings (measured below) and no change cleans them · needed by every builder who edits a test, and by `own-code-shipped-scripts`, which refactors against these tests · extends the list of `own-code-gate` (DEC-3: `[lint.per-file-ignores]` of the root `ruff.toml`), Ruff's own fix for `PT018`, the template's exemption of `**/config_resolver.py` · smallest: each listed test file fixed by rule family, its key removed in the same change; left out: types, the tests' data files, the audit's test cuts, any product file

fit: 4 · development shape · consulted: `own-code-gate` DEC-1, DEC-3, DEC-4

## What was read

- The owner's split decision and the review (`seeds/`), sections 3, 5, 6 and 7.
- `openspec/changes/own-code-repository-tools/` at commit 076e2187: `proposal.md` (DEC-2, DEC-4,
  DEC-5), `design.md` (A-1 to A-4, A-8, D-2, D-3, D-5, D-6, D-8, D-9, INV-3, the error matrix,
  RISK-5 to RISK-7), `tasks.md` (stages 7 and 8), `inputs/round1.md`, `inputs/qa.md`,
  `inputs/closing-round.md`, `evidence/decisions-log.md`, its feature file.
- `own-code-gate` at 331559c8 (`origin/feature/own-code-gate`): `proposal.md`, `design.md`,
  `tasks.md`.
- `openspec/roadmap.yaml`; rules P-0003, P-0006, P-0009, P-0010, P-0019, P-0020; the guard
  `skills/project-setup/assets/templates/quality/check_test_integrity.py`; the template
  `skills/project-setup/assets/templates/root/ruff.toml.tmpl`; the files under `tests/`.

## Measured, 2026-12-25, at 1ec6038d (`develop`)

With Ruff 0.17.5 and the scaffold's `ruff.toml.tmpl` rendered as `own-code-gate` D-1 says (target
`py310`, `tests/fixtures` and `tests/scenarios` excluded), read-only. The gate is not delivered, so
these are findings, not list keys.

| Fact | Figure |
|---|---|
| Python files under `tests/` | 189 tracked; 25 are data under the two excluded folders; 164 in scope |
| Files with a finding | 131, holding 1,146 findings in 272 file-and-rule pairs |
| Composite assertions (`PT018`) | 848 in 106 files; 39 files have no other rule |
| Environment reads (`TID251`) | 80 in 30 files; 8 of them in the 4 files under `tests/platform/` and `tests/prototype/` |
| Findings Ruff fixes safely | 62 (`I001` 28, `RUF100` 18, `F401` 7, `SIM117` 5, four others) |
| Other rules, by hand | 156 in 20 rules; the largest: `F811` 27 in 2 files, `PLR0913` 25 in 20, `B905` 20 in 15, `N812` 18 in 12, `E741` 15 in 3 |
| Trial of `ruff check --select PT018 --fix --unsafe-fixes`, on a copy | 917 fixes in passes until none is left; 64 composite assertions remain in 32 files; in no file did the number of test functions change or the number of asserted clauses fall |

The old PLAN counted 135 files and 1,174 findings at 4580361c; the difference is the 25 data files
the gate now excludes, and commits since.

## Answered by the old material (not asked again)

Each answer is the owner's, of 2026-12-25, in `own-code-repository-tools` at 076e2187.

## Q: How much of the tests is cleaned?
- Asked because: 134 test files had Ruff findings, three quarters of them one rule
- Answer: all test files leave the Ruff list; assertions are split, nothing is deleted, the number
  of collected tests does not fall; the audit's test cuts are not part of it (round 1, Q2 A)
- → DEC-1

## Q: May the environment reads move to a new module?
- Asked because: `TID251` forbids `os.environ` outside `config_resolver.py`, and the EPIC named no
  new module
- Answer: yes, a small module that every read goes through; not "stay listed for good", not "drop
  the rule" (closing round, Q1 A). The module then was `tools/config_resolver.py`, which now belongs
  to `own-code-repository-tools`: which file the tests use is open, closing round Q1 here
- → DEC-3

## Q: May a test task cover one rule over many files?
- Asked because: the limit is three files per task
- Answer: yes, and each cleaning task also edits the list file (closing round, Q2 A)
- → D-3 of `design.md`

## Q: May some files stay listed?
- Asked because: some findings cannot be removed inside the no-gos
- Answer: yes; each is named with its rule and reason in the close, and "0" is read as "0 but the
  named files" (closing round, Q3 A)
- → DEC-1

## Q: What must the EPIC prove, and which facts must stay true?
- Asked because: the test-scenario and invariants interviews
- Answer: the full suite collects at least as many tests after as before, none newly skipped; a
  file that left the list stays clean; no test is removed, skipped or weakened (holds: one composite
  assertion split in two; breaks: an assertion dropped in the split) (round 1, Q6 items 3 and 4, Q7
  item 3)
- → DEC-4, INV-1 of `design.md`

## Q: What could go wrong?
- Asked because: the risk interview
- Answer: the automatic split changes a test: unlikely, medium, mitigated by counts per file (old
  RISK-5); the PLAN is stale when delivery starts: likely, medium, mitigated by the first task (old
  RISK-6); some findings stay: likely, low, accepted (old RISK-7)
- → RISK-1, RISK-2, RISK-3 of `design.md`

## Open for the owner

No question blocks the shape. Two points the old material does not settle for this outcome are in
`closing-round.md` (Q1, Q2) with a recommendation; the PLAN is written on the recommendations.

## Assumed, not asked

- The scope is the test files that have a key on the list when `own-code-gate` is archived. A test
  file another change adds later is that change's and enters no list.
- "Nothing about types" (the coordinator's rule): no type check, annotation or type list is named.
