# Baseline: own-code-repository-tools

Task 1.1, measured on `feature/own-code-repository-tools` at b1120c93 (equal to `origin/develop`),
2026-12-26, with Ruff 0.17.5 (the pin of `requirements-quality.txt`) and Python 3.14.3 from the
virtual environment of the main checkout, since this worktree has none.

**Result: done.** The seven assumptions hold; the impact of `_skill_paths` is HIGH (task 5.2).
The lead splits 5.2 at stage 5 Prepare (D-12 in `decisions-log.md`).

## The Ruff baseline

The keys of `[lint.per-file-ignores]` in the root `ruff.toml` that name a file of `tools/`
(lines 250 to 284). "Codes" is the sum of the rule codes those keys hold. `ruff check tools`
exits 0 with the list in place.

| Area (D-5) | Files | Keys | Codes | Context table: files, Ruff findings |
|---|---|---|---|---|
| 1 Single-file tools | 2 | 1 | 2 | 2, 2 |
| 2 Packaging and generators | 8 | 5 | 10 | 8, 36 |
| 3 Scenario tools | 20 | 17 | 50 | 19, 100 |
| 4 `repo_lint/` | 13 | 7 | 22 | 13, 129 |
| 5 `roadmap/` | 8 | 5 | 9 | 8, 17 |
| `tools/` | 51 | 35 | 93 | 50, 284 in 34 files |

- Every key names one tracked file; no key for `tools/` is a wildcard or a folder. The only
  wildcard keys are the template's two lasting lines, `**/config_resolver.py` and `tests/**/*.py`.
- Codes by frequency: `PLR2004` 31, `UP035` 8, `TID251` 6, `PLR0913` 6, `I001` 5, `UP045` 5,
  `C901` 4, `B905` 3, `N818` 3, `RUF100` 3, `E741` 3, `PLR0912` 2, `B007` 2, `BLE001` 2, and one
  each of `B904`, `DTZ011`, `B023`, `SIM102`, `SIM109`, `SIM113`, `SIM105`, `F541`, `E401`, `SIM115`.
- Area 1: the one key is `tools/pr_trace.py` with `PLR2004` and `TID251`; `tools/spine_ids.py`
  has none. The worked example of `design.md` names `TID251` only: task 1.6 also removes a
  `PLR2004` finding.
- Area 3 has 20 files, one more than the Context table; `tools/` has 51.
- `lint.py` holds 11 codes: `B007`, `B023`, `B905`, `C901`, `E741`, `I001`, `PLR0912`, `PLR2004`,
  `SIM102`, `SIM109`, `SIM113`.

## The type baseline

Task 1.3, on f6222825, 2026-12-26, with mypy 1.20.2 and Python 3.14.3: the sections
`[mypy-tools.<module>]` of the root `mypy.ini`, one per module that fails, each holding the error
codes it fails. Before the list mypy reported 409 errors in 32 files; with it, none in 51 files.

| Area (D-5) | Files | Sections | Codes | Context table: type errors |
|---|---|---|---|---|
| 1 Single-file tools | 2 | 0 | 0 | 0 |
| 2 Packaging and generators | 8 | 5 | 16 | 112 in 5 files |
| 3 Scenario tools | 20 | 17 | 45 | 173 in 17 files |
| 4 `repo_lint/` | 13 | 7 | 23 | 66 in 7 files |
| 5 `roadmap/` | 8 | 3 | 13 | 53 in 3 files |
| `tools/` | 51 | 32 | 97 | 404 in 32 files |

`make check-own-code` with the type check, on a machine of 20 cores, the guard included: 2.2
seconds cold (no `.mypy_cache`, no `.ruff_cache`), 0.3 seconds warm (RISK-10).

## The assumptions

| Id | Verdict | Evidence |
|---|---|---|
| A-1 | holds | 35 keys, one per file, each with its codes; 35 against 34 is within a tenth; no wildcard or folder key for `tools/` |
| A-2 | holds | the trial below: without the decision line the guard exits 1, with it 0; an added `mypy.ini` is a finding too (`SETTINGS` holds both names, `check_test_integrity.py:49`). See the note on RISK-12 |
| A-3 | holds | `ruff.toml:54`: `"**/config_resolver.py" = ["TID251"]` |
| A-4 | holds | `Makefile:10` (`validate: lint check-own-code ...`), `Makefile:70-73` (`ruff check`, `ruff format --check`, the guard; no mypy); `.github/workflows/validate.yml:46-49` (the Ruff pin, one step, `continue-on-error: true`); `tests/test_own_code_gate.py` exists |
| A-5 | holds (delivered) | `tests/test_code_records.py` exists; trial: with `tools/repo_lint/reading.py` added it passes (row C-11 names the folder); with `tools/config_resolver.py` added it fails, "no component row names it"; with a draft row C-27 for that file it passes, and `check_records.py` and `check_page.py` exit 0; its own case `two-rows` passes |
| A-6 | holds | `own-code-shipped-scripts`' `proposal.md:123` leaves `tools/roadmap` with this EPIC; the records name it only as the component row C-16, a draft; the roadmap lists this EPIC before `own-code-shipped-scripts` |
| A-7 | holds | `ruff.toml:6`: `target-version = "py310"` |

