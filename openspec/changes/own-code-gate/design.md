> Derives from: the EPIC [`proposal.md`](proposal.md) (`own-code-gate`)

## Records touched

Specs `quality-checks` and `test-integrity-guard` (no use case names either); ADR-0021;
`harden-checks-and-tests` DEC-12; rule P-0009 (merge policy). Trials: `evidence/plan-measurements.md`.

## Context

Scope: the 309 tracked Python files under `tools/`, `skills/` and `tests/`, less the 24 under
`tests/fixtures/` and `tests/scenarios/` (test data): 285. With the scaffold's settings, 272 files and
the Python blocks of 2 Markdown references would be reformatted, 229 files have Ruff findings (548
file and rule pairs) and 233 have mypy errors (729 file and code pairs). The script folders under
`skills/` are no packages, and the installed `rpds` stubs stop mypy below Python 3.12.

## Decisions

### D-1 The settings are the templates plus a named list of differences
DEC-1 lets only the paths and the list differ, and three facts force more keys: the test data must
stay out, the script folders are no packages, and the `rpds` stubs stop mypy. Root `ruff.toml` and
`mypy.ini` are the rendered `ruff.toml.tmpl` and `mypy.ini.tmpl` plus the keys below, and nothing else.
Because: a named list is what a test can compare. So: `test_settings_are_the_templates` renders both
templates and fails on any other difference.

| File | Allowed difference | Why |
|---|---|---|
| `ruff.toml` | `target-version = "py310"`; the `<<UI_RUFF_IGNORE>>` line empty | rendered placeholders (D-2) |
| `ruff.toml` | `extend-exclude = ["tests/fixtures", "tests/scenarios"]` | test data, some faulty on purpose |
| `ruff.toml` | added keys of `[lint.per-file-ignores]` | the Ruff list (D-3) |
| `mypy.ini` | `python_version = 3.10` | rendered placeholder (D-2) |
| `mypy.ini` | `mypy_path`: `.` and the 21 script roots | one run covers every script folder |
| `mypy.ini` | `exclude`: the same two folders | as for Ruff |
| `mypy.ini` | `[mypy-jsonschema,jsonschema.*,referencing,referencing.*,rpds,rpds.*]` with `follow_imports = skip` | without it mypy stops on the `rpds` stubs; it goes where the template's comment puts third-party sections |
| `mypy.ini` | `[mypy-<module>]` sections holding only `disable_error_code` | the mypy list (D-3) |

A script root is the `scripts` folder above a file under `skills/`, else the file's own folder. A
module's name is its path from its root.

### D-2 The checks target Python 3.10
Our code declares one lowest version, 3.10 (`pyproject.toml`); CI runs 3.11 and the local venv 3.14.
Ruff and mypy target 3.10. Because: a check against a newer version passes code the declared one
cannot run. So: a file that imports `tomllib` is listed for `import-not-found` (RISK-6).

### D-3 Each list holds one entry per file, naming its codes
DEC-3 wants a listed file held to every rule it is not listed for. The Ruff list has one key per file
with its failing rule codes; the mypy list has one section per module with `disable_error_code`.
Because: the flags of `mypy-ratchet.ini` cannot relax a code such as `union-attr`, and a code list
keeps every other code in force. So: no key holds `*` or a folder. Each Ruff key is the path of a
tracked file; each mypy module, joined to one of the roots of D-1, is one. A test checks both,
because mypy does not report a section whose module is gone. The lists are made from the tools'
output and pasted in; no script is kept (DEC-3).

Each settings file is created together with its first list, in one stage. Because: under D-4 an
entry added to an existing file needs a decision line of its own, which would be 462 lines, while a
new file is one finding. That finding is lifted by this line:
D-3 creates `ruff.toml` and `mypy.ini` with their first lists.

