> Derives from: the EPIC [`proposal.md`](proposal.md) (`own-code-gate`)

## Records touched

Specs `quality-checks` and `test-integrity-guard` (no use case names either); ADR-0021;
`harden-checks-and-tests` DEC-12; rule P-0009 (merge policy). Trials: `evidence/plan-measurements.md`.

## Context

Scope: the 309 tracked Python files under `tools/`, `skills/` and `tests/`, less the 24 under
`tests/fixtures/` and `tests/scenarios/` (test data): 285. With the scaffold's settings, 272 files and
the Python blocks of 2 Markdown references would be reformatted, and 229 files have Ruff findings
(548 file and rule pairs).

## Decisions

### D-1 The settings are the template plus a named list of differences
DEC-1 lets only the paths and the list differ, and the test data must stay out. The root `ruff.toml`
is the rendered `ruff.toml.tmpl` plus the keys below, and nothing else. Because: a named list is what
a test can compare. So: `test_settings_are_the_template` renders the template and fails on any other
difference.

| Allowed difference | Why |
|---|---|
| `target-version = "py310"`; the `<<UI_RUFF_IGNORE>>` line empty | rendered placeholders; `pyproject.toml` declares 3.10 as the lowest version |
| `extend-exclude = ["tests/fixtures", "tests/scenarios"]` | test data, some faulty on purpose |
| added keys of `[lint.per-file-ignores]` | the list (D-2) |

### D-2 The list holds one key per file, naming its codes
DEC-3 wants a listed file held to every rule it is not listed for. Each added key is the path
of one tracked file, with the rule codes that file fails. Because: a code list keeps every other rule
in force. So: no added key holds `*` or a folder, and a test fails on one whose file is gone. The list is
made from Ruff's output and pasted in; no script is kept.

The guard reports a new settings file as one finding, `gate config changed`. It is lifted by this line:
D-2 creates `ruff.toml` with its first list.

### D-3 `--settings` runs the guard on the settings files only
DEC-4 wants the settings part alone here. `check_test_integrity.py --settings [BASE]` compares only
paths named `ruff.toml` or `mypy.ini`, prints no suppression count and keeps the exit codes. Because:
those are the files that hold such lists in any project. So: without the option no rule of the guard
changes, and no project target and no stage checker passes the option.

Under `--settings` only, the lift is narrower (delivery decisions D-3 and D-4 of the log): a finding
is lifted by a commit message since the merge base, or by `design.md` or `evidence/decisions-log.md`
of the change the pull request belongs to, or of a change the branch archived. The change the pull
request belongs to is an open change with a file the branch changed: a path under
`openspec/changes/<id>/` in the diff against the merge base, untracked files included. Because: a
line in an unrelated open change would lift the finding for every pull request. What a lifting line
must hold, a decision id and the path, is unchanged.

Trap: do not make a removed entry pass or an added one name its file; DEC-4 keeps today's rule.

### D-4 One target runs the gate, with the shipped commands
`make check-own-code` is a prerequisite of `validate` and runs, in order: `ruff check` and `ruff
format --check` (on failure it prints the message of D-6), each on `tools skills tests`, then the
guard with `--settings origin/develop`. `make format` runs `ruff format` on the same paths. Because:
these are the commands of the shipped `lint` and `check-integrity`, and `origin/develop` exists in a
worktree and in CI alike. So: CI installs `ruff==0.17.5`, the pin of `requirements-quality.txt`,
checks out the full history and runs the target with `continue-on-error: true` (ADR-0021). A test
that needs Ruff skips, naming it, where Ruff is not installed, as the tests of `quality/` do.

Not run: mypy (DEC-2), and the shipped pass that caps `adapters/` and `entrypoints/` at complexity 5.
That pass is a layer check (16 findings in 4 files) and waits with the import contracts.

### D-5 The reformatting runs before the settings file exists
DEC-5 wants the reformatting alone, and D-2 wants the settings file created with its list. Stage 1
runs `ruff format` with the rendered template passed by `--config` and the two fixture folders
excluded; the root file comes in stage 2. Because: the template holds the format settings, and
`test_settings_are_the_template` keeps the root `ruff.toml` from changing them later. So: the Python
blocks of `skills/design-by-contract/assets/examples.md` and
`skills/linkml-engineering/references/generation-and-templates.md` are reformatted too, as the
shipped `make format` would; the syntax trees and the test count are compared once, by a throwaway
script under `$TMPDIR`.

