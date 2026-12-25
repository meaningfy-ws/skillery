> Derives from: the EPIC [`proposal.md`](proposal.md) (`own-code-gate`); the design is [`design.md`](design.md)

T = `tests/test_check_test_integrity.py`; G = `tests/test_own_code_gate.py`; guard =
`skills/project-setup/assets/templates/quality/check_test_integrity.py`. Impact: the code index is 593
commits behind, so callers are from a text search: the guard is imported by T and by `check_fit.py`
(`DEFAULT_BASE`, `Unreadable`, `git`) and run by `Makefile.tmpl`; `findings` is called by `read`,
`decision` by `lift`, `lift` and `read` by `main`. No HIGH or CRITICAL result.

## 1. Stage 1: the reformatting, alone (DEC-5)

- [ ] 1.1 Reformat all Python in scope once · D-7 · DEC-5
  Files: the formatter's output only (272 `.py` files and 2 Markdown references; counted as generated)
  Steps: 1. Record the passed-test count of `make test`. 2. Render `ruff.toml.tmpl` to `$TMPDIR`
  with the two placeholders of D-1's first row and nothing else. 3. Run `ruff format --config <that file> --extend-exclude
  tests/fixtures --extend-exclude tests/scenarios tools skills tests`, first with `--check` to list
  the files it would change; check the open pull requests against that list (error matrix, third
  row), then run it without. 4. Compare `ast.dump` of every `.py` file with its version at `HEAD`, by
  a throwaway script under `$TMPDIR`; read the diff of the two Markdown files. 5. Run `make bundles`,
  then `make validate`.
  Reuses: `skills/project-setup/assets/templates/root/ruff.toml.tmpl`
  Keep: no edit by hand; no file outside the formatter's output and the generated files; every skill
  within 24 KB. Done when: 0 syntax trees differ, the passed-test count is the same, and the pull
  request body gives both figures.
- [ ] 1.2 List the reformatting commit for `git blame` and name the copied files · D-7 · DEC-5 · small 3
  Files: `.git-blame-ignore-revs`, `CHANGELOG.md`
  Steps: 1. Add the full id of 1.1's commit, in a second commit. 2. Add a changelog line naming the
  reformatted files a scaffold copies (RISK-2, RISK-3).
  Reuses: new, because the repository has no `.git-blame-ignore-revs`
  Keep: the stage merges by a merge commit, never a squash. Done when: `git blame
  --ignore-revs-file .git-blame-ignore-revs` on a reformatted file skips the commit.

## 2. Stage 2: the guard reads list entries (DEC-4, DEC-8)

- [ ] 2.1 Add `--settings` to the guard · D-5 · DEC-4 · small 15
  Files: guard, T
  Steps: 1. Write `test_settings_reads_only_the_two_settings_files` (a removed test and a changed
  `mypy.ini` in one tree: only the second is printed) and
  `test_the_guard_imports_the_standard_library_only` (INV-2). 2. Make `main` and `read` take the option.
  Reuses: `read` and `main` of the guard
  Keep: exit codes 0, 1 and 2; the output without the option; the names `check_fit.py` imports. Done
  when: both tests pass and the 146 tests of T still pass.
- [ ] 2.2 Pass a removed list entry · D-4 · DEC-8 · small 40
  Files: guard, T
  Steps: 1. Write `test_a_removed_list_entry_is_no_finding`, one case per row 1 and row 3 of D-4's
  table, for `ruff.toml` and for `mypy.ini`. 2. Split each version into list lines and the rest;
  compare the rest as today.
  Reuses: `findings`, `first_difference` and the `tomllib` fallback of `tool_tables`
  Keep: `pyproject.toml`, `setup.cfg`, `tox.ini` and every other finding as today. Done when: the test
  passes.
- [ ] 2.3 Lift an added list entry only by a line naming its key · D-4 · DEC-8 · small 40
  Files: guard, T, `CHANGELOG.md`
  Steps: 1. Write `test_an_added_list_entry_needs_its_key` (a line naming only `ruff.toml` does not
  lift; a line holding the key does; two codes added under one key give one finding) and
  `test_a_new_settings_file_is_one_finding`. 2. Give `decision` and `reason` the kind `list entry
  added`. 3. Add a changelog entry marked breaking, with the remedy of RISK-5: the line names the file.
  Reuses: `decision`, `reason`, `holds`, the `kind: ident` form of `present record rewritten`
  Keep: the trap of D-4. Done when: both tests pass; `make bundles` and `make validate` are green.

## 3. Stage 3: the gate on our own code (DEC-1 to DEC-4)

- [ ] 3.1 Create `ruff.toml` with the Ruff list · D-1, D-3 · DEC-1, DEC-3
  Files: `ruff.toml`, G
  Steps: 1. Check the id in `.git-blame-ignore-revs` (error matrix). 2. Write the Ruff half of
  `test_settings_are_the_templates`, and `test_list_keys_are_tracked_files`. 3. Write the file as D-1
  says. 4. Paste one key per file from `ruff check --output-format concise`.
  Reuses: `ruff.toml.tmpl`; `modernizing-existing-projects.md`, *Adopting the shared checks*
  Keep: no finding fixed, no `noqa` added, no wildcard key (RISK-8). Done when: both tests pass and
  `ruff check tools skills tests` exits 0 with at most 229 added keys (the files with a finding at planning).
- [ ] 3.2 Create `mypy.ini` with the mypy list and pin mypy · D-1, D-2, D-3 · DEC-1, DEC-3
  Files: `mypy.ini`, `requirements-quality.txt`, G
  Steps: 1. Write the mypy half of `test_settings_are_the_templates` and of
  `test_list_keys_are_tracked_files`. 2. Add `mypy==1.20.2` and install it in `.venv` (error matrix). 3. Write the
  file as D-1 says. 4. Paste one section per module from mypy's output.
  Reuses: `mypy.ini.tmpl`; the method of `mypy-ratchet.ini`
  Keep: no annotation added, no `type: ignore` added, no `ignore_errors` (RISK-4, RISK-8). Done when:
  both tests pass and `mypy tools skills tests` exits 0.
- [ ] 3.3 Run the gate in `make validate` · D-6 · DEC-1, DEC-2 · small 15
  Files: `Makefile`, G
  Steps: 1. Write `test_an_unlisted_finding_fails` (Ruff with the root settings on a clean file that
  gains a magic-value comparison: the output names file, line and `PLR2004`; skipped where Ruff is
  missing). 2. Add `check-own-code` and `format`; make `validate` depend on `check-own-code`.
  Reuses: the recipes of `lint`, `typecheck` and `check-integrity` in `Makefile.tmpl`
  Keep: `make lint` and `make test` as they are; no test runs the whole gate again. Done when: the
  test passes and `make validate` is green.
- [ ] 3.4 Run the gate in CI, advisory · D-6 · DEC-1 · small 8
  Files: `.github/workflows/validate.yml`
  Steps: Add the full checkout, the two pins of D-6 and the step with `continue-on-error: true`.
  Reuses: the `validate` job
  Keep: no other step changes. Done when: the step runs on the stage's pull request, and a red step
  leaves the job green.

## 4. Stage 4: the shipped lint, the pages, the measure (DEC-8)

- [ ] 4.1 Check the format in the shipped `make lint` · D-8 · DEC-8 · small 3
  Files: `skills/project-setup/assets/templates/root/Makefile.tmpl`, `tests/test_project_setup_templates.py`, `CHANGELOG.md`
  Steps: 1. Write `test_lint_fails_on_an_unformatted_file`: in a scaffolded project, with a stub `uv`
  on `PATH` that runs the command after `uv run`, `make lint` exits 0; with one unformatted file it
  exits 1 and prints `unformatted files: run make format`. 2. Add the line of D-8. 3. Add a changelog
  entry marked breaking, with the remedy of RISK-5: `make format`.
  Reuses: the shared scaffold run of `tests/test_project_setup_templates.py`
  Keep: the Ruff and mypy templates, the commit hook, the profile levels; the upgrade reformats no
  project code. Done when: the test passes; `make bundles` and `make validate` are green.
- [ ] 4.2 Say how a file leaves a list · D-3, D-4 · DEC-3 · small 0
  Files: `docs/modules/ROOT/pages/development/quality.adoc`, `CONTRIBUTING.md`
  Steps: Write what the gate runs, that mypy is installed by `make install`, how a cleaned file's
  entry is removed in the same change, and which decision line an added entry needs.
  Reuses: `quality.adoc`
  Keep: no skill prose changes. Done when: `make build-docs` is green.
- [ ] 4.3 Measure the close · D-6 · DEC-2 · small 0
  Files: `openspec/changes/own-code-gate/evidence/acceptance.md`
  Steps: Record each row of the EPIC's success measure on the closing commit, and the seconds
  `check-own-code` takes with cold and with warm caches.
  Reuses: `inputs/measurements.md`, `evidence/plan-measurements.md`
  Keep: figures from the pinned tools only. Done when: every row holds a figure and its command.

## Verification

`make validate` green on each stage's head, each scenario of `tests/features/own-code-gate.feature`
proved by its named test, and the demo of the EPIC accepted.
