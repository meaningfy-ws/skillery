> Derives from: EPIC `own-code-architecture` (`proposal.md`)

Impact at planning: no existing symbol is edited (one new test module, three tables, one page), so no
`impact` line applies. `EX` is `architecture/modules/architecture/examples`. `evidence/` is this
change's folder. Each stage ends with `make validate`.

## 1. Stage 1: the rows and their test

- [ ] 1.1 Re-measure the baselines and confirm the assumptions · D-1 · D-5 · DEC-4 · small 0
  Files: `evidence/baseline.md`
  Steps: 1. check that `own-code-gate` is under `openspec/changes/archive/`; 2. run the check of each row A-1 to A-6 of `design.md`'s Context table; 3. write each measured value and each verdict to `evidence/baseline.md`.
  Reuses: the commands in the table's "Checked by" cells.
  Keep: no row, test or page is edited. Done when: every assumption holds and the file says so; if one fails, do its "Then" cell, and on a stop the lead reports to the owner before any other task.
- [ ] 1.2 Write the test of the rows · D-1 · D-4 · DEC-4 · small 0
  Files: `tests/test_code_records.py`
  Steps: 1. write `test_each_fault_is_named`, one case per fault of D-1 on a temporary tree, with the case ids `no-row`, `two-rows`, `path-gone`, `whole-root`, `no-node`, `unnamed-node`, `shipped-at-home`, `unshipped-abroad`, each asserting the one line; 2. write `problems(root)`.
  Reuses: the `ROOT` and `EXAMPLES` constants as `tests/test_architecture_targets.py` writes them; `csv` and `tomllib` of the standard library, `tomllib` taken with `pytest.importorskip` (D-4); new function, because no script may change and `check_records.py` knows no path.
  Keep: no path, id or excepted file is written in the test; no `import tomllib` statement; the file joins no list of the gate. Done when: the eight cases pass, and the gate's Ruff and mypy pass the file with no entry for it.
- [ ] 1.3 Write the nodes and the rows of `tools/` · D-2 · D-3 · DEC-1 · DEC-2 · small 11
  Files: `EX/nodes.csv`, `EX/components.csv`
  Steps: 1. add DN-1 to DN-4; 2. read each area of C-11, C-16, C-19, C-20, C-22 and C-26 against its code; 3. add its row.
  Reuses: the audit's section 1 (`own-code-gate`, `inputs/seeds/python-audit-report.md`).
  Keep: the nine present rows; no count in a cell. Done when: `problems(ROOT)` holds no line that names a file under `tools/`, and `make check-records` passes.
- [ ] 1.4 Write the rows of `skills/` and the mods · D-2 · DEC-1 · small 11
  Files: `EX/components.csv`
  Steps: read each area of C-10, C-12 to C-15, C-17, C-18, C-21 and C-23 to C-25 against its code, then add its row.
  Reuses: as 1.3.
  Keep: as 1.3. Done when: `problems(ROOT)` holds only the `names no node` lines of C-1 to C-9.
- [ ] 1.5 Give the nine bundle rows their node · D-5 · DEC-2 · small 9
  Files: `EX/components.csv`, `tests/test_code_records.py`
  Steps: 1. write `test_records_cover_the_code`, which asserts `problems(ROOT) == []`, and see it fail on the nine rows; 2. add beside each of C-1 to C-9 a `draft` copy with `runs_on` `DN-3`.
  Reuses: the rows C-1 to C-9; `problems` of 1.2.
  Keep: the present rows byte for byte. Done when: `test_records_cover_the_code` passes and `make check-records` passes with no new reading.

## 2. Stage 2: the page, the rules and the reading

- [ ] 2.1 Write the two views and show the table · D-6 · DEC-3 · small 40
  Files: `architecture/modules/architecture/pages/index.adoc`
  Steps: 1. replace the sentence of section 5 with the context diagram and one sentence; 2. the same for section 6 with the container diagram; 3. replace the sentence of section 7 with one sentence and the include of `components.csv`.
  Reuses: the `[mermaid]` block form of `architecture/modules/architecture/pages/catalogue-map.adoc`.
  Keep: sections 8 and 9, and the "Open questions" line of section 10; no element that is not a row. Done when: `make build-docs` passes and only section 8 says "not written yet".
- [ ] 2.2 Record the rules that hold · D-7 · DEC-5 · small 2
  Files: `EX/rules.csv`, `evidence/baseline.md`
  Steps: 1. measure each of the two candidates with one command; 2. write the command and its result to `evidence/baseline.md`; 3. add XC-1 and XC-2 as measured, or drop one.
  Reuses: the planning measurement in D-7.
  Keep: no rule about a target structure; at most three rows. Done when: `make check-records` passes and each row's `confirmation` is its command.
- [ ] 2.3 Add the changelog line and the scenario traces · DEC-4 · small 3
  Files: `CHANGELOG.md`, `tests/features/own-code-architecture.feature`
  Steps: 1. add one line under `Unreleased`, `Added`; 2. check each `Proved by` header against the test ids of 1.2.
  Reuses: the feature file written at planning.
  Keep: no scenario reworded. Done when: `make lint` passes.
- [ ] 2.4 The owner reads the page back · D-5 · DEC-2 · small 0
  Files: `EX/components.csv`, `EX/nodes.csv`, `EX/rules.csv`; generated: `openspec/architecture-read-back.txt`
  Steps: 1. the lead stops and asks the owner to read the built page; 2. correct any row the owner faults, and ask again; 3. set `read_by` and `read_on` on the rows read, `present` on the new rows, and `planned` with `realised_by` `own-code-architecture` on the nine copies; 4. the owner runs `make page-read READER="<name>"`.
  Reuses: `make page-read`.
  Keep: no agent runs `page-read` or names a reader before the reading. Done when: `make validate` passes with the new read-back, and the handover names D-5's flip command for the archive.

## Verification

`make validate` on the closing commit, with `test_records_cover_the_code` green; then the demo of `proposal.md`.