### D-4 In the two lists the guard reads entries, not text
Today any change to `ruff.toml` or `mypy.ini` is one finding, lifted by a line naming the settings
file (DEC-8). In those two files the guard takes the list lines out of both versions, compares the
rest as today, and compares the lists entry by entry. Because: only an entry says which file is
weakened. So: the table below; `pyproject.toml`, `setup.cfg` and `tox.ini` keep today's rule.

- List lines: the bodies of `[lint.per-file-ignores]` and `[lint.extend-per-file-ignores]`; every
  `[mypy-<names>]` section with its body.
- Entry: Ruff, a key and one rule code. mypy, one module of the section's names and one
  `option = value`, `disable_error_code` split per code. The key is the Ruff key or the module.
- Relaxing mypy entry: a `disable_error_code` code, or an option starting `disallow_` or `warn_` set to `False`.

| Change | Finding | Lifted by | Example |
|---|---|---|---|
| a Ruff entry removed, or a relaxing mypy entry removed | none | | `"tools/a.py" = ["PLR2004"]` deleted |
| an entry added | `<settings file>:<line>: list entry added: <key>`, one per key | a decision line holding the key | `[mypy-portfolio.models]` gains `index` |
| the rest differs, or another mypy entry removed | `gate config changed` | a line naming the settings file, as today | `strict = False` |
| the file is absent at the base, or cannot be parsed (no `tomllib`) | `gate config changed` | as today | a new `ruff.toml` |

Trap: do not lift an added entry by the settings file's name; that is the fault DEC-8 corrects.

### D-5 `--settings` runs the guard on the two settings files only
DEC-4 wants the settings part alone here. `check_test_integrity.py --settings [BASE]` compares only
paths named `ruff.toml` or `mypy.ini`, prints no suppression count and keeps the exit codes. Because:
those two files hold the lists. So: no project target and no stage checker passes the option.

### D-6 One target runs the gate, with the shipped commands
`make check-own-code` is a prerequisite of `validate` and runs, in order: `ruff check`, `ruff format
--check` (on failure it prints the message of D-8), `mypy`, each on `tools skills tests`, then the
guard with `--settings origin/develop`. `make format` runs `ruff format` on the same paths. Because:
these are the commands of the shipped `lint`, `typecheck` and `check-integrity`, and `origin/develop`
exists in a worktree and in CI alike. So: mypy is pinned at `1.20.2` in `requirements-quality.txt`,
the scaffold's pin; CI installs `ruff==0.17.5` and `mypy==1.20.2`, checks out the full history and
runs the target with `continue-on-error: true` (ADR-0021). A test that needs Ruff skips, naming it,
where Ruff is not installed, as the tests of `quality/` do.

Not run: the shipped pass that caps `adapters/` and `entrypoints/` at complexity 5. It is a layer
check (16 findings in 4 files) and waits with the import contracts (DEC-2).

### D-7 The reformatting runs before the settings files exist
DEC-5 wants the reformatting alone, and D-3 wants each settings file created with its list. Stage 1
runs `ruff format` with the rendered template passed by `--config` and the two fixture folders
excluded; the root files come in stage 3. Because: the template holds the format settings, and
`test_settings_are_the_templates` keeps the root `ruff.toml` from changing them later. So: the Python
blocks of
`skills/design-by-contract/assets/examples.md` and
`skills/linkml-engineering/references/generation-and-templates.md` are reformatted too, as the
shipped `make format` would; the syntax trees and the test count are compared once, by a throwaway
script under `$TMPDIR`.

### D-8 The shipped `make lint` checks the format after Ruff
The `lint` recipe of `Makefile.tmpl` gains one line after `ruff check`: `uv run ruff format --check
$(PACKAGE_NAME) $(TEST_PATH)`, which on failure prints `unformatted files: run make format` and exits 1
(DEC-8). Because: a project's CI runs `make lint`, so one line reaches both gates.

## Algorithm / approach

