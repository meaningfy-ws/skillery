# Closing decision round: own-code-shipped-scripts (answered by recommendation)

Secondary input. The round of 2026-12-26 for the PLAN derived after the re-shape. The owner's
word of 2026-12-25 is "do not ask me anything, just assume I trust your recommendations and
complete the epics asap", so each recommendation below is taken as the answer and nothing was
asked. The round of the held PLAN (eleven questions, never answered) is in this file's history,
at commit 3155e8be and after.

The gate passed (run 1, 8.2, then 8 of 8 gaps closed), so no gap is open. The repository names
its merge policy (rule P-0009). The PLAN adds no library: `fermut` and `coverage` are already
pinned in `requirements-quality.txt`.

## Q1: Is the strict type check of `skills/` cut from this EPIC?

- Asked because: the gate checks types in `tools/` only and its settings test forbids widening
  it; a type check of `skills/` would be a change of `own-code-gate` and about 1,793 errors (an
  upper bound, measured file by file).
- A (recommended): cut (DEC-1); a later EPIC if wanted.
- B: kept, and the EPIC stays LARGE and waits for a change of the gate.
- Answer taken: A.

## Q2: Is the count of functions over 50 lines dropped?

- A (recommended): dropped; the gate's `C901`, `PLR0912` and `PLR0915` hold function size.
- B: kept as a second measure, with its own counting script.
- Answer taken: A.

## Q3: Do findings with no behaviour-keeping fix stay listed?

- Asked because: `TID251` (reading the environment in a single-file script), `BLE001` (a hook's
  last `except`), `N802` (names scaffolded projects call) and a few conditional codes cannot be
  fixed without a behaviour change (D-5).
- A (recommended): they stay in the file's key, each with file and reason in the report; the
  measure reads "only the files `evidence/close.md` names".
- B: a helper module per package reads the environment; this adds files to shipped packages.
- Answer taken: A.

## Q4: Is the changed code tested first by coverage, with mutation for the unattended scripts?

- A (recommended): a test of the present behaviour per untested line that will change, as
  `own-code-repository-tools` D-4; the mutation run for the five unattended scripts and where
  coverage sees no line; tests and cleaning in one pull request (DEC-3, D-3).
- B: mutation for all 60 files, the tests in their own pull requests.
- Answer taken: A.

## Q5: Is the demo's third part the read-only comparison?

- A (recommended): the precheck and the automation script, run from the installed release and
  from the checkout, give the same output (D-9).
- B: a watched unattended run; it needs a ready roadmap item, a paid session and a real merge.
- Answer taken: A.

## Q6: Does the EPIC start now, beside `own-code-repository-tools`?

- A (recommended): yes; `Starts after:` is `own-code-gate`, archived. With the type check cut it
  edits no file under `tools/`, and the method it cites is merged (DEC-6).
- B: wait until that EPIC is archived.
- Answer taken: A.

## Q7: May one assertion of an existing test be removed?

- Asked because: `test_a_listed_file_is_held_to_the_rules_it_is_not_listed_for` asserts that a
  listed file with `PLR2004` exists; the EPIC removes every such key (DEC-7, D-10).
- A (recommended): remove the one `assert listed` line in task 13.2; no other existing test
  changes.
- B: keep one file listed for `PLR2004` so that the assertion holds.
- Answer taken: A.

## Q8: Which risks are accepted?

| Risk | Answer taken |
|---|---|
| RISK-1 a cleaned unattended script merges, claims or stops wrongly | accept; tested first, alone in its stage, last, and compared with the release (D-9) |
| RISK-2 scaffolded projects see each changed check as different at upgrade | accept; the changelog names the files |
| RISK-3 another open change edits the same script | accept; D-7's check, and that script waits |
| RISK-4 a fix uses syntax a script's lowest Python lacks | accept; task 1.1 records each lowest version |
| RISK-5 up to 18 files and more stay listed | accept; decided by Q3 |
| RISK-6 the shipped scripts stay without a type check | accept; decided by Q1 |
| RISK-7 the work outgrows MEDIUM | accept the cut: a stage not reached leaves its files listed |
| RISK-8 no impact analysis at planning | accept; task 1.1 runs it on the names scripts import from each other |

## Q9: Is the size of the PLAN accepted?

- Asked because: proposal, design and tasks are well over the 22 KB recommended at MEDIUM.
- A (recommended): accept; 60 files at three per task give 45 tasks, and the shared steps are
  written once.
- B: let the builder derive each stage's files from the list.
- Answer taken: A.