### The trial of A-2

On a scratch branch off b1120c93 in a temporary worktree, both deleted afterwards. The key of
`tools/pr_trace.py` was removed from `ruff.toml` and committed; the guard was run as the gate runs
it, `python skills/project-setup/assets/templates/quality/check_test_integrity.py --settings origin/develop`.

| Run | State | Output | Exit |
|---|---|---|---|
| T0 | clean scratch branch | nothing | 0 |
| T1 | key removed, no decision line | `ruff.toml:256: gate config changed: no decision line names this path` | 1 |
| T2 | T1 plus an untracked file in this change's folder | the same line | 1 |
| T3 | T1 plus an untracked file in the folder of `own-code-tests` | `ruff.toml:256: gate config changed: lifted by D-2` | 0 |
| T4 | T1 plus an untracked `mypy.ini` | a finding for `mypy.ini:1` and for `ruff.toml:256` | 1 |
| T5 | the commit message holds `Refs: own-code-repository-tools D-5 ruff.toml` | `ruff.toml:256: gate config changed: lifted by D-5` | 0 |

**Note on RISK-12, for the lead.** With `--settings` the guard reads, of the open changes, only
those with a file the branch changed (`check_test_integrity.py:841-846`), which is narrower than
A-2 and D-5 say ("every pull request of the repository"). So:

- No file of this change lifts the guard (T2); a scan of its `design.md` and `decisions-log.md`
  with the guard's own matcher finds no lifting line.
- Lines of other open changes that lift a change of `ruff.toml`, for a branch that changes a file
  of that change: `openspec/changes/own-code-tests/design.md:31` and `:40` (T3 shows it), and
  `openspec/changes/own-code-architecture/design.md:20`. None lifts `mypy.ini`.
- This EPIC's branch stays guarded while it changes no file under those two folders.

## Impact

`npx gitnexus analyze --skip-agents-md` at b1120c93: exit 0, 43,471 nodes, 75,816 edges, 699
flows. `impact` upstream, depth 3, tests excluded (in brackets: tests included).

### Task 5.2 (the read layer), and 5.7 for `_bundle_list`

- `_skill_paths` (`lint.py:120`): **HIGH**; 15 direct, 34 in all (HIGH; 17 direct, 129 in all).
- Direct callers outside `lint.py`: `checks/listing.py:description_caps`, `checks/skill_types.py:skill_type_declared`.
- Direct callers in `lint.py`: `_pointer_errors`, `_related_map`, `_skill_dirs`, `_skill_md`, `body_agnosticism`, `cross_skill_paths`, `facets_declared`, `frontmatter_strict_yaml`, `ownership_claim_report`, `prose_budget`, `use_case_catalogue`, `use_case_coverage`, `wip_isolation`.
- `_frontmatter` (`lint.py:149`): MEDIUM; 13 direct, 17 in all (MEDIUM; 14 direct, 87 in all); modules Tests and Checks.
- `_bundle_list` (`lint.py:107`): MEDIUM; 10 direct, 13 in all (10 direct with tests at depth 1).
- Its direct callers: `checks/listing.py:description_caps`, and in `lint.py` `_bundle_membership`, `_inventory_schema_errors`, `_marketplace_skills`, `agent_bundle_membership`, `dependencies_register`, `expected_bundle_membership`, `missing_skill_dirs`, `orchestration_coverage`, `wip_isolation`.
- No execution flow is affected by any of the three.

### Task 5.8 (`lint.py` as the entry point)

- `lint.main` (`lint.py:2678`): LOW; 2 direct, 8 in all (MEDIUM; 10 direct, 32 in all, 8 in Tests).
- A lower bound: 12 call sites of a `main` were dropped at indexing because the receiver's type was not established.

### Task 6.2 (`derive.py`), the names `lead-precheck.py` uses

- `_gate_score`: LOW; 1 direct, 4 in all.
- `validate`: LOW; 1 direct, 5 in all.
- `epic_group`: LOW; 4 direct, 10 in all.
- `changes`: LOW; 4 direct, 9 in all.
- `ROADMAP_FILE`, `DEFERRED_GROUP`: UNKNOWN, the index records no read of a module constant. By text search they are read in `lead-precheck.py` (3 lines), `tools/roadmap/diagrams.py`, `tools/roadmap/queue.py`, `tools/repo_lint/lint.py`, `tools/repo_lint/checks/workflow_contract.py` and `tests/test_roadmap.py`.
- `lead-precheck.py` loads `derive` at run time (`load_derive`), so the index holds no edge from it: its six names are the list above, from the file's text.