The worked examples are the last column of D-4's table. Every check reads only, so each is safe to
run again; `ruff format` gives the same result twice.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every Python file in scope is clean, or listed for each code it fails | state | holds: a listed file with a finding; breaks: an unlisted file with a finding and a green gate | create: a new file; update: an edit; replace: a renamed file; delete: a deleted file whose key stays; bulk or import: the first lists; internal: none | service: `make check-own-code` | create, update: `test_an_unlisted_finding_fails`; replace, delete: `test_list_keys_are_tracked_files`; bulk or import: `make check-own-code` in the stage's `make validate` |
| INV-2 | A script copied into other repositories imports only what it imports today | state | holds: a layout change; breaks: a fix that adds an import from outside the standard library | create: none; update: the guard tasks 2.1 to 2.3; replace: none; delete: none; bulk or import: the reformatting; internal: none | service: the shipped script | update: `test_the_guard_imports_the_standard_library_only`; bulk or import: the syntax-tree comparison of task 1.1 |

The tests of INV-1 are in `tests/test_own_code_gate.py`, that of INV-2 in `tests/test_check_test_integrity.py`.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The formatter changes a syntax tree | the comparison of 1.1 names the file | stop; report to the owner; nothing is merged |
| The test count differs after the reformatting | the two counts of 1.1 | a test pins the bytes of a formatted file: update the pin in the same pull request and name it there |
| An open pull request changes a file the formatter changes, at stage 1 (RISK-1) | `gh pr diff <n> --name-only` of each open pull request, against the formatter's file list | the lead reports it and the stage waits until it is merged or closed (DEC-5); any other open pull request is ignored |
| mypy is not in the shared `.venv` | `make check-own-code` fails: `mypy: command not found` | `.venv/bin/pip install -r requirements-quality.txt`, once, in 3.2: the file `make install` reads, without a new venv; `CONTRIBUTING.md` names `make install` |
| mypy still reports a code that a module's section names | 3.2: `mypy` exits 1 on a listed module | stop; record a delivery `D-n`; no `ignore_errors` |
| The reformatting commit is not in `develop` (a squash merge) | `git cat-file -e` on the listed id, first step of 3.1 | correct the id in `.git-blame-ignore-revs` |
| mypy stops on a third-party stub | exit 2, "errors prevented further checking" | add the module to the third-party section, with a decision line naming `mypy.ini` |
| A new script folder is not on `mypy_path`, or two modules share a name | mypy exits 2, naming the file | add the root, with a decision line; a shared name is renamed |
| The guard cannot parse a settings file | `gate config changed` | as today: a decision line naming the file |
| No merge base in CI | the guard exits 2, naming the base | the full checkout of D-6; the step is advisory |
| A rendered template is unformatted in a new project | the scaffold test of 4.1 names the file | reformat the template |
| A listed file gains a finding of a code it is listed for | not detected | accepted in DEC-3 |

## Risks / Trade-offs

RISK-1 to RISK-5 are stated in `inputs/qa.md`; this is where the PLAN handles each:

| Risk | Handled by |
|---|---|
| RISK-1 open pull requests | the error matrix, third row |
| RISK-2 `git blame` | task 1.2 |
| RISK-3 copied files change | task 1.2 |
| RISK-4 unattended scripts | the `Keep:` line of task 3.2 |
| RISK-5 upgrading projects | the test of 4.1; the changelog entries of 2.3 and 4.1 |

- RISK-6: no interpreter runs our code on 3.10, so only mypy and Ruff hold D-2. Likely: low. Harm: low. Accept.
- RISK-7: the formatter reads Markdown, so a later Python block in a skill reference can fail the gate
  and its reformatting can grow a skill past 24 KB. Likely: possible. Harm: low. `make lint` holds the budget.
- RISK-8, scope trap: a builder fixes a finding instead of listing it. Every `Keep:` line forbids it.

## Open Questions

None; the closing round is `inputs/closing-round.md`.
