# Baseline: own-code-architecture

Measured on 2026-12-25 at b3d33f1b, which is `origin/develop` (task 1.1).

## What exists at the start

- `own-code-gate` is open: `openspec/changes/own-code-gate/` exists and is not archived. Its shaping
  pull request (#1062) is merged; its delivery is not on `develop`.
- The root has no `ruff.toml`.

## Assumptions of `design.md`

| Id | Checked by | Measured | Verdict |
|---|---|---|---|
| A-1 | `own-code-gate`'s `proposal.md`, outline 1; `ls ruff.toml` | The outline names `tools/`, `skills/` and `tests/` whole; no root `ruff.toml` exists, so nothing leaves out a file under the two roots | holds |
| A-2 | `find tools skills -name '*.py' \| wc -l`; the data rows of the two tables; the lines of `index.adoc` | 121 Python files, `tools/` 51 and `skills/` 70, all tracked; 9 component rows; 0 node rows; sections 5, 6, 7 and 8 each say "not written yet" | one figure differs: 121 files, not 120; no stop |
| A-3 | `make -n validate` | It runs `python -m pytest tests/ -q -n auto`, which collects every `tests/test_*.py` | holds |
| A-4 | Searching the `Makefile` and the root | The `Makefile` does not name `derive_importlinter.py` or `importlinter`; the root has no `.importlinter`; the script exists only as the scaffold template `skills/project-setup/assets/templates/quality/derive_importlinter.py` | holds |
| A-5 | Repeating the trial: a `draft` DN-1 and a `draft` C-11 with two paths in `package` and `runs_on` DN-1, then `make check-records`; both rows removed after | exit 0, with the read-back unchanged | holds |

## The figure that differs

`develop` c042b21e added `tools/scenarios/refusal.py`, so `tools/` holds 51 files and the total is
121. The file lies under `tools/scenarios`, a path of C-19 in D-2, so no row of D-2 changes. The
baseline of `proposal.md`'s success measure reads "0 of 121".

## The paths of D-2 against the files

Each of the 121 files lies under the paths of exactly one row of D-2, and every path D-2 names
exists, the seven folders under `mods/` included.

## Verdict

Every assumption holds; A-2 differs in one figure, which its "Then" cell records here without a
stop. Task 1.2 may start.