### D-6 The shipped `make lint` checks the format after Ruff
The `lint` recipe of `Makefile.tmpl` gains one line after `ruff check`: `uv run ruff format --check
$(PACKAGE_NAME) $(TEST_PATH)`, which on failure prints `unformatted files: run make format` and exits 1
(DEC-8). Because: a project's CI runs `make lint`, so one line reaches both gates.

## Algorithm / approach

No algorithm is new: every check is a shipped command. Each reads only, so it is safe to run again;
`ruff format` gives the same result twice.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every Python file in scope is clean, or listed for each rule it fails | state | holds: a listed file with a finding; breaks: an unlisted file with a finding and a green gate | create: a new file; update: an edit; replace: a renamed file; delete: a deleted file whose key stays; bulk or import: the first list; internal: none | service: `make check-own-code` | create, update: `test_an_unlisted_finding_fails`; replace, delete: `test_list_keys_are_tracked_files`; bulk or import: `make check-own-code` in the stage's `make validate` |
| INV-2 | A script copied into other repositories imports only what it imports today | state | holds: a layout change; breaks: a fix that adds an import from outside the standard library | create: none; update: the guard task 2.1; replace: none; delete: none; bulk or import: the reformatting; internal: none | service: the shipped script | update: `test_the_guard_imports_the_standard_library_only`; bulk or import: the syntax-tree comparison of task 1.1 |

The tests of INV-1 are in `tests/test_own_code_gate.py`, that of INV-2 in `tests/test_check_test_integrity.py`.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The formatter changes a syntax tree | the comparison of 1.1 names the file | stop; report to the owner; nothing is merged |
| The test count differs after the reformatting | the two counts of 1.1 | a test pins the bytes of a formatted file: update the pin in the same pull request and name it there |
| An open pull request changes a file the formatter changes, at stage 1 (RISK-1) | `gh pr diff <n> --name-only` of each open pull request, against the formatter's file list | the lead reports it and the stage waits until it is merged or closed (DEC-5); any other open pull request is ignored |
| The reformatting commit is not in `develop` (a squash merge) | `git cat-file -e` on the listed id, first step of 2.2 | correct the id in `.git-blame-ignore-revs` |
| A later change edits the list with no decision line | the guard prints `gate config changed` | a line in the commit message or in the change the pull request belongs to (D-3), holding a decision id and `ruff.toml`; task 3.2 documents it |
| The decision line stands in an open change the branch did not touch | the guard with `--settings` prints `gate config changed` and exits 1 | move the line to the commit message or to the change the pull request belongs to |
| The guard cannot parse the settings file | `gate config changed` | a decision line naming the file, in the same places |
| No merge base in CI | the guard exits 2, naming the base | the full checkout of D-4; the step is advisory |
| A rendered template is unformatted in a new project | the scaffold test of 3.1 names the file | reformat the template |
| A listed file gains a finding of a rule it is listed for | not detected | accepted in DEC-3 |

## Risks / Trade-offs

RISK-1 to RISK-5 are stated in `inputs/qa.md`; this is where the PLAN handles each:

| Risk | Handled by |
|---|---|
| RISK-1 open pull requests | the error matrix, third row |
| RISK-2 `git blame` | task 1.2 |
| RISK-3 copied files change | task 1.2 |
| RISK-4 unattended scripts | no type fix is in this EPIC (DEC-2) |
| RISK-5 upgrading projects | the test and the changelog entry of 3.1; its guard half no longer arises |

- RISK-6: no interpreter runs our code on 3.10, so only Ruff's target holds it. Likely: low. Harm: low. Accept.
- RISK-7: the formatter reads Markdown, so a later Python block in a skill reference can fail the gate
  and its reformatting can grow a skill past 24 KB. Likely: possible. Harm: low. `make lint` holds the budget.
- RISK-8, scope trap: a builder fixes a finding instead of listing it. The `Keep:` line of 2.2 forbids it.

## Open Questions

None; the closing round is `inputs/closing-round.md`.
