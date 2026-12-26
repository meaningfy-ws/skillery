# Acceptance report: own-code-architecture

Written 2026-12-26 on the branch `feature/own-code-architecture`, at the merge of stage 2 (e047b56b).
Every figure below was measured again on that commit unless it says otherwise.

## 1. In short

Skillery's architecture records described its nine skill bundles and said nothing about its own Python
code: the 120 files under `tools/` and `skills/` had no record, nobody could read from the repository
which code runs only in our gate, which is copied into every scaffolded project, and which runs
unattended and merges code, and four sections of the architecture page said "not written yet". Now 17
component rows describe the code area by area, four node rows say who runs it, the page shows two
diagrams and the table, and a test fails when a Python file belongs to no row.

## 2. What was done

- **Shaping and plan**, [#1067](https://github.com/meaningfy-ws/skillery/pull/1067): the EPIC and its
  plan.
- **Stage 1**, [#1077](https://github.com/meaningfy-ws/skillery/pull/1077): the test of the rows
  (`tests/test_code_records.py`), the four node rows and the 17 component rows.
- **Stage 2**, [#1083](https://github.com/meaningfy-ws/skillery/pull/1083): the context and container
  diagrams and the components table on the page, and one changelog line.

## 3. How it was done

No schema, script or bundle row changed. Each row names its code in the existing `package` cell and its
nodes in `runs_on`; one test reads the table and the file tree. Each area was read against its code
before its row was written. Both stages passed the full `make validate` and one review pass.

## 4. Decisions to vet

- **Rows are areas, not modules** (DEC-1, which you answered "accept all"): about 17 rows instead of one
  row per package or per script. Recommendation: keep.
- **Your reading of the page moved after the merge** (D-11, your words: "Fine, go on, I will read
  later, after"): it is the open todo OT-1, and no agent ran `make page-read`. Consequence: the rows
  are still `draft`. Recommendation: do it once, see section 5.
- **Ten review findings were left unfixed, all under the floor** (D-7, D-10): the row sentences are
  checked only by your reading; the changelog says `mods/` holds Python, which it does not; the page has
  not been opened to see its two diagrams drawn; three prose counts on the page are typed and unchecked.
  Recommendation: accept; fix the changelog word and open the page when you read it.
- **The baseline was 121 files, not 120** (D-8): a file landed on `develop` under an existing row. No
  consequence; the proposal now reads 121.

## 5. Demo and assessment

| Criterion | What was run and seen | Verdict |
|---|---|---|
| A new Python file under `tools/` with no row fails the gate and names it | `tools/zz_demo/new.py` added, `pytest tests/test_code_records.py`: "tools/zz_demo/new.py: no component row names it", 1 failed; the file was removed and the 7 tests pass again | pass |
| The six faults of the test (no row, two rows, path gone, whole root, no node, unnamed node) | `test_each_fault_is_named`, 7 tests of the file passed | pass |
| The page no longer says "not written yet" for the context, container and component views | `index.adoc` has the word only for the key flows (section 8) and the "Open questions" line of section 10, which the EPIC left alone | pass |
| You read the page, say for three scripts of your choice who runs each, and record it with `make page-read` | Not run: it is your act and no agent may run it (OT-1) | **open** |

Assessment: the checks and the page hold; the reading that turns the rows into `present` is still to do.
To do it: open the built page (`make build-docs`), read sections 5 to 7, name the scripts, then run
`make page-read READER="<your name>"` and tell the lead which rows to correct.

## 6. Measurements

| Measure | Baseline | Target | Measured | Verdict |
|---|---|---|---|---|
| Product Python files under exactly one component row | 0 of 121 | all | 121 of 121 (none under two) | pass |
| Component rows about code | 0 | about 17 | 17 | pass |
| Node rows, each named by a component | 0 | 4 | 4, all four in some `runs_on` | pass |
| Code components that name no node | no code component | 0 | 0 | pass |
| Page sections that say "not written yet" | 4 | 1 (key flows) | 1 section (key flows); the "Open questions" line of section 10 also says it | pass |
| A new Python file with no row | the gate passes | the gate fails and names it | fails and names it, as in section 5 | pass |

## 7. Left open

- **OT-1**, your reading and `make page-read`. Until then the rows stay `draft`; once they are
  `present`, `make check-records` fails until the reading is recorded.
- The ten review lines of D-7 and D-10, in `evidence/decisions-log.md`.
- The Mermaid diagrams of the page are checked only by `make build-docs`, not seen drawn.

## 8. Your answer

No criterion failed; one waits for you. Reply `accept own-code-architecture` or
`reject own-code-architecture: <what is wrong>`.
